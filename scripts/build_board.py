#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""🙋 이거 만들어줘 — 요청 보드 빌드 스크립트

`requests.json`을 읽어 세 페이지의 보드 영역을 인기순으로 다시 그립니다.

  · work/today-solo-app/index.html            (GitHub Pages 라이브 원본)
  · mini-apps/today-solo-app/index.html       (허림 님 개인 미니앱 소스)
  · mini-apps/bf-translator/index.html        (스토어 「오늘의 1인앱」 사본 — 정적 HTML만)

사용법:
    python3 scripts/build_board.py            # requests.json → 세 파일에 반영
    python3 scripts/build_board.py --check    # 파일은 그대로 두고 데이터 검사만

보드 안의 `<!-- BOARD:CSS:START -->`, `<!-- BOARD:START -->`, `<!-- BOARD:JS:START -->` 영역이
통째로 다시 써집니다. 페이지 골격(히어로 등)은 건드리지 않습니다.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent          # work/today-solo-app
WS = ROOT.parent.parent                               # /workspace
REQUESTS_JSON = ROOT / "requests.json"

# 요청 올리기 — 구글 폼 「이거 만들어줘 — 1인앱 요청」(2026-12-29 생성)
REQUEST_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSc0qbxKqRe8eH5xSEqzJWC9NI0vjPKAhoFxHJjAVP1Hb4HvHA/viewform"
# 만든 앱 올리기 — 기존 「오늘의 1인앱 · 30초 무료 등록」 폼
SUBMIT_FORM_URL = "https://docs.google.com/forms/d/e/1FAIpQLSdZ2XWgbfcXgjdzYsPCDj9dMA-IpyHivCmHbJGrodynPEyFbg/viewform"

EMPTY_TEXT = "아직 올라온 요청이 없어요. 첫 요청을 남겨 보세요!"

BANNED = ("누끼", "도감", "등급", "커뮤니티", "♻")

# (파일, BOARD:JS 영역도 채울지)
TARGETS = [
    (ROOT / "index.html", True),
    (WS / "mini-apps/today-solo-app/index.html", False),
    (WS / "mini-apps/bf-translator/index.html", False),
]

HTTPS_RE = re.compile(r"^https://[^\s\"'<>`\\]+$", re.I)
BAD_CHARS_RE = re.compile(r"[\s\"'<>`\\\x00-\x1f\x7f]")

