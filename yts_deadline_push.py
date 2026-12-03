#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YTS 日程到期提醒（由 GitHub Actions 定时运行，见 .github/workflows/deadline-reminder.yml）

每天北京时间 10:00 跑一次：扫全库 collabs.timeline，把**明天到期**（以及近 14 天内
已逾期）的里程碑汇总成一条钉钉群消息，按负责人分组并 @ 对应运营，
让运营及时去通知/回收网红信息。

数据源 = Supabase 共享库（yts_supabase_store），与主站同一份，不再读钉钉宜搭。

手动运行：python3 yts_deadline_push.py                    （真实发送，提醒明天）
          python3 yts_deadline_push.py --dry-run          （只打印不发送）
          python3 yts_deadline_push.py --date 2026-12-25  （改目标到期日，便于回看/预览）
          python3 yts_deadline_push.py --days 0           （提醒"今天"到期，默认 1 = T-1）
"""
import sys
from datetime import date, datetime, timedelta

import yts_notify as N
import yts_roster as R
import yts_timeline as TL
from yts_supabase_store import YTSStore


def _arg(flag, default=None):
    """--date 2026-12-25 / --days 1 这类带值参数"""
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


def collect(store, target, days_before):
    rows = TL.collect_due(store.list_all(), target=target,
                          days_before=days_before)
    # 负责人名字对齐团队名单，避免"艾薇李/ivylie"两种写法 @ 不到人
    roster = R.get_members()
    for r in rows:
        canon = R.match_name(r.get("owner"), roster) if roster else ""
        if canon:
            r["owner"] = canon
    return rows


def main():
    dry = "--dry-run" in sys.argv
    days = int(_arg("--days", "1"))
    raw = _arg("--date")
    target = (datetime.strptime(raw, "%Y-%m-%d").date() if raw
              else date.today() + timedelta(days=days))
    label = target.strftime("%Y-%m-%d")

    store = YTSStore()
    rows = collect(store, label, days)
    n_over = sum(1 for r in rows if r["overdue"])
    print(f"到期日 {label}（T-{days}）：命中 {len(rows)} 건，其中逾期 {n_over} 건")
    for r in rows[:50]:
        print(f"  [{'逾期' if r['overdue'] else '到期'}] {r['name']} · "
              f"{r['ko'] or r['cn']} · {r['date']} · 负责人 {r['owner'] or '-'}")
    if len(rows) > 50:
        print(f"  … 외 {len(rows) - 50} 건")

    if dry:
        print("--- dry-run：未发送 ---")
        return

    ok, msg = N.notify_deadline_summary(rows, target=label)
    print(f"[日程到期提醒] ok={ok} | {msg}")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
