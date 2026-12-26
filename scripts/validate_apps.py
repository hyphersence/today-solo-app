#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""오늘의 1인앱 — 배포 전 apps.json 보안 검수 스크립트.

허브(index.html)에 새 앱을 올리기 전에 이 스크립트를 실행해
악성·피싱 링크, XSS/스크립트 삽입, 금지 문구, 깨진 아이콘을 미리 막는다.

사용법:
    python3 scripts/validate_apps.py [apps.json 경로]

검사 항목:
  1. 필수 필드 · ID 형식 · 중복 ID · 카테고리/배지/점수/날짜 형식
  2. URL 스킴 — https: 또는 안전한 내부 상대경로(apps/..., ./...)만 허용
     (http:, javascript:, data:, vbscript:, //호스트, 자격증명 포함 URL 차단,
      bit.ly·tinyurl·t.co 등 단축 URL 차단)
  3. XSS/스크립트 삽입 패턴 — <script, on* 이벤트 핸들러, HTML 태그, 꺾쇠괄호 등
  4. 금지어 — '광고 없음', 'fromkei8282', '다단계'
  5. 아이콘 경로 — https: 또는 icons/·apps/ 내부 경로 + 실제 파일 존재·형식 확인
"""
from __future__ import annotations

import datetime
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_APPS_JSON = ROOT / "apps.json"

REQUIRED_FIELDS = ("id", "name", "tagline", "url", "category")
ALLOWED_CATEGORIES = {"게임", "생활툴", "AI/자동화", "학습"}
ALLOWED_BADGES = {"무료", "웹 체험"}
BANNED_PHRASES = ("광고 없음", "fromkei8282", "다단계")

ID_RE = re.compile(r"^[a-z0-9-]{1,48}$")
RELATIVE_URL_RE = re.compile(r"^(?:\./|apps/)[A-Za-z0-9._\-/]+$")
RELATIVE_ICON_RE = re.compile(r"^(?:apps|icons)/[A-Za-z0-9._\-/]+$")
HTTPS_URL_RE = re.compile(r"^https://[^\s\"'<>`\\]+$", re.I)
BAD_CHARS_RE = re.compile(r"[\s\"'<>`\\\x00-\x1f\x7f]")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ICON_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico"}

# 단축 URL 호스트 — 피싱·우회 유입에 악용되기 쉬워 차단
SHORTENER_HOSTS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "cutt.ly",
    "rebrand.ly", "shorturl.at", "han.gl", "buly.kr", "me2.do", "url.kr",
    "vo.la", "naver.me", "kko.to", "tiny.cc", "rb.gy", "s.id", "shrtco.de",
    "bl.ink", "x.gd", "urlme.kr", "link.kr",
}

XSS_PATTERNS = (
    (re.compile(r"<\s*/?\s*script\b", re.I), "<script> 태그"),
    (re.compile(r"<\s*/?\s*(iframe|object|embed|svg|img|style|link|meta|form|"
                r"input|video|audio|body|html|a|div|span)\b", re.I), "HTML 태그"),
    (re.compile(r"\bon[a-z]{2,}\s*=", re.I), "on* 이벤트 핸들러"),
    (re.compile(r"javascript\s*:", re.I), "javascript: 스킴"),
    (re.compile(r"vbscript\s*:", re.I), "vbscript: 스킴"),
    (re.compile(r"data\s*:\s*text/html", re.I), "data:text/html"),
    (re.compile(r"expression\s*\(", re.I), "CSS expression()"),
    (re.compile(r"<|>"), "꺾쇠괄호(< >)"),
)


def _short(word: str) -> str:
    return word if len(word) <= 28 else word[:25] + "…"


def iter_strings(value, path=""):
    """모든 문자열 값을 (경로, 값)으로 펼친다."""
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from iter_strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from iter_strings(v, f"{path}[{i}]")


def check_https_url(url: str) -> str | None:
    """https URL이면 문제 설명을, 안전하면 None을 반환."""
    if not HTTPS_URL_RE.match(url):
        return "https:// URL 형식이 아님"
    parts = urlsplit(url)
    if parts.scheme.lower() != "https":
        return f"https가 아닌 스킴({parts.scheme})"
    if parts.username or parts.password:
        return "URL에 계정 정보(user:pass@)가 포함됨"
    host = (parts.hostname or "").lower().rstrip(".")
    if not host or "." not in host:
        return "호스트 이름이 없거나 올바르지 않음"
    if host in SHORTENER_HOSTS or any(host.endswith("." + h) for h in SHORTENER_HOSTS):
        return f"단축 URL 차단({host}) — 최종 목적지 주소를 직접 적어 주세요"
    if parts.port not in (None, 443):
        return f"표준이 아닌 포트({parts.port})"
    return None


def check_url_field(url) -> str | None:
    if not isinstance(url, str) or not url.strip():
        return "URL이 비어 있음"
    t = url.strip()
    if t != url:
        return "URL 앞뒤에 공백이 있음"
    if len(t) > 500:
        return "URL이 500자를 넘음"
    if BAD_CHARS_RE.search(t):
        return "URL에 허용되지 않는 문자(공백·따옴표·꺾쇠괄호 등)가 있음"
    lower = t.lower()
    if lower.startswith("https://"):
        return check_https_url(t)
    if lower.startswith("http://"):
        return "http:// 링크는 차단 — https:// 주소를 사용해 주세요"
    if lower.startswith("//"):
        return "프로토콜 상대 URL(//...)은 차단"
    if re.match(r"^[a-z][a-z0-9+.\-]*:", t, re.I):
        scheme = t.split(":", 1)[0].lower()
        return f"허용되지 않는 스킴({scheme}:)"
    # 내부 상대경로만 허용
    if RELATIVE_URL_RE.match(t) and ".." not in t and "//" not in t:
        return None
    return "https:// 또는 안전한 내부 상대경로(apps/..., ./...)만 허용"


def check_xss(text: str) -> list[str]:
    problems = []
    for rx, label in XSS_PATTERNS:
        if rx.search(text):
            problems.append(label)
    return problems


def check_icon(icon, app_id: str, root: Path) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    if icon is None or (isinstance(icon, str) and not icon.strip()):
        warnings.append("icon 없음 (카드에 첫 글자만 표시됨)")
        return errors, warnings
    if not isinstance(icon, str):
        errors.append("icon이 문자열이 아님")
        return errors, warnings
    t = icon.strip()
    if BAD_CHARS_RE.search(t) or len(t) > 500:
        errors.append(f"icon 경로에 허용되지 않는 문자: {_short(t)}")
        return errors, warnings
    lower = t.lower()
    if lower.startswith("https://"):
        msg = check_https_url(t)
        if msg:
            errors.append(f"icon URL 문제: {msg}")
        return errors, warnings
    if re.match(r"^[a-z][a-z0-9+.\-]*:", t, re.I) or lower.startswith("//"):
        errors.append(f"icon은 https: 또는 내부 경로만 허용: {_short(t)}")
        return errors, warnings
    if not RELATIVE_ICON_RE.match(t) or ".." in t or "//" in t:
        errors.append(f"icon 경로는 icons/ 또는 apps/ 아래만 허용: {_short(t)}")
        return errors, warnings
    if not t.startswith(f"apps/{app_id}/") and not t.startswith("icons/"):
        warnings.append(f"icon 경로가 앱 폴더(apps/{app_id}/) 밖에 있음: {t}")
    if Path(t).suffix.lower() not in ICON_EXT:
        errors.append(f"icon 확장자가 이미지가 아님({Path(t).suffix or '없음'}) — SVG는 허용하지 않음")
        return errors, warnings
    target = (root / t).resolve()
    try:
        target.relative_to(root.resolve())
    except ValueError:
        errors.append(f"icon 경로가 저장소 밖을 가리킴: {t}")
        return errors, warnings
    if not target.is_file():
        errors.append(f"icon 파일이 없음: {t}")
    elif target.stat().st_size == 0:
        errors.append(f"icon 파일이 비어 있음: {t}")
    return errors, warnings


def validate_app(raw, root: Path, seen_ids: dict, idx: int) -> tuple[list[str], list[str], str]:
    errors: list[str] = []
    warnings: list[str] = []
    label = "?"

    if not isinstance(raw, dict):
        return ["항목이 객체가 아님"], warnings, label

    for field in REQUIRED_FIELDS:
        val = raw.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            errors.append(f"필수 필드 누락: {field}")

    raw_id = raw.get("id")
    if isinstance(raw_id, str) and raw_id.strip():
        label = raw_id
        app_id = raw_id
        if not ID_RE.match(app_id):
            errors.append(f"id 형식 오류('{_short(app_id)}') — 영문 소문자·숫자·하이픈 1~48자만 허용")
        if app_id in seen_ids:
            errors.append(f"중복 id: '{app_id}' (이미 {seen_ids[app_id]}번째 항목에서 사용)")
        else:
            seen_ids[app_id] = idx
    else:
        app_id = ""
        errors.append("id 없음 — ?ref= 공유 링크에 쓰이므로 영문 소문자·숫자·하이픈으로 꼭 적어 주세요")

    name = raw.get("name")
    if isinstance(name, str):
        if len(name.strip()) > 80:
            warnings.append(f"name이 김({len(name.strip())}자)")
    elif name is not None:
        errors.append("name이 문자열이 아님")

    tagline = raw.get("tagline")
    if isinstance(tagline, str):
        if len(tagline.strip()) > 200:
            warnings.append(f"tagline이 김({len(tagline.strip())}자)")
    elif tagline is not None:
        errors.append("tagline이 문자열이 아님")

    if isinstance(raw.get("url"), str) and raw.get("url").strip():
        msg = check_url_field(raw.get("url"))
        if msg:
            errors.append(f"url: {msg}")

    author_url = raw.get("author_url")
    if author_url not in (None, ""):
        if not isinstance(author_url, str):
            errors.append("author_url이 문자열이 아님")
        else:
            msg = check_url_field(author_url)
            if msg:
                errors.append(f"author_url: {msg}")

    cat = raw.get("category")
    if isinstance(cat, str) and cat.strip():
        if cat not in ALLOWED_CATEGORIES:
            errors.append(
                f"category '{_short(cat)}' 는 허용 목록(게임·생활툴·AI/자동화·학습) 밖"
            )
    elif cat is not None:
        errors.append("category가 문자열이 아님")

    badges = raw.get("badges")
    if badges is not None:
        if not isinstance(badges, list):
            errors.append("badges가 배열이 아님")
        else:
            for b in badges:
                if not isinstance(b, str) or b not in ALLOWED_BADGES:
                    errors.append(f"허용되지 않은 badge: {_short(str(b))} (무료·웹 체험만)")

    score = raw.get("score")
    if score is not None:
        if isinstance(score, bool) or not isinstance(score, (int, float)) or score < 0 or int(score) != score:
            errors.append("score는 0 이상의 정수여야 함")

    added = raw.get("added")
    if added not in (None, ""):
        if not isinstance(added, str) or not DATE_RE.match(added):
            errors.append(f"added 날짜 형식 오류('{_short(str(added))}') — YYYY-MM-DD")
        else:
            try:
                datetime.date.fromisoformat(added)
            except ValueError:
                errors.append(f"added 날짜가 존재하지 않음: {added}")
    else:
        warnings.append("added 없음 (NEW 배지 표시에 쓰임)")

    icon_errors, icon_warnings = check_icon(raw.get("icon"), app_id or "_missing_", root)
    errors.extend(icon_errors)
    warnings.extend(icon_warnings)

    # XSS/스크립트 삽입 패턴 — 모든 문자열 필드 대상
    for path, text in iter_strings(raw):
        if path in ("url", "author_url", "icon"):
            continue  # 스킴·문자 검사에서 이미 걸러짐
        hits = check_xss(text)
        if hits:
            errors.append(f"XSS 패턴[{path}]: {', '.join(hits)}")

    # 금지어 — 띄어쓰기 변형까지 확인
    for path, text in iter_strings(raw):
        flat = re.sub(r"\s+", "", text).lower()
        hits = [p for p in BANNED_PHRASES if re.sub(r"\s+", "", p).lower() in flat]
        if hits:
            errors.append(f"금지어 사용[{path}]: {', '.join(hits)}")

    return errors, warnings, label


def main(argv: list[str]) -> int:
    apps_json = Path(argv[1]).resolve() if len(argv) > 1 else DEFAULT_APPS_JSON
    root = apps_json.parent
    print("=" * 62)
    print("오늘의 1인앱 · apps.json 보안 검수")
    print(f"대상: {apps_json}")
    print("=" * 62)

    if not apps_json.is_file():
        print(f"FAIL — apps.json 파일이 없습니다: {apps_json}")
        return 1
    try:
        data = json.loads(apps_json.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL — apps.json JSON 파싱 오류: {exc}")
        return 1

    if isinstance(data, dict) and isinstance(data.get("apps"), list):
        apps = data["apps"]
    elif isinstance(data, list):
        apps = data
    else:
        print("FAIL — apps.json 최상위는 배열(또는 {apps: [...]})이어야 합니다.")
        return 1

    seen_ids: dict[str, int] = {}
    total_errors = 0
    total_warnings = 0
    failed_items = 0

    for idx, raw in enumerate(apps, 1):
        errors, warnings, label = validate_app(raw, root, seen_ids, idx)
        total_errors += len(errors)
        total_warnings += len(warnings)
        if errors:
            failed_items += 1
            print(f"[{idx:02d}] FAIL  {_short(label)}")
            for e in errors:
                print(f"       ✗ {e}")
        else:
            print(f"[{idx:02d}] PASS  {_short(label)}")
        for w in warnings:
            print(f"       ! 경고: {w}")

    # id가 중복되면 seen_ids가 먼저 선점하므로 위에서 오류로 잡힌다.
    print("-" * 62)
    print(
        f"요약: 앱 {len(apps)}개 · 오류 {total_errors}건 · 경고 {total_warnings}건 · "
        f"실패 항목 {failed_items}개"
    )
    if total_errors:
        print("FAIL — 위 오류를 고친 뒤 다시 실행해 주세요.")
        return 1
    print("PASS — apps.json 보안 검수 통과 ✅")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