BOARD_CSS = """<style>
/* ===== 🙋 이거 만들어줘 — 요청 보드 ===== */
.board{
  margin:18px 0 16px;padding:18px 16px 16px;border:1px solid var(--line);border-radius:18px;
  background:var(--surface,var(--card));color:var(--text,var(--ink));
  box-shadow:0 1px 2px rgba(16,24,40,.04),0 8px 24px rgba(16,24,40,.06);
}
@media (prefers-color-scheme: dark){.board{box-shadow:none}}
.board-h{margin:0 0 4px;font-size:20px;line-height:1.3;letter-spacing:-.03em;font-weight:800}
.board-lead{margin:0;font-size:13.5px;line-height:1.55;color:var(--muted);word-break:keep-all}
.board-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.board-btn{
  display:inline-flex;align-items:center;justify-content:center;gap:6px;flex:1 1 130px;min-height:44px;padding:0 16px;
  border-radius:999px;border:1px solid transparent;font-size:14px;font-weight:700;line-height:1.2;text-decoration:none;
  cursor:pointer;-webkit-tap-highlight-color:transparent;transition:transform .12s ease,opacity .12s ease;
}
.board-btn:active{transform:scale(.97)}
.board-btn.primary{background:var(--accent);color:#fff;box-shadow:0 6px 16px rgba(59,91,253,.25)}
.board-btn.outline{background:transparent;color:var(--text,var(--ink));border-color:var(--line)}
.board-btn:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media (prefers-color-scheme: dark){.board-btn.primary{color:#0b1224;box-shadow:none}}
.req-list{display:grid;gap:10px;margin-top:14px}
.req-empty{
  margin:0;padding:18px 14px;border:1.5px dashed var(--line);border-radius:14px;text-align:center;
  font-size:13.5px;font-weight:600;color:var(--muted);word-break:keep-all;
}
.req-card{
  display:flex;flex-direction:column;gap:8px;min-width:0;padding:14px;border:1px solid var(--line);border-radius:14px;
  background:var(--surface-2,var(--bg));
}
.req-head{display:flex;align-items:flex-start;gap:8px;min-width:0}
.req-rank{
  flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;min-width:28px;height:26px;padding:0 7px;
  border-radius:8px;background:var(--accent-soft);color:var(--accent);font-size:12.5px;font-weight:800;
}
.req-rank.r1{background:var(--accent);color:#fff}
@media (prefers-color-scheme: dark){.req-rank.r1{color:#0b1224}}
.req-title{flex:1 1 auto;min-width:0;margin:1px 0 0;font-size:15.5px;font-weight:800;line-height:1.35;letter-spacing:-.02em;word-break:keep-all;overflow-wrap:anywhere}
.req-votes{
  flex:0 0 auto;display:inline-flex;align-items:center;gap:3px;padding:4px 9px;border-radius:999px;
  background:var(--surface,var(--card));border:1px solid var(--line);font-size:12.5px;font-weight:800;
  color:var(--text,var(--ink));white-space:nowrap;
}
.req-desc{margin:0;font-size:13.5px;line-height:1.55;color:var(--muted);word-break:keep-all;overflow-wrap:anywhere}
.req-builds{display:flex;flex-wrap:wrap;align-items:center;gap:6px;min-width:0}
.req-builds-label{width:100%;font-size:12px;font-weight:700;color:var(--muted)}
.req-build{
  display:inline-flex;align-items:center;gap:4px;min-height:44px;padding:8px 12px;border-radius:10px;max-width:100%;
  background:var(--surface,var(--card));border:1px solid var(--line);color:var(--accent-text,var(--accent));
  font-size:13px;font-weight:700;line-height:1.3;text-decoration:none;overflow-wrap:anywhere;
}
.req-build:active{transform:scale(.97)}
.req-build:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.req-nobuild{font-size:12.5px;color:var(--muted);word-break:keep-all}
.req-foot{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12px;color:var(--muted)}
.req-foot span{min-width:0;overflow-wrap:anywhere}
</style>"""

