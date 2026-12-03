#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YTS 每日定时推送（由 GitHub Actions 定时运行，见 .github/workflows/daily-push.yml）

每天 10:00 / 16:00（北京时间）：
  1) 待审核清单 → 群机器人发到审核群 @对接同学
  2) 待投放清单 → 投放群机器人 @投放负责人

数据源 = Supabase 共享库（yts_supabase_store）。
2026-12-03 整改：原先读钉钉宜搭（YidaBDDB），但 2026-11 已定案强制切 Supabase，
宜搭那张表不再更新 → 推的清单是死数据。现改为与主站同一份库。

日程到期提醒（T-1 天）不在本脚本里，见 yts_deadline_push.py：
那个每天只跑一次，避免一天两推刷屏。

手动运行：python3 yts_daily_push.py            （真实发送）
          python3 yts_daily_push.py --dry-run  （只打印清单不发送）
"""
import os
import sys

import yts_notify as N
import yts_roster as R
from yts_supabase_store import YTSStore


def collect(store):
    """拆出待审核 / 待投放两份清单（名字对齐团队名单，保证 @ 得到人）"""
    roster = R.get_members()

    def canon(name):
        """名字对齐团队名单；匹配不上就保留原样（match_name 匹配不到返回 ''）"""
        return (R.match_name(name, roster) if roster else "") or name

    pending_review = [(canon(c.get("name") or c.get("collab_id") or "?"),
                       c.get("video_link") or "")
                      for c in store.list_pending_reviews()]
    pending_ad = [(canon(r.get("name") or "?"), r.get("channel_url") or "")
                  for r in store.list_ad_table()
                  if r.get("ad_needed") and not r.get("ad_done")]
    return pending_review, pending_ad


def main():
    dry = "--dry-run" in sys.argv
    store = YTSStore()
    pending_review, pending_ad = collect(store)
    print(f"待审核 {len(pending_review)} 条 / 待投放 {len(pending_ad)} 条")

    if dry:
        print("--- 待审核 ---")
        for nm, url in pending_review:
            print(f"  {nm} | {url}")
        print("--- 待投放 ---")
        for nm, url in pending_ad:
            print(f"  {nm} | {url}")
        return

    liaison = os.environ.get("DINGTALK_LIAISON", "") or "Minjeong"
    ok1, m1 = N.notify_daily_review(pending_review, reviewer=liaison)
    print(f"[待审核推送] ok={ok1} | {m1}")
    ok2, m2 = N.notify_daily_ad(pending_ad)
    print(f"[待投放推送] ok={ok2} | {m2}")
    if not (ok1 and ok2):
        sys.exit(1)


if __name__ == "__main__":
    main()
