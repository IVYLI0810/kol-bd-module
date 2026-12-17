#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GMC 挂 tag 可行性自动校验（本机运行，借用 Safari 的 GMC 登录态）

用法一（直接给链接或 ID，空格分隔）:
    python3 gmc_verify.py https://www.aliexpress.com/item/1005003233121512.html 84219110095

用法二（从文件读，每行一个链接或 ID）:
    python3 gmc_verify.py 商品清单.txt

用法三（队列模式：配合网站弹窗用，常驻运行）:
    python3 gmc_verify.py --watch
    网站里点「开始校验」后任务进 Supabase 队列，本模式自动接单、
    用 Safari 校验并把结果写回，网站弹窗自动出结果。Ctrl+C 退出。

输出:
    - 终端打印每个商品 通过/不通过
    - 生成 gmc_결과_YYYYMMDD_HHMM.txt：韩语版结果 + 可直接发给网红的话术
"""
import json
import re
import subprocess
import sys
import time
from datetime import datetime
from urllib.parse import urlparse

import requests

SUPABASE_URL = "https://webjrwzorxxlqrcrrnro.supabase.co"
SUPABASE_KEY = "sb_publishable_eUDicGLoUiNhPO04S6iz8g_UX_SkSCH"

REPORT_URL = ("https://merchants.google.com/mc/youtube/affiliate/report"
              "?a=5625230615&reportId=63"
              "&reportState=EiQKIBIeeXRhZmZpbGlhdGUuY29tbW9uLmdyb3NzX3NhbGVz"
              "EAEaHAgcEhgKCjIwMjYtMDctMDESCjIwMjYtMTItMTY%3D")

SEARCH_INPUT = 'input[aria-label="판매자 센터 검색"]'

JS_TYPE = """(function(){
  var i=document.querySelector('%s');
  if(!i)return 'NOINPUT';
  i.focus();i.select();
  %s
  return 'OK';
})()"""


def js_type(text):
    cmd = ("document.execCommand('delete');" if not text
           else "document.execCommand('insertText',false,'%s');" % text)
    return JS_TYPE % (SEARCH_INPUT, cmd)

JS_READ = """(function(){
  var res=[];
  document.querySelectorAll('a[href*="offerId=ko"]').forEach(function(a){
    var m=a.getAttribute('href').match(/offerId=ko(\\d+)/);
    var t=a.querySelector('.place-title');
    if(m)res.push({id:m[1],title:t?t.textContent.trim():''});
  });
  var none=document.body.innerHTML.indexOf('검색결과 없음')>=0;
  return JSON.stringify({hits:res,none:none});
})()"""


def osa(script, timeout=120):
    p = subprocess.run(["osascript", "-"], input=script,
                       capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip())
    return p.stdout.strip()


def osa_str(js):
    """JS 压成单行并转成 AppleScript 字符串字面量。"""
    one_line = " ".join(js.split())
    esc = one_line.replace("\\", "\\\\").replace('"', '\\"')
    return '"' + esc + '"'


def gmc_js(js):
    """在 Safari 的 GMC 标签页里执行 JS；没有该标签页就新开一个。
    执行前把 GMC 标签页切到前台（后台标签页结果标题可能懒渲染不出来）。"""
    script = '''
tell application "Safari"
    set t to missing value
    set gw to missing value
    repeat with w in windows
        repeat with tb in tabs of w
            if URL of tb contains "merchants.google.com" then
                set t to tb
                set gw to w
                exit repeat
            end if
        end repeat
        if t is not missing value then exit repeat
    end repeat
    if t is missing value then
        tell front window
            set t to make new tab with properties {URL:"%s"}
        end tell
        set gw to front window
        delay 10
    end if
    set index of gw to 1
    set current tab of gw to t
    delay 0.5
    set r to do JavaScript %s in t
    return r
end tell''' % (REPORT_URL, osa_str(js))
    return osa(script)


def _read():
    try:
        return json.loads(gmc_js(JS_READ))
    except (json.JSONDecodeError, RuntimeError):
        return None


def _sig(d):
    return (tuple(h["id"] for h in d.get("hits", [])), bool(d.get("none")))


def verify_one(pid):
    """返回 (state, title)。state: PASS / FAIL / UNKNOWN"""
    # 先读一次当前页面状态作签名：插入新搜索后读到相同签名说明还是上一轮
    # 的旧结果（报表重载需要几秒），跳过不判，避免把旧结果当新结果
    pre = _read()
    # select+insertText 一步顶替旧内容：比「先清空再输入」省一次 osascript 和 1 秒等待
    r = gmc_js(js_type(pid))
    if r == "NOINPUT":
        return "NOINPUT", ""
    last = None
    prev = None
    for wait in (1.5, 1.5, 1.5, 1.5, 2, 2, 2, 2):
        time.sleep(wait)
        d = _read()
        if d is None:
            continue
        last = d
        s = _sig(d)
        if pre is not None and s == _sig(pre):
            prev = None
            continue
        hit = next((h for h in d.get("hits", []) if h["id"] == pid), None)
        if hit:
            title = hit["title"]
            if not title:
                # 商品名比结果行晚一点渲染，补一次读取；话术只用链接不受影响
                time.sleep(1.5)
                d2 = _read()
                for h2 in (d2 or {}).get("hits", []):
                    if h2["id"] == pid and h2["title"]:
                        title = h2["title"]
            return "PASS", title
        if d.get("none") and not d.get("hits"):
            return "FAIL", ""
        # 搜索是模糊匹配：查不存在的 ID 也会回一堆别的商品；结果稳定两轮
        # 仍无精确命中 = 该商品不在可挂 tag 池里
        if d.get("hits") and prev == s:
            return "FAIL", ""
        prev = s
    if last is not None:
        hit = next((h for h in last.get("hits", []) if h["id"] == pid), None)
        if hit:
            return "PASS", hit["title"]
        if last.get("hits") or last.get("none"):
            return "FAIL", ""
    return "UNKNOWN", ""


def sb_req(method, path, params=None, body=None):
    r = requests.request(method, SUPABASE_URL + "/rest/v1/" + path,
                         params=params, json=body, timeout=20, headers={
                             "apikey": SUPABASE_KEY,
                             "Authorization": "Bearer " + SUPABASE_KEY,
                             "Content-Type": "application/json"})
    r.raise_for_status()
    return r.json() if r.text else []


def watch():
    print("队列模式：轮询网站 GMC 校验队列（Ctrl+C 退出）\n"
          "请保持 Safari 的 GMC 登录态，校验期间不要切走 GMC 标签页\n")
    while True:
        try:
            rows = sb_req("GET", "gmc_queue", {
                "status": "eq.pending", "select": "id,product_id",
                "order": "id", "limit": "3"})
        except Exception as e:
            print("读队列失败（%s），20 秒后重试" % e)
            time.sleep(20)
            continue
        for r in rows:
            pid = r["product_id"]
            state, title = verify_one(pid)
            if state == "NOINPUT":
                print("!! 找不到 GMC 搜索框：确认 Safari 已登录 GMC；"
                      "30 秒后重试该任务")
                time.sleep(30)
                break
            st_map = {"PASS": "pass", "FAIL": "fail"}.get(state, "unknown")
            sb_req("PATCH", "gmc_queue", {"id": "eq.%s" % r["id"]},
                   {"status": st_map, "title": title,
                    "checked_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
            print("%s  %s  %s" % (pid, st_map, title))
        time.sleep(2 if rows else 3)


def _ids_from_line(ln):
    """结构化提取，避免把最终 URL 查询参数里的长数字（shareId 等）当商品 ID。"""
    m = re.search(r"offerId=[^\d]*(\d{10,})", ln)
    if m:
        return [m.group(1)]
    m = re.search(r"/(?:item|i)/(\d{10,})", ln)
    if m:
        return [m.group(1)]
    if "http" not in ln:
        return re.findall(r"\d{10,}", ln)
    return []


def extract_ids(args):
    ids = []
    for a in args:
        try:
            with open(a, encoding="utf-8") as f:
                text = f.read()
        except OSError:
            text = a
        for ln in text.splitlines() or [text]:
            found = _ids_from_line(ln)
            if not found and "aliexpress.com" in ln:
                found = _ids_from_line(resolve_alias(ln))
            for m in found:
                if m not in ids:
                    ids.append(m)
    return ids


_UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                     "AppleWebKit/537.36 (KHTML, like Gecko) "
                     "Chrome/126.0 Safari/537.36"}


def _ae_host(u):
    h = urlparse(u).hostname or ""
    return h == "aliexpress.com" or h.endswith(".aliexpress.com")


def resolve_alias(url):
    """a.aliexpress.com/_xxx 这类短链里没有商品 ID：跟一次重定向拿最终商品页
    URL；只信任全程 aliexpress.com 域内跳转，失败返回空串。"""
    m = re.search(r"https?://[^\s]+", url)
    if not m or not _ae_host(m.group(0)):
        return ""
    try:
        r = requests.get(m.group(0), timeout=12, headers=_UA, stream=True)
        hops = [h.url for h in r.history] + [r.url]
        final = r.url
        r.close()
    except Exception:
        return ""
    if not all(_ae_host(u) for u in hops):
        return ""
    return final


def korean_report(results):
    """韩语话术：清单给「带 ID 的纯链接」，并告知挂 tag 时也要搜该纯链接。"""
    passed = [i for i, s, t in results if s == "PASS"]
    failed = [i for i, s, t in results if s != "PASS"]
    link = lambda i: "https://www.aliexpress.com/item/%s.html" % i
    lines = []
    lines.append("크리에이터님, 안녕하세요!")
    lines.append("영상에 태그 예정이신 상품들의 GMC 등록 여부를 확인했습니다. "
                 "결과 공유드려요.")
    lines.append("")
    if passed:
        lines.append("✅ 태그 가능한 상품 (%d개):" % len(passed))
        for n, i in enumerate(passed, 1):
            lines.append("%d. %s" % (n, link(i)))
        lines.append("")
    if failed:
        lines.append("❌ 태그 불가 상품 (%d개):" % len(failed))
        for n, i in enumerate(failed, 1):
            lines.append("%d. %s" % (n, link(i)))
        lines.append("")
        lines.append("태그 불가 상품은 GMC에 등록되어 있지 않아 "
                     "제품 태그가 걸리지 않습니다.")
        lines.append("해당 상품은 설명란에 일반 구매 링크로 넣어주시거나, "
                     "태그 가능한 상품으로 교체해서 진행 부탁드립니다!")
        lines.append("")
    if passed:
        lines.append("📌 태그 다는 방법: 제품 태그를 추가하실 때는 "
                     "위에 안내드린 순수 상품 링크(상품 ID가 포함된 링크)를 "
                     "검색창에 그대로 붙여넣어 검색하신 후, "
                     "나오는 상품으로 태그를 걸어주세요.")
        lines.append("공유 단축 링크 등 다른 형태로 검색하시면 "
                     "상품이 찾지 않을 수 있습니다.")
    return "\n".join(lines)


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "--watch":
        watch()
        return
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    ids = extract_ids(sys.argv[1:])
    if not ids:
        print("没有找到商品 ID（需要 10 位以上数字）")
        sys.exit(1)
    print("共 %d 个商品待校验，使用 Safari 的 GMC 登录态，请勿切换 Safari 标签页\n"
          % len(ids))
    results = []
    for pid in ids:
        state, title = verify_one(pid)
        if state == "NOINPUT":
            print("!! 找不到 GMC 搜索框，请确认 Safari 已登录 GMC 后重跑")
            sys.exit(2)
        mark = {"PASS": "✅ 通过（可挂tag）", "FAIL": "❌ 不通过（无法挂tag）",
                "UNKNOWN": "⚠️ 未识别（请手动复核）"}[state]
        print("%s  %s  %s" % (pid, mark, title))
        results.append((pid, state, title))
    report = korean_report(results)
    out = "gmc_결과_%s.txt" % datetime.now().strftime("%Y%m%d_%H%M")
    with open(out, "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print("\n韩语话术已写入 %s：\n" % out)
    print(report)


if __name__ == "__main__":
    main()
