#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YTS 管理者看板 - 频道「近10条」长视频/短视频均播（2026-12-15 重构）

旧版 fetch_recent10 把最新10条混在一起算均播，长短视频数量级差太多，
均值没有参考价值。改为长/短各自取最近10条分别算均值。

每个网红的 API 开销：
  1. channels.list   → uploads 播放列表ID + 头像            （1 单位）
  2. playlistItems   → 按页取视频ID，50条/页，凑够就停        （每页 1 单位）
  3. videos.list     → 每页批量拿播放量 + 时长               （每页 1 单位）
一般频道 2~3 页即可凑齐（约 5~7 单位）；纯长视频频道会翻到上限 6 页（13 单位）。

Shorts 判定：时长 ≤60 秒，与 yts_yt_stats.fetch_stats 的 long/short 同口径。
返回 {long_avg, long_n, short_avg, short_n, avatar, ts}；7 天缓存 + force 强刷。
缓存/防重入机制与 yts_yt_stats.py 一致（原子写 + 同进程锁）。
"""
import json
import os
import threading
import time
import uuid

import yts_yt_stats as YT

CACHE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          ".yt_recent10_split_cache.json")
TTL = 7 * 24 * 3600  # 7 天
RECENT_N = 10        # 长/短各取最近 10 条
MAX_PAGES = 6        # 6页×50条=300条上限，防止无 Shorts 的频道无限翻页
SHORT_SECS = 60      # 时长≤此值判为 Shorts

_lock = threading.Lock()
_inflight = set()


def _load_cache() -> dict:
    try:
        with open(CACHE_PATH) as f:
            return json.load(f)
    except Exception:
        return {}


def _save_cache(cache: dict):
    try:
        tmp = f"{CACHE_PATH}.{uuid.uuid4().hex}.tmp"
        with open(tmp, "w") as f:
            json.dump(cache, f, ensure_ascii=False)
        os.replace(tmp, CACHE_PATH)
    except Exception:
        pass


def fetch_recent10_split(channel_id: str, force: bool = False) -> dict | None:
    """抓频道最近10条长视频 + 最近10条短视频的播放均值。

    返回 {"long_avg", "long_n", "short_avg", "short_n", "avatar", "ts"}；
    无 key / 频道无效 / 无视频 → None。force=True 无视7天缓存强制重抓。
    long_n / short_n 是实际取到的条数（不足10条时按实际条数求均值）。
    """
    if not channel_id or not str(channel_id).startswith("UC"):
        return None
    cache = _load_cache()
    hit = cache.get(channel_id)
    if not force and hit and time.time() - hit.get("ts", 0) < TTL:
        return hit
    if not YT.get_key():
        return hit
    # 防重入：多人同时打开同一频道只发一次请求
    with _lock:
        if channel_id in _inflight:
            return hit
        _inflight.add(channel_id)
    try:
        # ① 频道信息：uploads 播放列表ID + 头像（1 unit）
        ch = YT._get("channels", {
            "part": "contentDetails,snippet", "id": channel_id})
        item = (ch.get("items") or [{}])[0]
        uploads = ((item.get("contentDetails") or {})
                   .get("relatedPlaylists", {}).get("uploads", ""))
        thumbs = ((item.get("snippet") or {}).get("thumbnails") or {})
        avatar = ((thumbs.get("medium") or thumbs.get("default") or {})
                  .get("url", ""))
        if not uploads:
            return hit

        longs, shorts = [], []
        token, pages = None, 0
        while (len(longs) < RECENT_N or len(shorts) < RECENT_N) \
                and pages < MAX_PAGES:
            # ② 一页视频ID（1 unit）；uploads 播放列表本身就是新→旧排序
            pl = YT._get("playlistItems", {
                "part": "contentDetails", "playlistId": uploads,
                "maxResults": 50, **({"pageToken": token} if token else {})})
            ids = [i["contentDetails"]["videoId"] for i in pl.get("items", [])]
            if not ids:
                break
            # ③ 批量拿播放量 + 时长（1 unit）
            data = YT._get("videos", {
                "part": "statistics,contentDetails", "id": ",".join(ids)})
            by_id = {v.get("id"): v for v in data.get("items", [])}
            for vid in ids:  # 按播放列表顺序遍历 = 按时间新→旧
                v = by_id.get(vid)
                if not v:
                    continue
                views = int((v.get("statistics") or {}).get("viewCount") or 0)
                secs = YT._parse_secs((v.get("contentDetails") or {})
                                      .get("duration"))
                bucket = shorts if secs and secs <= SHORT_SECS else longs
                if len(bucket) < RECENT_N:
                    bucket.append(views)
            token = pl.get("nextPageToken")
            pages += 1
            if not token:
                break

        if not longs and not shorts:
            return hit
        rec = {
            "long_avg": round(sum(longs) / len(longs)) if longs else 0,
            "long_n": len(longs),
            "short_avg": round(sum(shorts) / len(shorts)) if shorts else 0,
            "short_n": len(shorts),
            "avatar": avatar,
            "ts": time.time(),
        }
        cache[channel_id] = rec
        _save_cache(cache)
        return rec
    except Exception:
        return hit
    finally:
        with _lock:
            _inflight.discard(channel_id)
