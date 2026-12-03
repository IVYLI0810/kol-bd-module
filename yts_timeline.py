#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YTS 网红日程 Timeline —— 里程碑模型 + 到期判定 + 催稿文案生成

一条合作记录（网红 × 月份）对应一组里程碑，整组存进 collabs.timeline（JSONB）。
单个里程碑：
  {
    "ko":   "가편본 전달",        # 韩语标签（发给网红看的）
    "cn":   "初稿交付",           # 中文标签（运营自己看的）
    "from": "2026-12-20",        # 起始日 YYYY-MM-DD，可为 ""
    "to":   "2026-12-20",        # 截止日；单日节点与 from 相同
    "note": "전달 예정",          # 备注（拼在韩语标签后面展示）
    "done": false                 # 运营勾掉即不再提醒
  }
到期判定一律看 `to or from`（截止日），逾期项单独归一类，避免"过期就消失"。

本文件是纯模型层：不 import streamlit、不连库，GitHub Actions 定时作业可直接复用。
"""
import re
from datetime import date, datetime, timedelta

# ---------------------------------------------------------------------------
# 默认五段日程（用户实际用的韩国 YTS 节奏）
# ---------------------------------------------------------------------------
DEFAULT_MILESTONES = [
    {"ko": "제품 선정 및 구매", "cn": "选品与采购"},
    {"ko": "가편본 전달", "cn": "初稿交付"},
    {"ko": "가편본 피드백", "cn": "初稿反馈"},
    {"ko": "최종본 전달", "cn": "终稿交付"},
    {"ko": "업로드", "cn": "视频上传"},
]

# 日期片段：2026-12-23 / 2026.12.23 / 2026年12月23日 / 12/23 / 12.23 / 12월 23일 / 12月23日
_DATE_RE = re.compile(
    r"(?<!\d)(?:(\d{4})[-/.년年]\s*)?(\d{1,2})[-/.월月]\s*(\d{1,2})일?")


def _find_dates(raw, ref_year=None):
    """串里所有日期片段 → [YYYY-MM-DD]，按出现顺序。允许前后噪声（"12/22전달 예정"）。
    年份规则：写了年份就用；没写则沿用前一个片段的年份（区间里 "11/23~11/25"
    不能各自补年），再没有才按 ref_year 补，补出来早于今天视为次年。"""
    out, prev_year = [], None
    for m in _DATE_RE.finditer(str(raw or "")):
        y, mo, d = m.group(1), int(m.group(2)), int(m.group(3))
        if not (1 <= mo <= 12 and 1 <= d <= 31):
            continue
        if y:
            yy = int(y)
        elif prev_year:
            yy = prev_year
        elif ref_year:
            # 有上线月份作参照：直接按它补年，不做"过期就顺延一年"的滚动
            # （12 月档期里的 11/23 就是今年 11/23，不是明年）
            yy = int(str(ref_year)[:4])
        else:
            yy = date.today().year
            try:
                if date(yy, mo, d) < date.today():
                    yy += 1
            except ValueError:
                continue
        try:
            dt = date(yy, mo, d)
        except ValueError:
            continue
        prev_year = yy
        out.append(dt.strftime("%Y-%m-%d"))
    return out


def _one_date(s, ref_year=None):
    """单个日期串 → YYYY-MM-DD（取第一个片段），识别不出返回 ''。"""
    ds = _find_dates(s, ref_year)
    return ds[0] if ds else ""


def parse_date_span(s, ref_year=None):
    """日期串 → (from, to)。单日时两个值相同；识别不出返回 ('', '')。
    区间后段没写年份时沿用前段年份，若因此倒挂（12/28~1/2）则推到次年。"""
    ds = _find_dates(s, ref_year)
    if not ds:
        return "", ""
    if len(ds) == 1:
        return ds[0], ds[0]
    a, b = ds[0], ds[1]
    if b < a:
        b = f"{int(a[:4]) + 1}{b[4:]}"
    return a, b


def due_date(ms):
    """里程碑的到期日 = 截止日，没有则起始日。"""
    return (ms or {}).get("to") or (ms or {}).get("from") or ""


def normalize(rows):
    """任意输入 → 干净的里程碑列表（只保留四个核心字段，日期规范化）。"""
    out = []
    if isinstance(rows, dict):
        rows = rows.get("items") or []
    for r in rows or []:
        if not isinstance(r, dict):
            continue
        ko = str(r.get("ko") or "").strip()
        cn = str(r.get("cn") or "").strip()
        if not ko and not cn:
            continue
        f = _one_date(r.get("from") or r.get("date"))
        t = _one_date(r.get("to") or r.get("deadline"))
        if not f and not t:
            f, t = parse_date_span(
                r.get("span") or r.get("date_raw") or r.get("when"))
        if f and not t:
            t = f
        if t and not f:
            f = t
        if t and f and t < f:
            f, t = t, f
        out.append({
            "ko": ko,
            "cn": cn,
            "from": f,
            "to": t,
            "note": str(r.get("note") or "").strip(),
            "done": bool(r.get("done")),
        })
    return out


def default_rows(plan_month=""):
    """新建日程的起手式：五段空日期节点。"""
    rows = []
    for d in DEFAULT_MILESTONES:
        rows.append({"ko": d["ko"], "cn": d["cn"], "from": "", "to": "",
                     "note": "", "done": False})
    return rows


def label(ms):
    """展示用标签：韩语为主，备注跟在后面。"""
    ko = (ms or {}).get("ko") or (ms or {}).get("cn") or "（미정）"
    note = (ms or {}).get("note") or ""
    return f"{ko} {note}".strip() if note else ko


# ---------------------------------------------------------------------------
# 到期判定
# ---------------------------------------------------------------------------
def _d(s):
    try:
        return datetime.strptime(str(s)[:10], "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def collab_due_rows(collabs, target=None, days_before=1, include_overdue=True,
                    overdue_within=14):
    """扫全库里程碑，返回 target 日到期 / 近期已逾期的行。

    target 默认 = 今天 + days_before（即"T-1 天提醒"提醒的是明天的到期项）。
    只看在履约的记录（有上线月份且未闭环），已勾 done 的节点跳过。
    逾期项只保留 overdue_within 天内的，避免陈年欠账天天刷屏。
    返回 [{collab_id, name, owner, month, ko, cn, date, overdue, note}]，
    按 逾期优先 → 日期 → 网红名 排序。
    """
    target = _d(target) or (date.today() + timedelta(days=int(days_before or 0)))
    floor = target - timedelta(days=int(overdue_within or 0)) if overdue_within else None
    out = []
    for c in collabs or []:
        if not c.get("plan_month") or c.get("is_closed"):
            continue
        for ms in normalize(c.get("timeline")):
            dd = _d(due_date(ms))
            if not dd or ms.get("done"):
                continue
            if dd == target:
                overdue = False
            elif include_overdue and dd < target and (not floor or dd >= floor):
                overdue = True
            else:
                continue
            out.append({
                "collab_id": c.get("collab_id") or "",
                "name": c.get("name") or "",
                "owner": c.get("recruiter") or "",
                "email": c.get("email") or "",
                "month": c.get("plan_month") or "",
                "ko": ms.get("ko") or "",
                "cn": ms.get("cn") or "",
                "date": dd.strftime("%Y-%m-%d"),
                "overdue": overdue,
                "note": ms.get("note") or "",
            })
    out.sort(key=lambda x: (not x["overdue"], x["date"], x["name"]))
    return out


# 兼容别名（store 层用的名字）
collect_due = collab_due_rows


# ---------------------------------------------------------------------------
# 催稿文案
# ---------------------------------------------------------------------------
_KO_ASK = {
    "제품 선정 및 구매": "선정하신 제품과 구매 완료 여부를 회신 부탁드립니다.",
    "가편본 전달": "가편본 링크를 전달 부탁드립니다.",
    "가편본 피드백": "가편본 검토 피드백을 전달드릴 예정이니 확인 부탁드립니다.",
    "최종본 전달": "최종본 링크를 전달 부탁드립니다.",
    "업로드": "업로드 완료 후 링크를 공유 부탁드립니다.",
}


def milestone_copy(ms, collab=None, tone="polite"):
    """生成发给网红的中韩双语催稿文案（邮件正文用）。

    返回 {"subject": str, "body": str, "ko": str, "cn": str}。
    正文韩语在前（发给韩国创作者），中文在后（运营留档/自读）。
    """
    ms = ms or {}
    collab = collab or {}
    name = (collab.get("name") or "").strip()
    ko_label = ms.get("ko") or ms.get("cn") or "일정"
    cn_label = ms.get("cn") or ko_label
    note = (ms.get("note") or "").strip()
    dd = due_date(ms)
    f, t = ms.get("from") or "", ms.get("to") or ""
    if f and t and f != t:
        span = f"{_ko_date(f)} ~ {_ko_date(t)}"
        span_cn = f"{_cn_date(f)} ~ {_cn_date(t)}"
    elif dd:
        span = _ko_date(dd)
        span_cn = _cn_date(dd)
    else:
        span = span_cn = "미정 / 待定"

    hi = f"{name}님, 안녕하세요!" if name else "안녕하세요!"
    ask = _KO_ASK.get(ko_label, "해당 일정을 확인·회신 부탁드립니다.")
    ko = (
        f"{hi}\n\n"
        f"AliExpress 캠페인 일정 안내드립니다.\n\n"
        f"· 일정: {ko_label}"
        + (f" ({note})" if note else "")
        + f"\n· 기한: {span}\n\n"
        f"{ask}\n"
        f"일정 조정이 필요하시면 회신 부탁드립니다. 감사합니다."
    )
    cn = (
        f"【日程提醒】{name or '该网红'} · {cn_label}\n"
        f"截止：{span_cn}"
        + (f"（{note}）" if note else "")
        + "\n请运营及时通知/回收网红信息。"
    )
    subject = f"[AliExpress] {ko_label} 일정 안내 · {span}" if name \
        else f"[AliExpress] {ko_label} 일정 안내"
    return {"subject": subject, "body": ko, "ko": ko, "cn": cn}


def _ko_date(s):
    d = _d(s)
    return f"{d.year}년 {d.month}월 {d.day}일" if d else ""


def _cn_date(s):
    d = _d(s)
    return d.strftime("%Y-%m-%d") if d else ""


def format_span(ms):
    """列表展示用的日期串：单日 → 12/20，区间 → 11/23~11/25。"""
    f, t = (ms or {}).get("from") or "", (ms or {}).get("to") or ""
    if f and t and f != t:
        return f"{_md(f)}~{_md(t)}"
    return _md(t or f) or "-"


def state_of(ms, today=None, soon_days=7):
    """里程碑展示状态：done（已勾）> over（已逾期）> soon（soon_days 内到期）> ''。"""
    if (ms or {}).get("done"):
        return "done"
    dd = _d(due_date(ms))
    if not dd:
        return ""
    today = today or date.today()
    if dd < today:
        return "over"
    if dd <= today + timedelta(days=int(soon_days or 0)):
        return "soon"
    return ""


def _md(s):
    d = _d(s)
    return f"{d.month}/{d.day}" if d else ""
