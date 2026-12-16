#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YTS 网红管理系统 - 管理者看板（2026-12-15 精简重构）

仅李鑫 / 艾薇李可见（Secrets: MANAGER_PASSWORD 专用密码门）。

只保留两个模块，其余功能（四阶段汇总、挖掘池、洽谈中/已闭环记录、
CPM/ROI、合作视频、商品链接、删除网红、误判退回洽谈）全部移除：

  👥 对接人维度：每位对接人一组，列出名下【履约中】网红的
                 类目 / 粉丝 / 近10条长视频均播 / 近10条短视频均播 / 报价
  🗓 日程日历：按月网格，格子里显示当天有【初稿交付 / 视频上传】节点的
              网红 + 对接人（日期取自 collabs.timeline）

纯只读看板：本页不写库，任何改动去主站做。
"""
import calendar as _cal
import html
import os
import time
from datetime import date, datetime

import streamlit as st

from yts_yida_store import get_yts_store, YidaFetchError
import yts_theme as T
import yts_channel_stats as CS
import yts_timeline as TL

st.set_page_config(page_title="YTS 매니저 대시보드 · YTS 管理看板",
                   page_icon="👑", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown(T.THEME_CSS, unsafe_allow_html=True)

esc = html.escape
USD_RATE = float(os.environ.get("USD_RATE", "1538"))

# 日历上展示的两个节点（timeline 里的中文标签）
CAL_NODES = ("初稿交付", "视频上传")
CAL_TAG = {"初稿交付": "初稿", "视频上传": "上传"}
CAL_COLOR = {"初稿交付": "#c2507a", "视频上传": "#3f9ec9"}


# ============================ 管理者密码门 ============================
def _manager_password() -> str:
    try:
        return str(st.secrets.get("MANAGER_PASSWORD", "") or "")
    except Exception:
        return os.environ.get("MANAGER_PASSWORD", "")


def require_manager():
    """管理者专用门禁：session → cookie → 登录页（30天免重复）"""
    import hashlib
    import hmac
    from streamlit import components as comp

    pwd = _manager_password()
    if not pwd:
        st.error("⚠️ 未配置管理者密码（Secrets: MANAGER_PASSWORD），"
                 "看板暂不可用。请联系配置人。")
        st.stop()

    def _token(p):
        return hmac.new(b"yts-manager", p.encode(), hashlib.sha256).hexdigest()

    if st.session_state.get("mgr_authed"):
        return
    # cookie 恢复
    try:
        cookies = st.context.cookies
    except Exception:
        cookies = {}
    if cookies.get("yts_mgr_auth") == _token(pwd):
        st.session_state["mgr_authed"] = True
        return
    # 登录页
    st.markdown('<div style="height:14vh"></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.markdown('<div style="text-align:center;font-size:40px">👑</div>',
                    unsafe_allow_html=True)
        st.markdown('<div style="text-align:center;font-size:20px;font-weight:800;'
                    'margin-bottom:4px">YTS 管理看板</div>'
                    '<div style="text-align:center;color:#86868b;font-size:13px;'
                    'margin-bottom:20px">관리자 전용 · 管理者专用</div>',
                    unsafe_allow_html=True)
        inp = st.text_input("管理者密码", type="password", key="mgr_pwd",
                            label_visibility="collapsed",
                            placeholder="관리자 비밀번호 입력 · 输入管理者密码")
        if st.button("进入看板", use_container_width=True, type="primary") and inp:
            if hmac.compare_digest(inp, pwd):
                st.session_state["mgr_authed"] = True
                tok = _token(pwd)
                comp.v1.html(
                    f"<script>document.cookie='yts_mgr_auth={tok};"
                    f"max-age={30*24*3600};path=/';"
                    f"try{{window.parent.document.cookie='yts_mgr_auth={tok};"
                    f"max-age={30*24*3600};path=/';}}catch(e){{}}</script>",
                    height=0)
                st.rerun()
            else:
                st.error("密码错误，请重试")
    st.stop()


require_manager()
store = get_yts_store()


# ============================ 通用小工具 ============================
def _fmt_num(n) -> str:
    n = int(n or 0)
    if n >= 100000000:
        return f"{n/100000000:.1f}亿"
    if n >= 10000:
        return f"{n/10000:.1f}万"
    return f"{n:,}"


_PALETTE = ["#d98cab", "#c2507a", "#7a5fd0", "#3f9ec9",
            "#1a7f4b", "#c98a3f", "#8a6db5", "#b56d8a",
            "#4a90a4", "#a4703f", "#5d7cb5", "#b55d6d"]


def _color_of(name: str) -> str:
    """头像底色：按名字哈希，只求稳定不求互不相同"""
    return _PALETTE[sum(ord(ch) for ch in str(name or "?")) % len(_PALETTE)]


# 对接人颜色必须互不相同（日历胶囊 + 图例靠颜色区分人），故按排序位次分配，
# 不能用哈希——11 个人哈希到 12 色必然撞色（实测蔡金燕/艾薇李/崔士杰同为 #3f9ec9）。
_MEMBER_COLOR = {}


def _rec_color(name: str) -> str:
    return _MEMBER_COLOR.get((name or "").strip() or "（未分配）", "#86868b")


def _avatar_cell(c) -> str:
    """头像 + 名字（点击跳频道主页）；头像拉不到时用名字首字彩色圆兜底"""
    cid = c.get("channel_id") or ""
    home = c.get("channel_url") or (f"https://www.youtube.com/channel/{cid}"
                                    if cid else "")
    name = esc(c.get("name") or cid or "-")
    rec = SPLIT_CACHE.get(cid) or {}
    avatar = rec.get("avatar") or c.get("avatar") or ""
    raw = (c.get("name") or cid or "?").strip()
    letter = esc(raw[0]) if raw else "?"
    col = _color_of(raw)
    av = (
        f'<span style="position:relative;display:inline-flex;align-items:center;'
        f'justify-content:center;width:30px;height:30px;border-radius:50%;'
        f'vertical-align:middle;margin-right:8px;background:{col};color:#fff;'
        f'font-weight:700;font-size:14px;overflow:hidden">{letter}'
        + (f'<img src="{esc(avatar)}" onerror="this.remove()" '
           f'style="position:absolute;inset:0;width:30px;height:30px;'
           f'border-radius:50%;object-fit:cover">' if avatar else '')
        + '</span>')
    return (f'<a href="{esc(home)}" target="_blank" '
            f'style="text-decoration:none;color:inherit">{av}<b>{name}</b></a>'
            if home else f"{av}<b>{name}</b>")


# ============================ 数据装载 ============================
try:
    _ful = store.list_fulfilling()
except YidaFetchError as e:
    st.error(f"数据加载失败：{e}")
    st.stop()

# 只看履约中（已闭环不进本页）；一条记录 = 网红 × 月份
rows = [c for c in _ful if not c.get("is_closed")]
members = sorted({(c.get("recruiter") or "").strip() or "（未分配）"
                  for c in rows})
_MEMBER_COLOR.update({m: _PALETTE[i % len(_PALETTE)]
                      for i, m in enumerate(members)})


def _node_dates(c) -> dict:
    """该记录的日历节点：{中文节点名: 'YYYY-MM-DD'}，没填日期的不返回"""
    out = {}
    for m in c.get("timeline") or []:
        cn = str(m.get("cn") or "").strip()
        if cn in CAL_NODES:
            d = TL.due_date(m)
            if d:
                out[cn] = d
    return out


# ============================ 顶部：筛选 + 同步 ============================
st.markdown(T.header("管理看板",
                     f"对接人维度 · 日程日历 ｜ 履约中 {len(rows)} 位网红 · "
                     f"{len(members)} 位对接人 · "
                     f"数据时间 {datetime.now().strftime('%m-%d %H:%M')}"),
            unsafe_allow_html=True)

f1, f2, f3 = st.columns([1.6, 1.2, 1.4])
with f1:
    member_filter = st.selectbox("对接人筛选", ["全部对接人"] + members,
                                 key="mgr_member")
with f2:
    st.markdown('<div style="height:4px"></div>', unsafe_allow_html=True)
    if st.button("🔄 重新同步", key="mgr_resync", use_container_width=True,
                 help="强制从库里重新拉取：主站刚改动后点这里，"
                      "看板立即反映最新记录（不受缓存时间影响）"):
        store._invalidate()
        st.rerun()
with f3:
    st.markdown('<div style="height:4px"></div>', unsafe_allow_html=True)
    if st.button("🎬 强刷长短视频均播", key="mgr_force_split",
                 use_container_width=True,
                 help="无视7天缓存，重新调 YouTube API 抓全部履约中网红的"
                      "最近10条长视频 + 10条短视频（每人约5~13配额单位）"):
        st.session_state["mgr_force_split_run"] = True
        st.rerun()

visible = rows
if member_filter != "全部对接人":
    visible = [c for c in rows
               if ((c.get("recruiter") or "").strip() or "（未分配）")
               == member_filter]

# ============================ 均播：自动补抓 ============================
force_all = st.session_state.pop("mgr_force_split_run", False)
_cache_now = {} if force_all else CS._load_cache()
need = []
for c in visible:
    cid = c.get("channel_id") or ""
    if not str(cid).startswith("UC"):
        continue
    hit = _cache_now.get(cid)
    if force_all or not hit or time.time() - hit.get("ts", 0) > CS.TTL:
        need.append(cid)
need = list(dict.fromkeys(need))  # 去重保序

if need:
    if not CS.YT.get_key():
        st.warning("⚠️ 未配置 YouTube API Key（Secrets: YOUTUBE_API_KEY），"
                   "长短视频均播无法抓取。")
    else:
        bar = st.progress(0, text=f"正在抓取长短视频均播 0/{len(need)}…")
        for i, cid in enumerate(need, 1):
            CS.fetch_recent10_split(cid, force=force_all)
            bar.progress(int(i * 100 / len(need)),
                         text=f"正在抓取长短视频均播 {i}/{len(need)}…")
        bar.empty()

SPLIT_CACHE = CS._load_cache()  # 整页只读一次缓存文件

tab_kol, tab_cal = st.tabs(["👥 对接人维度", "🗓 日程日历"])

# ============================ 模块一：对接人维度 ============================
HEADERS = ["网红（点头像跳主页）", "月份", "类目", "粉丝数",
           "近10条长视频均播", "近10条短视频均播", "报价"]


def _kol_cells(c) -> list:
    cid = c.get("channel_id") or ""
    rec = SPLIT_CACHE.get(cid) or {}
    api_ok = str(cid).startswith("UC")

    def _avg(kind):
        if not api_ok:
            return ('<span style="color:#c7c7cc" title="频道ID不是UC开头，'
                    '无法调 YouTube API 抓取">-</span>')
        if not rec:
            return '<span style="color:#c7c7cc">-</span>'
        val, n = rec.get(f"{kind}_avg"), rec.get(f"{kind}_n") or 0
        if not val:
            return ('<span style="color:#c7c7cc" '
                    f'title="最近{CS.MAX_PAGES * 50}条里没有该类视频">无</span>')
        return (f'<span class="num" title="最近{n}条的均值">'
                f'{_fmt_num(val)}</span>')

    cat = " · ".join(t for t in ((c.get("category") or "").strip(),
                                 (c.get("sales_category") or "").strip()) if t) \
        or "-"
    price_krw = float(c.get("price") or 0)
    price = (f'${price_krw / USD_RATE:,.0f}'
             f'<div style="font-size:10px;color:#b0b0b5">'
             f'₩{price_krw:,.0f}</div>' if price_krw else "-")
    return [_avatar_cell(c),
            f'<span class="num">{esc(str(c.get("plan_month") or "-"))}</span>',
            esc(cat),
            f'<span class="num">{_fmt_num(c.get("followers"))}</span>',
            _avg("long"), _avg("short"),
            f'<span class="num">{price}</span>']


with tab_kol:
    if not visible:
        st.markdown(T.empty_hint("该筛选下暂无履约中的网红"),
                    unsafe_allow_html=True)
    else:
        groups = {}
        for c in visible:
            g = (c.get("recruiter") or "").strip() or "（未分配）"
            groups.setdefault(g, []).append(c)
        # 对接人按名下人数降序；组内按粉丝数降序
        for g in sorted(groups, key=lambda k: (-len(groups[k]), k)):
            items = sorted(groups[g],
                           key=lambda c: -int(c.get("followers") or 0))
            tot_usd = sum(float(c.get("price") or 0) for c in items) / USD_RATE
            st.markdown(
                T.sub(f"🧑 {esc(g)}　履约中 {len(items)} 位"
                      + (f" · 报价合计 ${tot_usd:,.0f}" if tot_usd else "")),
                unsafe_allow_html=True)
            cells = [_kol_cells(c) for c in items]
            T.component_html(T.table(HEADERS, cells, wrap=False),
                             height=96 + len(cells) * 52, grow=False)
        no_uc = [c for c in visible
                 if not str(c.get("channel_id") or "").startswith("UC")]
        if no_uc:
            st.caption(
                f"⚠️ {len(no_uc)} 位网红的频道ID不是 UC 开头，均播列显示 `-`："
                + "、".join(sorted({(c.get("name") or "?").strip()
                                    for c in no_uc}))
                + "。到主站把这些网红的频道链接改成 "
                  "`youtube.com/channel/UC…` 形式后点「🔄 重新同步」即可抓到。")
        st.caption("长/短视频均播 = 频道最近10条长视频、最近10条短视频"
                   "（时长≤60秒算 Shorts）各自的播放均值，7天缓存。")

# ============================ 模块二：日程日历 ============================
def _month_options():
    """可选月份：当前月 + 履约中记录的归属月 + 已排日程的月份"""
    ms = {date.today().strftime("%Y-%m")}
    for c in rows:
        pm = str(c.get("plan_month") or "").strip()[:7]
        if len(pm) == 7 and pm[4] == "-":
            ms.add(pm)
        for d in _node_dates(c).values():
            ms.add(d[:7])
    return sorted(ms, reverse=True)


with tab_cal:
    opts = _month_options()
    cur = date.today().strftime("%Y-%m")
    c1, c2 = st.columns([1, 4])
    with c1:
        sel = st.selectbox("月份", opts,
                           index=opts.index(cur) if cur in opts else 0,
                           key="mgr_cal_month")
    y, m = int(sel[:4]), int(sel[5:7])

    # 收集当月事件：{日期: [(节点, 记录)]}
    events = {}
    for c in rows:
        for node, d in _node_dates(c).items():
            if d[:7] == sel:
                events.setdefault(d, []).append((node, c))

    legend = "　".join(
        f'<span style="color:{CAL_COLOR[n]};font-weight:700">'
        f'■</span> {CAL_TAG[n]}' for n in CAL_NODES)
    people = sorted({(c.get("recruiter") or "").strip() or "（未分配）"
                     for evs in events.values() for _, c in evs})
    st.markdown(
        f'<div style="font-size:13px;margin-bottom:6px">{legend}'
        + (f'　｜　对接人：' + "　".join(
            f'<span style="color:{_rec_color(p)};font-weight:700">{esc(p)}</span>'
            for p in people) if people else "")
        + '</div>', unsafe_allow_html=True)

    today_s = date.today().strftime("%Y-%m-%d")
    weeks = _cal.Calendar(firstweekday=0).monthdatescalendar(y, m)
    head = "".join(f'<th style="border:1px solid #ececf0;padding:6px;'
                   f'background:#fafafa;font-size:12px;color:#86868b">'
                   f'{w}</th>' for w in ("一", "二", "三", "四", "五", "六", "日"))
    body = ""
    for wk in weeks:
        body += "<tr>"
        for d in wk:
            ds = d.strftime("%Y-%m-%d")
            out = d.month != m
            chips = ""
            for node, c in sorted(events.get(ds, []),
                                  key=lambda x: (x[0], x[1].get("name") or "")):
                col = _rec_color((c.get("recruiter") or "").strip() or "（未分配）")
                nm = esc((c.get("name") or "?").strip()[:18])
                who = esc((c.get("recruiter") or "").strip() or "未分配")
                chips += (
                    f'<div style="border-left:3px solid {CAL_COLOR[node]};'
                    f'background:#fff;border-radius:6px;padding:3px 5px;'
                    f'margin-top:4px;box-shadow:0 1px 2px rgba(0,0,0,.06)">'
                    f'<span style="color:{CAL_COLOR[node]};font-weight:700;'
                    f'font-size:11px">{CAL_TAG[node]}</span> '
                    f'<span style="font-size:12px;font-weight:600">{nm}</span>'
                    f'<div style="font-size:11px;color:{col}">{who}</div></div>')
            style = ("vertical-align:top;border:1px solid #ececf0;padding:5px;"
                     "height:104px;width:14.28%")
            if out:
                style += ";background:#fcfcfd;opacity:.4"
            if ds == today_s:
                style += ";background:#fff8e6;border-color:#e8c877"
            body += (f'<td style="{style}">'
                     f'<div style="font-size:12px;font-weight:700;'
                     f'color:{"#1d1d1f" if not out else "#b0b0b5"}">'
                     f'{d.day}</div>{chips}</td>')
        body += "</tr>"
    cal_html = (f'<table style="width:100%;border-collapse:collapse;'
                f'table-layout:fixed"><thead><tr>{head}</tr></thead>'
                f'<tbody>{body}</tbody></table>')
    T.component_html(cal_html, height=200, grow=True)

    n_ev = sum(len(v) for v in events.values())
    st.caption(f"{sel} 共 {n_ev} 个日程节点（初稿 "
               f"{sum(1 for v in events.values() for n, _ in v if n == '初稿交付')}"
               f" · 上传 "
               f"{sum(1 for v in events.values() for n, _ in v if n == '视频上传')}"
               f"）。日期取自各网红日程里的「初稿交付 / 视频上传」截止日。")

    # 未排日程的网红 = 管理者真正要催的人
    missing = [c for c in visible
               if len(_node_dates(c)) < len(CAL_NODES)]
    if missing:
        by_g = {}
        for c in missing:
            by_g.setdefault((c.get("recruiter") or "").strip() or "（未分配）",
                            []).append(c)
        st.markdown(T.sub(f"⚠️ 日程未填全：{len(missing)} 位"),
                    unsafe_allow_html=True)
        for g in sorted(by_g, key=lambda k: (-len(by_g[k]), k)):
            lack = []
            for c in by_g[g]:
                got = set(_node_dates(c))
                miss = [CAL_TAG[n] for n in CAL_NODES if n not in got]
                lack.append(f"{(c.get('name') or '?').strip()}"
                            f"（缺{'/'.join(miss)}）")
            st.markdown(
                f'<div style="font-size:13px;margin:4px 0">'
                f'<b style="color:{_rec_color(g)}">{esc(g)}</b>　'
                f'{esc("、".join(lack))}</div>', unsafe_allow_html=True)
        st.caption("补录入口：主站 → 对应网红卡片 → 🗓 日程 Timeline，"
                   "填好「初稿交付 / 视频上传」日期后回本页点「🔄 重新同步」。")