BOARD_JS = """<script>
/* 🙋 이거 만들어줘 — 요청 보드: requests.json을 읽어 인기순으로 다시 그립니다 */
(function () {
  'use strict';
  var box = document.getElementById('reqList');
  if (!box || typeof window.fetch !== 'function') return;
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function safeHttps(u) {
    if (typeof u !== 'string') return '';
    var t = u.trim();
    if (!t || t.length > 500 || /[<>"'`\\s\\\\]/.test(t)) return '';
    return /^https:\\/\\/[^\\s"'<>]+$/i.test(t) ? t : '';
  }
  function norm(r, i) {
    if (!r || typeof r !== 'object') return null;
    var title = String(r.title || '').trim();
    if (!title) return null;
    var votes = Math.floor(Number(r.votes));
    if (!isFinite(votes) || votes < 0) votes = 0;
    var builds = (Array.isArray(r.builds) ? r.builds : []).map(function (b) {
      if (!b || typeof b !== 'object') return null;
      var url = safeHttps(b.url);
      var name = String(b.name || '').trim();
      if (!url || !name) return null;
      return { name: name, url: url };
    }).filter(Boolean);
    return {
      title: title, desc: String(r.desc || '').trim(), nick: String(r.nick || '').trim(),
      votes: votes, builds: builds, _i: i
    };
  }
  function cardHtml(r, rank) {
    var rc = rank <= 3 ? ' r' + rank : '';
    var h = '<article class="req-card">' +
      '<div class="req-head">' +
        '<span class="req-rank' + rc + '" aria-label="인기 ' + rank + '위">#' + rank + '</span>' +
        '<h3 class="req-title">' + esc(r.title) + '</h3>' +
        '<span class="req-votes" aria-label="득표 ' + r.votes + '">👍 ' + r.votes + '</span>' +
      '</div>' +
      (r.desc ? '<p class="req-desc">' + esc(r.desc) + '</p>' : '');
    if (r.builds.length) {
      h += '<div class="req-builds"><span class="req-builds-label">만든 앱</span>' + r.builds.map(function (b) {
        return '<a class="req-build" href="' + esc(b.url) + '" target="_blank" rel="noopener noreferrer">' + esc(b.name) + ' <span aria-hidden="true">↗</span></a>';
      }).join('') + '</div>';
    } else {
      h += '<div class="req-builds"><span class="req-nobuild">아직 만든 앱이 없어요 — 첫 번째로 만들어 볼까요?</span></div>';
    }
    h += '<div class="req-foot">' + (r.nick ? '<span>🙋 ' + esc(r.nick) + '</span>' : '<span></span>') + '</div></article>';
    return h;
  }
  function render(raw) {
    var arr = (Array.isArray(raw) ? raw : []).map(norm).filter(Boolean);
    arr.sort(function (a, b) { return b.votes - a.votes || b.builds.length - a.builds.length || a._i - b._i; });
    if (!arr.length) { box.innerHTML = '<p class="req-empty">""" + EMPTY_TEXT + """</p>'; return; }
    box.innerHTML = arr.map(function (r, i) { return cardHtml(r, i + 1); }).join('');
  }
  fetch('requests.json', { cache: 'no-store' })
    .then(function (res) { if (!res.ok) throw new Error('HTTP ' + res.status); return res.json(); })
    .then(render)
    .catch(function () {});
})();
</script>"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def safe_https(url) -> str:
    if not isinstance(url, str):
        return ""
    t = url.strip()
    if not t or len(t) > 500 or BAD_CHARS_RE.search(t):
        return ""
    if not HTTPS_RE.match(t):
        return ""
    parts = urlsplit(t)
    if parts.scheme.lower() != "https" or not parts.hostname or "." not in parts.hostname:
        return ""
    return t


def normalize(raw, idx: int):
    if not isinstance(raw, dict):
        return None
    title = str(raw.get("title") or "").strip()
    if not title:
        return None
    try:
        votes = int(raw.get("votes") or 0)
    except (TypeError, ValueError):
        votes = 0
    votes = max(votes, 0)
    builds = []
    for b in raw.get("builds") or []:
        if not isinstance(b, dict):
            continue
        url = safe_https(b.get("url"))
        name = str(b.get("name") or "").strip()
        if url and name:
            builds.append({"name": name, "url": url})
    return {
        "id": str(raw.get("id") or "").strip(),
        "title": title,
        "desc": str(raw.get("desc") or "").strip(),
        "nick": str(raw.get("nick") or "").strip(),
        "votes": votes,
        "builds": builds,
        "_i": idx,
    }


def load_requests() -> tuple[list[dict], list[str]]:
    warnings: list[str] = []
    if not REQUESTS_JSON.is_file():
        warnings.append(f"requests.json 없음 → 빈 목록으로 처리: {REQUESTS_JSON}")
        return [], warnings
    data = json.loads(REQUESTS_JSON.read_text(encoding="utf-8"))
    if isinstance(data, dict) and isinstance(data.get("requests"), list):
        data = data["requests"]
    if not isinstance(data, list):
        raise SystemExit("FAIL — requests.json 최상위는 배열이어야 합니다 ([{...}, ...]).")
    items, seen = [], set()
    for i, raw in enumerate(data):
        if isinstance(raw, dict):
            rid = str(raw.get("id") or "").strip()
            if rid and rid in seen:
                warnings.append(f"requests[{i}] 중복 id '{rid}' — 그래도 표시합니다")
            if rid:
                seen.add(rid)
        r = normalize(raw, i)
        if r is None:
            warnings.append(f"requests[{i}] title 없음/형식 오류 → 건너뜀")
            continue
        # 만든 앱 URL이 https가 아니면 조용히 빼지 않고 경고
        for b in raw.get("builds") or []:
            if isinstance(b, dict) and not safe_https(b.get("url")):
                warnings.append(f"requests[{i}] '{r['title']}' 의 만든 앱 링크가 https가 아니어서 빠짐: {b.get('url')!r}")
        items.append(r)
    items.sort(key=lambda r: (-r["votes"], -len(r["builds"]), r["_i"]))
    return items, warnings


def render_card(r: dict, rank: int) -> str:
    rc = f" r{rank}" if rank <= 3 else ""
    out = []
    out.append('      <article class="req-card">')
    out.append('        <div class="req-head">')
    out.append(f'          <span class="req-rank{rc}" aria-label="인기 {rank}위">#{rank}</span>')
    out.append(f'          <h3 class="req-title">{esc(r["title"])}</h3>')
    out.append(f'          <span class="req-votes" aria-label="득표 {r["votes"]}">👍 {r["votes"]}</span>')
    out.append('        </div>')
    if r["desc"]:
        out.append(f'        <p class="req-desc">{esc(r["desc"])}</p>')
    if r["builds"]:
        out.append('        <div class="req-builds">')
        out.append('          <span class="req-builds-label">만든 앱</span>')
        for b in r["builds"]:
            out.append(f'          <a class="req-build" href="{esc(b["url"])}" target="_blank" rel="noopener noreferrer">{esc(b["name"])} <span aria-hidden="true">↗</span></a>')
        out.append('        </div>')
    else:
        out.append('        <div class="req-builds"><span class="req-nobuild">아직 만든 앱이 없어요 — 첫 번째로 만들어 볼까요?</span></div>')
    nick = f'<span>🙋 {esc(r["nick"])}</span>' if r["nick"] else '<span></span>'
    out.append(f'        <div class="req-foot">{nick}</div>')
    out.append('      </article>')
    return "\n".join(out)


def render_list(items: list[dict]) -> str:
    if not items:
        return f'      <p class="req-empty">{EMPTY_TEXT}</p>'
    return "\n".join(render_card(r, i + 1) for i, r in enumerate(items))


BOARD_SECTION = """<section class="board" id="requestBoard" aria-labelledby="boardTitle">
  <h2 class="board-h" id="boardTitle">🙋 이거 만들어줘</h2>
  <p class="board-lead">갖고 싶은 앱을 요청하면 누군가 만들어서 올려요. 비슷한 앱은 서로 경쟁하고, 반응 좋은 앱이 위로!</p>
  <div class="board-actions">
    <a class="board-btn primary" href="{req_form}" target="_blank" rel="noopener noreferrer">요청 올리기 <span aria-hidden="true">↗</span></a>
    <a class="board-btn outline" href="{submit_form}" target="_blank" rel="noopener noreferrer">만든 앱 올리기 <span aria-hidden="true">↗</span></a>
  </div>
  <div class="req-list" id="reqList" aria-live="polite">
{list_html}
  </div>
