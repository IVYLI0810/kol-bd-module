#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YTS 网红管理系统 - 视觉主题（裸粉 · Apple 极简）

设计语言：近白粉底 + 白卡片 + 发丝分割线 + 小圆角 + 轻阴影
字号 13px 起步、字重 500-600、主色 #1d1d1f、点缀粉 #c2507a
"""

THEME_CSS = """
<style>
html, body, [class*="css"] {
    font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'PingFang SC',
                 'Microsoft YaHei', sans-serif;
}
html {font-size: 14px;}
.stApp {background: #faf4f6 !important;}
section.main .block-container {max-width: 1180px; padding-top: 1.6rem;}
#MainMenu, footer {visibility: hidden;}
body, p, span, div, label {color: #1d1d1f;}

/* ---------- 头部 ---------- */
.yheader {margin: 2px 0 14px 0;}
.yheader h1 {font-size: 21px; font-weight: 700; color: #1d1d1f; margin: 0;
    letter-spacing: -.2px;}
.yheader h1::before {content: ""; display: inline-block; width: 8px; height: 8px;
    border-radius: 50%; background: #e39ab1; margin-right: 9px; vertical-align: 2px;}
.yheader p {font-size: 12.5px; font-weight: 500; color: #86868b; margin: 5px 0 0 17px;}
.yheader.center {text-align: center;}
.yheader.center p {margin: 5px 0 0 0;}

/* ---------- 统计卡 ---------- */
.ystats {display: flex; gap: 10px; margin: 4px 0 16px 0;}
.ystat {flex: 1; background: #fff; border: 1px solid #f1e4e8; border-radius: 14px;
    padding: 12px 16px; box-shadow: 0 1px 2px rgba(29,29,31,.03);}
.ystat .n {font-size: 22px; font-weight: 700; letter-spacing: -.3px;}
.ystat .l {font-size: 12px; font-weight: 600; color: #86868b; margin-top: 1px;}
.c-pink .n {color: #c2507a;} .c-purple .n {color: #7a5fd0;}
.c-green .n {color: #1a7f4b;} .c-amber .n {color: #b26a09;}

/* ---------- 徽章 ---------- */
.ybadge {display: inline-block; padding: 2px 10px; border-radius: 999px;
    font-size: 11px; font-weight: 600; white-space: nowrap;}
.b-gray {background: #f2f2f4; color: #6e6e73;}
.b-pink {background: #fdeef3; color: #c2507a;}
.b-green {background: #e5f6ec; color: #1a7f4b;}
.b-amber {background: #fdf4e0; color: #b26a09;}
.b-red {background: #fdecec; color: #c0392b;}
.b-purple {background: #f1edfb; color: #7a5fd0;}

/* ---------- 卡片 ---------- */
.ycard {background: #fff; border: 1px solid #f1e4e8; border-radius: 14px;
    padding: 12px 16px; margin: 8px 0; box-shadow: 0 1px 2px rgba(29,29,31,.03);}
.ycard .nm {display: block; font-size: 14px; font-weight: 600; color: #1d1d1f;}
.ycard .mt {display: block; font-size: 12px; font-weight: 500; color: #86868b;
    margin-top: 3px;}
a.ycard {display: block; text-decoration: none; color: inherit;
    transition: box-shadow .15s ease, transform .15s ease;}
a.ycard, a.ycard * {text-decoration: none !important; color: inherit;}
a.ycard .mt {color: #86868b;}
a.ycard:hover {box-shadow: 0 5px 16px rgba(190,120,145,.14); transform: translateY(-1px);}
a.ycard.closed {border-color: #cdead8;
    box-shadow: 0 0 0 1px #ddf2e5, 0 4px 16px rgba(52,199,123,.16);}
.closed-tag {font-size: 11px; font-weight: 600; color: #1a7f4b;}

/* 三分支进度点 */
.bdots {display: inline-flex; gap: 4px; vertical-align: 1px;}
.bdot {width: 7px; height: 7px; border-radius: 50%; background: #eadfe3;}
.bdot.on {background: #3fbf7f;}

/* 原生容器 → 白卡片：容器内首元素放 .ycard-box 标记，:has() 命中外层 */
.ycard-box {display: none;}
div[data-testid="stVerticalBlock"]:has(> div.element-container .ycard-box) {
    border: 1px solid #f1e4e8 !important; border-radius: 14px !important;
    background: #fff !important; padding: 12px 14px !important;
    margin: 8px 0 !important; box-shadow: 0 1px 2px rgba(29,29,31,.03) !important;
}

/* ---------- 真实表格 ---------- */
.yts-tablewrap {background: #fff; border: 1px solid #f1e4e8; border-radius: 14px;
    padding: 4px 8px; box-shadow: 0 1px 2px rgba(29,29,31,.03); overflow-x: auto;}
table.yts-table {width: 100%; border-collapse: collapse; font-size: 13px;}
.yts-table th {text-align: left; font-size: 12px; color: #86868b; font-weight: 600;
    padding: 9px 10px; border-bottom: 1px solid #f0e4e8; white-space: nowrap;}
.yts-table td {padding: 9px 10px; border-bottom: 1px solid #f6eef1; font-weight: 500;
    color: #1d1d1f; vertical-align: middle;}
.yts-table tr:last-child td {border-bottom: none;}
.yts-table tr:hover td {background: #fdf9fa;}
.yts-table .num {font-variant-numeric: tabular-nums;}
.yts-link {color: #c2688a; font-weight: 600; text-decoration: none;}
.yts-link:hover {text-decoration: underline;}
a.act, .act {display: inline-block; padding: 3px 12px; border-radius: 999px;
    background: #fdeef3; color: #c2507a; font-size: 12px; font-weight: 600;
    text-decoration: none !important; white-space: nowrap;}
a.act:hover, .act:hover {background: #fbdce7; text-decoration: none !important;}
a.act-y, .act-y {background: #fdf3d3; color: #a07a00;}
a.act-y:hover, .act-y:hover {background: #fae9b3;}
a.act-b, .act-b {background: #ddebfb; color: #2b6cb0;}
a.act-b:hover, .act-b:hover {background: #c8def5;}
a.nl {color: inherit; text-decoration: none; font-weight: 700;}
a.nl:hover {color: #0a84ff; text-decoration: underline;}
a.act-u, .act-u {background: #f0f0f2; color: #86868b;}
a.act-u:hover, .act-u:hover {background: #e4e4e7; color: #555555;}

/* ---------- 流程图（单块渲染，横向） ---------- */
.yts-steps {display: flex; margin: 10px 0 20px 0;}
.ystep {flex: 1; display: flex; flex-direction: column; align-items: center;
    position: relative; min-width: 0;}
.ystep .dot {width: 28px; height: 28px; border-radius: 50%; display: flex;
    align-items: center; justify-content: center; font-size: 12px; font-weight: 700;
    background: #f3ecef; color: #a89aa1; border: 1px solid #ecdfe4; z-index: 1;}
.ystep.done .dot {background: #e5f6ec; color: #1a7f4b; border-color: #bfe6cf;}
.ystep.doing .dot {background: #fdeef3; color: #c2507a; border-color: #f0c3d4;}
.ystep .lbl {margin-top: 6px; font-size: 11.5px; font-weight: 600; color: #86868b;
    text-align: center; line-height: 1.35;}
.ystep.done .lbl {color: #1a7f4b;}
.ystep.doing .lbl {color: #c2507a;}
.ystep:not(:last-child)::after {content: ""; position: absolute; top: 14px;
    left: calc(50% + 18px); width: calc(100% - 36px); height: 2px; background: #efe3e8;}
.ystep.done:not(:last-child)::after {background: #cdead8;}

/* ---------- 原生可点流程条（隐形按钮覆盖，点击=轻量刷新） ---------- */
.stepnode {display: flex; flex-direction: column; align-items: center;
    min-width: 0; padding: 4px 0 2px 0;}
.stepnode .dot {width: 28px; height: 28px; border-radius: 50%; display: flex;
    align-items: center; justify-content: center; font-size: 12px; font-weight: 700;
    background: #f3ecef; color: #a89aa1; border: 1px solid #ecdfe4;
    position: relative; z-index: 1; transition: box-shadow .12s ease;}
.stepnode.done .dot {background: #e5f6ec; color: #1a7f4b; border-color: #bfe6cf;}
.stepnode.doing .dot {background: #fdeef3; color: #c2507a; border-color: #f0c3d4;}
.stepnode .lbl {margin-top: 6px; font-size: 11.5px; font-weight: 600; color: #86868b;
    text-align: center; line-height: 1.35; white-space: nowrap; overflow: hidden;
    text-overflow: ellipsis; max-width: 100%;}
.stepnode.done .lbl {color: #1a7f4b;}
.stepnode.doing .lbl {color: #c2507a;}
div[data-testid="stColumn"]:has(.stepnode) {position: relative;}
div[data-testid="stColumn"]:has(.stepnode):not(:last-child)::after {content: "";
    position: absolute; top: 18px; left: calc(50% + 18px); right: calc(-50% + 18px);
    height: 2px; background: #efe3e8;}
div[data-testid="stColumn"]:has(.stepnode.done):not(:last-child)::after {background: #cdead8;}
div[data-testid="stColumn"]:has(.stepnode):hover .dot {box-shadow: 0 2px 8px rgba(190,120,145,.25);}
.stepnode.sel .dot {box-shadow: 0 0 0 3px #fff, 0 0 0 5px #dd8fa8;}
.stepnode.sel .lbl {color: #1d1d1f;}
div[data-testid="stColumn"]:has(.stepnode) button {position: absolute !important;
    inset: 0 !important; width: 100% !important; height: 100% !important;
    opacity: 0 !important; cursor: pointer; z-index: 6; margin: 0 !important;
    padding: 0 !important; box-shadow: none !important;}
div[data-testid="stColumn"]:has(.stepnode) button:focus,
div[data-testid="stColumn"]:has(.stepnode) button:active {outline: none !important;
    box-shadow: none !important;}

/* 分支小卡 */
.ybranch {border: 1px solid #f1e4e8; border-radius: 12px; background: #fff;
    padding: 10px 12px; height: 100%;}
.ybranch.done {background: #f2fbf6; border-color: #cdead8;}
.ybranch .bt {font-size: 12.5px; font-weight: 600; color: #1d1d1f;}
.ybranch .bd {font-size: 11.5px; font-weight: 500; color: #86868b; margin-top: 2px;}

/* ---------- 杂项 ---------- */
.ymonth {display: inline-block; font-size: 12px; font-weight: 700; color: #c2507a;
    background: #fdeef3; padding: 3px 14px; border-radius: 999px; margin: 12px 0 2px 0;}
.yempty {border: 1px dashed #e5cdd6; border-radius: 14px; padding: 20px;
    text-align: center; color: #9a8b91; font-size: 12.5px; font-weight: 500;
    background: #fffdfe; margin: 8px 0;}
.ysub {font-size: 15px; font-weight: 700; color: #1d1d1f; margin: 14px 0 6px 0;}
.yfoot {margin-top: 26px; color: #a89aa1; font-size: 11.5px; font-weight: 500;
    text-align: center;}

/* ---------- 原生控件微调 ---------- */
.stButton > button {
    border-radius: 10px !important; border: 1px solid #e8d8dd !important;
    background: #fff !important; color: #1d1d1f !important;
    font-weight: 600 !important; font-size: 12.5px !important;
    height: 34px !important; padding: 0 14px !important;
    box-shadow: none !important; transition: background .12s ease !important;
}
.stButton > button:hover {background: #fdf3f6 !important; border-color: #e3c4cf !important;}
.stButton > button[kind="primary"] {
    background: #dd8fa8 !important; border-color: #dd8fa8 !important;
    color: #fff !important;
}
.stButton > button[kind="primary"]:hover {background: #d57f99 !important;}
.stFormSubmitButton > button {
    border-radius: 10px !important; border: 1px solid #e8d8dd !important;
    background: #fff !important; color: #1d1d1f !important;
    font-weight: 600 !important; font-size: 12.5px !important;
    height: 34px !important; padding: 0 14px !important;
}
.stFormSubmitButton > button[kind="primaryFormSubmit"] {
    background: #dd8fa8 !important; border-color: #dd8fa8 !important;
    color: #fff !important;
}
.stFormSubmitButton > button[kind="primaryFormSubmit"]:hover {background: #d57f99 !important;}
button[data-testid="stNumberInputStepDown"],
button[data-testid="stNumberInputStepUp"] {display: none !important;}
.stTextInput input, .stNumberInput input, .stTextArea textarea,
div[data-baseweb="select"] > div {
    border-radius: 10px !important; border: 1px solid #e8d8dd !important;
    background: #fff !important; font-weight: 500 !important; font-size: 13px !important;
}
.stNumberInput input::-webkit-outer-spin-button,
.stNumberInput input::-webkit-inner-spin-button {-webkit-appearance: none;}
label, .stTextInput label, .stNumberInput label, .stSelectbox label {
    font-size: 12.5px !important; font-weight: 600 !important; color: #6e6e73 !important;
}
div[data-testid="stModal"] > div {border-radius: 18px !important; border: 1px solid #f1e4e8;}
div[data-testid="stExpander"] {border: 1px solid #f1e4e8; border-radius: 14px;
    background: #fff;}
div[data-testid="stTabs"] ul[role="tablist"] {gap: 4px;}
div[data-testid="stTabs"] button[role="tab"] {font-size: 13px; font-weight: 600;
    color: #86868b;}
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {color: #c2507a;}
.stToast {border-radius: 12px !important;}

/* ---------- 日程 Timeline（竖式里程碑，详情页右栏） ---------- */
.ytl-wrap {background: #fff; border: 1px solid #f1e4e8; border-radius: 14px;
    padding: 14px 16px 6px 16px; box-shadow: 0 1px 2px rgba(29,29,31,.03);
    margin: 4px 0 16px 0;}
.ytl-hd {font-size: 13px; font-weight: 700; color: #1d1d1f; margin-bottom: 10px;
    display: flex; align-items: baseline; gap: 8px;}
.ytl-hd .cnt {font-size: 11.5px; font-weight: 600; color: #86868b;}
.ytl {position: relative; padding-left: 22px;}
.ytl::before {content: ""; position: absolute; left: 7px; top: 8px; bottom: 14px;
    width: 2px; background: #f0e4e8; border-radius: 2px;}
.ytl-item {position: relative; padding-bottom: 14px;}
.ytl-item:last-child {padding-bottom: 6px;}
.ytl-dot {position: absolute; left: -22px; top: 3px; width: 16px; height: 16px;
    border-radius: 50%; background: #fff; border: 2px solid #e3d4da;
    box-sizing: border-box;}
.ytl-done .ytl-dot {background: #3fbf7f; border-color: #3fbf7f;}
.ytl-done .ytl-dot::after {content: "✓"; position: absolute; left: 1px; top: -3px;
    font-size: 10px; font-weight: 800; color: #fff;}
.ytl-soon .ytl-dot {border-color: #e8a33d; background: #fdf4e0;}
.ytl-over .ytl-dot {border-color: #d9534f; background: #fdecec;}
.ytl-over .ytl-dot::after {content: "!"; position: absolute; left: 4px; top: -3px;
    font-size: 11px; font-weight: 800; color: #c0392b;}
.ytl-lb {font-size: 13px; font-weight: 600; color: #1d1d1f; line-height: 1.4;}
.ytl-done .ytl-lb {color: #86868b; text-decoration: line-through;}
.ytl-note {font-size: 11.5px; font-weight: 500; color: #a08d95; margin-left: 4px;}
.ytl-mt {font-size: 11.5px; font-weight: 600; color: #86868b; margin-top: 2px;
    font-variant-numeric: tabular-nums;}
.ytl-over .ytl-mt {color: #c0392b;}
.ytl-soon .ytl-mt {color: #b26a09;}
.ytl-tag {display: inline-block; padding: 1px 8px; border-radius: 999px;
    font-size: 10.5px; font-weight: 700; margin-left: 6px; vertical-align: 1px;}
.ytl-tag.over {background: #fdecec; color: #c0392b;}
.ytl-tag.soon {background: #fdf4e0; color: #b26a09;}
.ytl-tag.done {background: #e5f6ec; color: #1a7f4b;}
.ytl-empty {font-size: 12.5px; font-weight: 500; color: #a89aa1; padding: 6px 0 12px 0;}
</style>
"""

# ------------------------- 生成器 -------------------------

BADGE_MAP = {
    "未发邮件": "b-gray", "已回流活动": "b-green", "已发邮件": "b-amber",
    "洽谈中": "b-amber", "履约中": "b-purple", "已闭环": "b-green",
    "待审核": "b-amber", "已通过": "b-green", "复审通过": "b-green",
    "已驳回": "b-red", "复审中": "b-purple", "修改中": "b-red",
    "未发送": "b-gray", "已发送": "b-green", "未签署": "b-gray", "已签署": "b-green",
    "待校验": "b-gray", "校验通过": "b-green", "拍摄中": "b-amber", "已完成": "b-green",
    "未下单": "b-gray", "已下单": "b-purple", "已收货": "b-green",
}


def badge(text: str) -> str:
    cls = BADGE_MAP.get(text, "b-gray")
    return f'<span class="ybadge {cls}">{text}</span>'


def header(title: str, sub: str, center: bool = False) -> str:
    cls = "yheader center" if center else "yheader"
    return f'<div class="{cls}"><h1>{title}</h1><p>{sub}</p></div>'


def stats_row(items: list, narrow=False) -> str:
    """items: [(标签, 数量, 颜色类 c-pink/c-purple/c-green/c-amber)]
    narrow=True 限宽 640px 居中；narrow=整数 时按指定像素限宽居中
    （卡片少/内容窄时避免单卡过宽空旷）"""
    style = ""
    if narrow is True:
        style = ' style="max-width:640px;margin-left:auto;margin-right:auto"'
    elif isinstance(narrow, int):
        style = (f' style="max-width:{narrow}px;'
                 'margin-left:auto;margin-right:auto"')
    html = f'<div class="ystats"{style}>'
    for label, n, cls in items:
        html += (f'<div class="ystat {cls}"><div class="n">{n}</div>'
                 f'<div class="l">{label}</div></div>')
    return html + "</div>"


def timeline_card(items: list, title: str = "🗓 日程 Timeline",
                  count: str = "") -> str:
    """竖式日程卡（详情页右栏）。
    items: [{'label': str, 'note': str, 'meta': str, 'state': str}]
      state ∈ {"done", "over", "soon", ""}；label/meta/note 需已转义。
    空列表时给一句占位提示，避免出现"右边一大片白"。"""
    head = f'<div class="ytl-hd">{title}'
    if count:
        head += f'<span class="cnt">{count}</span>'
    head += "</div>"
    if not items:
        return (f'<div class="ytl-wrap">{head}<div class="ytl-empty">'
                '未安排日程 · 일정이 비어 있습니다 — 点下方「编辑日程」添加节点</div></div>')
    tag = {"over": '<span class="ytl-tag over">逾期</span>',
           "soon": '<span class="ytl-tag soon">临近</span>',
           "done": '<span class="ytl-tag done">완료</span>'}
    body = ""
    for it in items:
        st_cls = (it.get("state") or "").strip()
        body += ('<div class="ytl-item'
                 + (f" ytl-{st_cls}" if st_cls else "")
                 + '" style="position:relative">')
        body += '<div class="ytl-dot"></div><div class="ytl-lb">' + it.get("label", "")
        if it.get("note"):
            body += f'<span class="ytl-note">{it["note"]}</span>'
        body += tag.get(st_cls, "") + "</div>"
        if it.get("meta"):
            body += f'<div class="ytl-mt">{it["meta"]}</div>'
        body += "</div>"
    return f'<div class="ytl-wrap">{head}<div class="ytl">{body}</div></div>'


def sub(text: str) -> str:
    return f'<div class="ysub">{text}</div>'


def empty_hint(text: str) -> str:
    return f'<div class="yempty">{text}</div>'


def month_tag(m: str) -> str:
    return f'<div class="ymonth">{m}</div>'


def foot(text: str) -> str:
    return f'<div class="yfoot">{text}</div>'


def ycard_open() -> str:
    """放在 st.container() 内第一行，把整个容器变成白卡片"""
    return '<div class="ycard-box"></div>'


def branch_dots(branches: dict) -> str:
    html = '<span class="bdots">'
    for k in ("guideline", "contract", "gmc"):
        html += f'<span class="bdot{" on" if branches.get(k) else ""}"></span>'
    return html + "</span>"


def table(headers: list, rows: list, wrap: bool = True) -> str:
    """rows: 二维列表，单元格为安全 HTML 字符串；wrap=False 时不包外框（组件内用）"""
    th = "".join(f"<th>{h}</th>" for h in headers)
    body = ""
    for r in rows:
        body += "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>"
    inner = (f'<table class="yts-table"><thead><tr>{th}</tr></thead>'
             f'<tbody>{body}</tbody></table>')
    return f'<div class="yts-tablewrap">{inner}</div>' if wrap else inner


def steps_bar(steps: list, selected: int = None, nav_id: str = None) -> str:
    """steps: [(标签, 状态 done/doing/todo)]，横向流程条。
    nav_id 给定时节点可点（iframe 内 data-nav 跳转 ?detail&step），
    selected 为当前展开的节点索引（高亮圈）。"""
    html = '<div class="yts-steps">'
    for i, (label, state) in enumerate(steps):
        icon = "✓" if state == "done" else str(i + 1)
        sel = " sel" if i == selected else ""
        inner = (f'<div class="dot">{icon}</div><div class="lbl">{label}</div>')
        if nav_id:
            html += (f'<a class="ystep {state}{sel}" '
                     f'data-nav="#step={i}">{inner}</a>')
        else:
            html += f'<div class="ystep {state}{sel}">{inner}</div>'
    return html + "</div>"


def name_card(c: dict, node: str, nav_extra: str = "", nav_index: int = None) -> str:
    """履约右栏卡片：整卡可点进详情。
    nav_index 给定 → 走 #detail=<idx>：由 iframe JS「按下」紧跟本 iframe 的隐藏
    原生按钮完成会话内跳转（不整页刷新，消除白屏+回顶+重连）；
    nav_index 为 None → 退回旧的 ?detail= 整页跳转（兜底/深链用）。
    徽章与进度点始终可见"""
    from urllib.parse import quote
    closed = c.get("is_closed")
    cls = "ycard closed" if closed else "ycard"
    tag = ' <span class="closed-tag">已闭环</span>' if closed else ""
    if nav_index is None:
        nav = f'?detail={quote(str(c["collab_id"]), safe="")}{nav_extra}'
    else:
        nav = f'#detail={nav_index}'
    return (f'<a class="{cls}" '
            f'data-nav="{nav}">'
            f'<span class="nm">{c["name"]}{tag}</span>'
            f'<span class="mt"><span class="mt-txt">{c.get("category") or "-"} · '
            f'{c.get("followers", 0):,} 粉丝</span>{badge(node)} '
            f'{branch_dots(c.get("branches", {}))}</span></a>')


def branch_card(t: str, done: bool, desc: str) -> str:
    cls = "ybranch done" if done else "ybranch"
    return (f'<div class="{cls}"><div class="bt">{t}</div>'
            f'<div class="bd">{desc}</div></div>')


# ------------------------- 可点击组件（iframe 内跳转） -------------------------
# Streamlit 前端会吞掉 st.markdown 里同源 <a> 的点击，故表格行操作 / 整卡点击
# 改走 components.v1.html：同域 iframe 内用 JS 驱动父窗口跳转（?xxx=yyy）。

COMP_CSS = """
* {box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont,
   'SF Pro Text', 'PingFang SC', 'Microsoft YaHei', sans-serif;}
html, body {height: 100%;}
/* 内容超出 iframe 高度时内部滚动（细滚动条），不再直接裁掉 */
body {margin: 0; background: transparent; overflow-y: auto;
    scrollbar-width: thin; scrollbar-color: #e5cdd6 transparent;}
body::-webkit-scrollbar {width: 6px;}
body::-webkit-scrollbar-thumb {background: #e5cdd6; border-radius: 3px;}
body::-webkit-scrollbar-track {background: transparent;}
table.yts-table {width: 100%; border-collapse: collapse; font-size: 13px;
    background: #fff; border: 1px solid #f1e4e8; border-radius: 14px;}
.yts-table th {text-align: left; font-size: 12px; color: #86868b; font-weight: 600;
    padding: 9px 10px; border-bottom: 1px solid #f0e4e8; white-space: nowrap;}
.yts-table td {padding: 9px 10px; border-bottom: 1px solid #f6eef1; font-weight: 500;
    color: #1d1d1f; vertical-align: middle;}
.yts-table tr:last-child td {border-bottom: none;}
.yts-table tr:hover td {background: #fdf9fa;}
.yts-table .num {font-variant-numeric: tabular-nums;}
a.act {display: inline-block; padding: 3px 12px; border-radius: 999px;
    background: #fdeef3; color: #c2507a; font-size: 12px; font-weight: 600;
    text-decoration: none; white-space: nowrap; cursor: pointer;}
a.act:hover {background: #fbdce7;}
a.act-y {background: #fdf3d3; color: #a07a00;}
a.act-y:hover {background: #fae9b3;}
a.act-b {background: #ddebfb; color: #2b6cb0;}
a.act-b:hover {background: #c8def5;}
a.act-del {background: #fdecec; color: #c0392b;}
a.act-del:hover {background: #fbd4d4;}
.yts-steps {display: flex; margin: 6px 4px 4px 4px;}
a.ystep {flex: 1; display: flex; flex-direction: column; align-items: center;
    position: relative; min-width: 0; text-decoration: none; cursor: pointer;}
.ystep .dot {width: 28px; height: 28px; border-radius: 50%; display: flex;
    align-items: center; justify-content: center; font-size: 12px; font-weight: 700;
    background: #f3ecef; color: #a89aa1; border: 1px solid #ecdfe4; z-index: 1;
    transition: box-shadow .12s ease;}
a.ystep:hover .dot {box-shadow: 0 2px 8px rgba(190,120,145,.25);}
.ystep.sel .dot {box-shadow: 0 0 0 3px #fff, 0 0 0 5px #dd8fa8;}
.ystep.done .dot {background: #e5f6ec; color: #1a7f4b; border-color: #bfe6cf;}
.ystep.doing .dot {background: #fdeef3; color: #c2507a; border-color: #f0c3d4;}
.ystep .lbl {margin-top: 6px; font-size: 11.5px; font-weight: 600; color: #86868b;
    text-align: center; line-height: 1.35;}
.ystep.done .lbl {color: #1a7f4b;}
.ystep.doing .lbl {color: #c2507a;}
.ystep.sel .lbl {color: #1d1d1f;}
.ystep:not(:last-child)::after {content: ""; position: absolute; top: 14px;
    left: calc(50% + 18px); width: calc(100% - 36px); height: 2px; background: #efe3e8;}
.ystep.done:not(:last-child)::after {background: #cdead8;}
.ybadge {display: inline-block; padding: 2px 10px; border-radius: 999px;
    font-size: 11px; font-weight: 600; white-space: nowrap;}
.b-gray {background: #f2f2f4; color: #6e6e73;} .b-pink {background: #fdeef3; color: #c2507a;}
.b-green {background: #e5f6ec; color: #1a7f4b;} .b-amber {background: #fdf4e0; color: #b26a09;}
.b-red {background: #fdecec; color: #c0392b;} .b-purple {background: #f1edfb; color: #7a5fd0;}
.ymonth {display: inline-block; font-size: 12px; font-weight: 700; color: #c2507a;
    background: #fdeef3; padding: 3px 14px; border-radius: 999px; margin: 10px 0 2px 0;}
.ycard {display: block; background: #fff; border: 1px solid #f1e4e8; border-radius: 14px;
    padding: 12px 16px; margin: 8px 0; cursor: pointer; height: 64px; overflow: hidden;
    box-shadow: 0 1px 2px rgba(29,29,31,.03); transition: box-shadow .15s ease;}
.ycard:hover {box-shadow: 0 5px 16px rgba(190,120,145,.14);}
.ycard.closed {border-color: #cdead8;
    box-shadow: 0 0 0 1px #ddf2e5, 0 4px 16px rgba(52,199,123,.16);}
.ycard .nm {display: block; font-size: 14px; font-weight: 600; color: #1d1d1f;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}
.ycard .mt {display: flex; align-items: center; gap: 6px; font-size: 12px;
    font-weight: 500; color: #86868b; margin-top: 3px;}
.ycard .mt-txt {flex: 1; min-width: 0; white-space: nowrap; overflow: hidden;
    text-overflow: ellipsis;}
.closed-tag {font-size: 11px; font-weight: 600; color: #1a7f4b;}
.bdots {display: inline-flex; gap: 4px; vertical-align: 1px;}
.bdot {width: 7px; height: 7px; border-radius: 50%; background: #eadfe3;}
.bdot.on {background: #3fbf7f;}
"""

COMP_JS = r"""
<script>
// 父页面里紧跟在 iframe 之后的隐藏原生按钮（点击靶子，加载后隐藏）
function followingButtons(fe, n) {
    var all = window.parent.document.querySelectorAll('button');
    var out = [];
    for (var i = 0; i < all.length; i++) {
        if (fe.compareDocumentPosition(all[i]) & 4 /* FOLLOWING */) out.push(all[i]);
        if (out.length === n) break;
    }
    return out;
}
function stepButtons() { return followingButtons(window.frameElement, 8); }
document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-nav]');
    if (!a) return;
    e.preventDefault();
    var nav = a.getAttribute('data-nav') || '';
    if (nav.indexOf('#step=') === 0) {
        // 流程节点：不整页刷新，"按下"父页面对应的隐藏原生按钮 → 轻量 rerun
        var i = parseInt(nav.slice(6), 10);
        var b = stepButtons()[i];
        if (b) b.click();
        return;
    }
    if (nav.indexOf('#mark=') === 0) {
        // 挖掘页标记（已发邮件/洽谈中）：同样走隐藏按钮 → 轻量 rerun，不整页跳转
        var mi = parseInt(nav.slice(6), 10);
        var cnt = document.querySelectorAll('[data-nav^="#mark="]').length;
        var mb = followingButtons(window.frameElement, cnt);
        if (mb[mi]) mb[mi].click();
        return;
    }
    if (nav.indexOf('#detail=') === 0) {
        // 点进网红履约详情：走隐藏按钮 → 会话内轻量 rerun，不整页刷新
        // （消除白屏 / 回顶 / Streamlit 重连，这是「自动刷新」感的真正来源）
        var di = parseInt(nav.slice(8), 10);
        var dcnt = document.querySelectorAll('[data-nav^="#detail="]').length;
        var db = followingButtons(window.frameElement, dcnt);
        if (db[di]) db[di].click();
        return;
    }
    if (nav.indexOf('#op=') === 0) {
        // 管理看板行内操作（🔍全部月份 / 🗑删除网红）：同样走隐藏按钮
        // → 会话内轻量 rerun 打开弹窗，不整页刷新
        var oi = parseInt(nav.slice(4), 10);
        var ocnt = document.querySelectorAll('[data-nav^="#op="]').length;
        var ob = followingButtons(window.frameElement, ocnt);
        if (ob[oi]) ob[oi].click();
        return;
    }
    if (nav.indexOf('#open=') === 0) {
        // 外链（网红YouTube主页等）：sandbox iframe 自己开不了新标签，
        // 向父页面注入脚本用顶层上下文 window.open
        var ou = decodeURIComponent(nav.slice(6));
        var d0 = window.parent.document;
        var s0 = d0.createElement('script');
        s0.textContent = 'window.open(' + JSON.stringify(ou) + ', "_blank");';
        d0.body.appendChild(s0);
        return;
    }
    // 普通跳转（卡片等）：sandbox iframe 无 allow-top-navigation，
    // 利用 allow-same-origin 向父页面注入脚本，由顶层上下文自己跳转；
    // 合并现有 URL 参数（如 rec），不丢上下文。
    var p = window.parent.location;
    var params = new URLSearchParams(p.search);
    new URLSearchParams(nav.replace(/^\?/, ''))
        .forEach(function (v, k) { params.set(k, v); });
    var url = p.pathname + '?' + params.toString();
    var d = window.parent.document;
    var s = d.createElement('script');
    s.textContent = 'window.location.href = ' + JSON.stringify(url) + ';';
    d.body.appendChild(s);
});
(function () {
    // 隐藏紧跟本 iframe 的点击靶按钮：流程条固定 8 个，
    // 挖掘标记 / 网红详情跳转按钮数量 = 页内 #mark= 与 #detail= 链接数之和
    var fe = window.frameElement;
    if (!fe) return;
    var n = 0;
    if (document.querySelector('.ystep')) { n = 8; }
    else { n = document.querySelectorAll(
              '[data-nav^="#mark="],[data-nav^="#detail="],[data-nav^="#op="]').length; }
    if (!n) return;
    var tries = 0;
    function hide() {
        var bs = followingButtons(fe, n);
        if (bs.length === n) {
            bs.forEach(function (b) {
                var el = b;
                while (el && el !== window.parent.document.body) {
                    el = el.parentElement;
                    if (el && el.getAttribute
                            && el.getAttribute('data-testid') === 'stElementContainer') break;
                }
                var target = (el && el !== window.parent.document.body) ? el : b;
                target.style.setProperty('display', 'none', 'important');
            });
        } else if (tries++ < 50) {
            // 云端流式渲染：按钮可能晚于 iframe 到达父页面，轮询等待
            setTimeout(hide, 200);
        }
    }
    hide();
})();
// ---- 自动撑高：内容加载后量出真实高度撑开 iframe ----
// 修复「表格最后一行显示不全」：此前 iframe 高度是写死估算（行数×行高），
// 一旦某行内容换行（邮箱列/操作按钮列最易超宽），实际高度超过估算，
// 最后一行就被裁掉。components.html 渲染的是同源 iframe，因此直接改
// 父页面里 iframe 元素及其 Streamlit 外层容器的高度，最可靠。
(function () {
    if (!document.getElementById('yts-autogrow')) return;  // 限高滚动区不撑开
    var fe = window.frameElement;
    if (!fe) return;
    // 量「内容元素的真实底边」而非 body.scrollHeight——body 设了
    // height:100%，撑高 iframe 会连带撑高 body，用 scrollHeight 会陷入
    // 「越量越高」死循环；量子元素底边则与 iframe 高度无关。
    // 用 getBoundingClientRect（相对视口）减去 body 顶边，基准最稳。
    function contentH() {
        var bodyTop = document.body.getBoundingClientRect().top;
        var h = 0, kids = document.body.children;
        for (var i = 0; i < kids.length; i++) {
            var el = kids[i];
            var r = el.getBoundingClientRect();
            if (r.height === 0 && r.width === 0) continue;  // style/script/隐藏标记
            var b = r.bottom - bodyTop;
            var cs = window.getComputedStyle(el);
            b += parseFloat(cs.marginBottom || '0') || 0;
            if (b > h) h = b;
        }
        return h;
    }
    var last = 0;
    function fit() {
        var h = contentH();
        if (h <= last || h < 20) return;   // 没变高就不重复改
        last = h;
        var want = h + 4;
        fe.style.height = want + 'px';
        // Streamlit 外层容器也按 iframe 高度裁剪，需同步撑开
        var el = fe.parentElement;
        while (el && el !== window.parent.document.body) {
            if (el.style && el.style.height) {
                var cur = parseInt(el.style.height, 10);
                if (cur && cur < want) el.style.height = want + 'px';
            }
            el = el.parentElement;
        }
    }
    fit();
    setTimeout(fit, 300);    // 字体/图片晚加载，补测
    setTimeout(fit, 1200);
    if (window.ResizeObserver) {
        new ResizeObserver(fit).observe(document.body);
    }
})();
</script>
"""


def component_html(body: str, height: int, grow: bool = True) -> None:
    import streamlit.components.v1 as components
    # 注意：必须用 components.v1.html，不能用 st.iframe——
    # 表格/流程条里的点击靶隐藏、data-nav 跳转依赖 iframe 与父页面的
    # 同源脚本通信；st.iframe 在线上环境该通信不生效（曾导致 mark 按钮裸露）。
    # components.v1.html 的弃用警告在移除前不影响功能，届时再迁移。
    # grow=True（默认）：加载后自动撑高到内容真实高度，表格最后一行不裁剪；
    # grow=False：保持 height 限高、内部滚动（用于卡片墙等故意限高的区域）。
    marker = '<div id="yts-autogrow" style="display:none"></div>' if grow else ''
    components.html(f"<style>{COMP_CSS}</style>{marker}{body}{COMP_JS}",
                    height=height)