</section>"""


def replace_region(text: str, start: str, end: str, inner: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if not pattern.search(text):
        raise SystemExit(f"FAIL — 마커 {start} … {end} 가 없습니다")
    return pattern.sub(lambda _m: f"{start}\n{inner}\n{end}", text, count=1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="🙋 이거 만들어줘 요청 보드 빌드")
    ap.add_argument("--check", action="store_true", help="파일은 쓰지 않고 requests.json 검사만")
    args = ap.parse_args(argv)

    items, warnings = load_requests()
    print(f"requests.json: 요청 {len(items)}건")
    for w in warnings:
        print(f"  ! 경고: {w}")

    list_html = render_list(items)
    section = BOARD_SECTION.format(req_form=REQUEST_FORM_URL, submit_form=SUBMIT_FORM_URL, list_html=list_html)

    # 금지어 검사
    for blob in (list_html, section):
        for word in BANNED:
            if word in blob:
                raise SystemExit(f"FAIL — 금지어 '{word}' 가 보드 내용에 있습니다")

    if args.check:
        print("check OK — 파일은 쓰지 않았습니다")
        return 0

    for path, with_js in TARGETS:
        if not path.is_file():
            print(f"  ! 없음: {path}")
            continue
        text = path.read_text(encoding="utf-8")
        new = replace_region(text, "<!-- BOARD:CSS:START -->", "<!-- BOARD:CSS:END -->", BOARD_CSS)
        new = replace_region(new, "<!-- BOARD:START -->", "<!-- BOARD:END -->", section)
        if with_js:
            new = replace_region(new, "<!-- BOARD:JS:START -->", "<!-- BOARD:JS:END -->", BOARD_JS)
        if new != text:
            path.write_text(new, encoding="utf-8")
            print(f"  ✓ {path.relative_to(WS)} ({len(new.encode('utf-8')):,} bytes)")
        else:
            print(f"  = {path.relative_to(WS)} (변경 없음)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
