# 오늘의 1인앱

바이브코딩으로 만든 한국어 1인 앱·게임·툴을 모아 보여 주는 링크 기반 큐레이션 보드입니다.

- 라이브: https://hyphersence.github.io/today-solo-app/
- 저장소: https://github.com/hyphersence/today-solo-app (public, GitHub Pages · `main` 브랜치 root)
- 방문자 집계: GoatCounter `https://hyphersence.goatcounter.com/count` (발음 변환기 3종과 같은 계정, 페이지 경로 `/today-solo-app/`)

## 파일 구성

| 파일 | 역할 |
|---|---|
| `index.html` | 사이트 전체 (디자인·필터·검색·제보 모달이 이 파일 하나에 들어 있음) |
| `apps.json` | 앱 목록. **새 앱은 여기에만 추가하면 됩니다.** (`icon` 필드에 카드 아이콘 이미지 주소) |
| `requests.json` | 맨 위 「🙋 이거 만들어줘」 보드의 요청·만든 앱 목록 (아래 참고) |
| `scripts/build_board.py` | `requests.json` → 보드 다시 그리기 (`python3 scripts/build_board.py`) |
| `apps/<slug>/` | 피클 미니앱의 정적 웹 버전 17개 (각 폴더에 `index.html`·`icon.png`·`og-image.png` + 필요한 에셋) |
| `icons/` | 별도 라이브 앱 5개(발음 변환기 3종·makelottery·키워드탑10)의 허브 카드용 아이콘 |
| `scripts/validate_apps.py` | 배포 전 `apps.json` 보안 검수 스크립트 (아래 참고) |
| `README.md` | 이 문서 |
| `robots.txt` · `sitemap.xml` | 검색엔진용 |

## 앱 추가하기 (10초)

1. GitHub에서 `apps.json`을 열고 연필(Edit) 버튼을 누릅니다.
2. 맨 위 `[` 바로 아래에 아래 블록을 붙여넣고, 내용만 바꿉니다. (위에 있을수록 먼저 보입니다.)
3. **Commit changes** → 1분 안에 사이트에 반영됩니다.

```json
  {
    "id": "my-app",
    "name": "앱 이름",
    "tagline": "한 줄 설명 (30자 내외)",
    "url": "https://내-앱-주소/",
    "category": "생활툴",
    "badges": ["무료", "웹 체험"],
    "author": "@스레드닉네임",
    "author_url": "https://www.threads.com/@스레드닉네임",
    "added": "2026-12-27"
  },
```

앞 앱의 `}` 뒤에 `,`를 잊지 마세요. (JSON이라 쉼표 하나가 빠지면 목록 전체가 안 불러와집니다.)

### 필드

| 필드 | 필수 | 값 |
|---|---|---|
| `name` | ✅ | 앱 이름 |
| `tagline` | ✅ | 한 줄 설명 |
| `url` | ✅ | `https://` 외부 링크만 (또는 `apps/...` 내부 상대경로). `http://`·단축 URL은 검수에서 차단 |
| `category` | ✅ | `게임` · `생활툴` · `AI/자동화` · `학습` 중 하나 (정확히 이 글자) |
| `badges` | 선택 | 배열. `무료` · `웹 체험` (배지 필터에 쓰임) |
| `author` | 선택 | 카드에 `만든 사람 @닉네임`으로 표시 |
| `author_url` | 선택 | 제작자 스레드 등 프로필 링크 |
| `id` | 선택 (공유 링크용) | 구분용 영문 소문자·숫자·하이픈. 카드의 **공유 링크**(`?ref=<id>`) 주소에 쓰임. 비어 있으면 주소에서 자동 생성 |
| `added` | 선택 | 추가한 날짜 `YYYY-MM-DD` (7일 이내면 `NEW`, 지나면 `시드` 표시) |
| `score` | 선택 | 응원·유입 랭킹 점수(정수, 기본 `0`). 0이면 순위 없이 `NEW`/`시드` 상태, 1 이상이면 점수 내림차순 자동 정렬 + 상위 3개에 `1위`·`2위`·`3위` 배지 |

## 🙋 이거 만들어줘 — 맨 위 요청 보드 (`requests.json`)

페이지 맨 위(히어로 바로 아래)의 **🙋 이거 만들어줘** 보드는 `requests.json`을 읽어 **인기순**으로 그립니다. 요청은 구글 폼 **「이거 만들어줘 — 1인앱 요청」**으로 받고, 확인한 응답을 `requests.json`에 한 건씩 옮겨 적습니다.

- 요청 올리기 폼(3문항: 어떤 앱이 필요한가요?·자세히 설명해 주세요·닉네임·핸들): https://docs.google.com/forms/d/e/1FAIpQLSc0qbxKqRe8eH5xSEqzJWC9NI0vjPKAhoFxHJjAVP1Hb4HvHA/viewform
- 만든 앱 올리기 버튼은 기존 30초 무료 등록 폼(`FORM_URL`)으로 연결됩니다.

```json
[
  {
    "id": "dongne-parking",
    "title": "우리 동네 주차 단속 시간 알려주는 앱",
    "desc": "동네 이름만 넣으면 오늘 단속하는 시간과 구역을 알려 주면 좋겠어요.",
    "nick": "@heolim4",
    "votes": 12,
    "builds": [
      {"name": "주차 단속 알리미", "url": "https://example.com/parking-a"},
      {"name": "동네 주차 지도", "url": "https://example.com/parking-b"}
    ]
  }
]
```

| 필드 | 값 |
|---|---|
| `title` | 요청 한 줄 제목 (필수 — 비어 있으면 건너뜀) |
| `desc` | 자세한 설명 (선택) |
| `nick` | 요청한 사람 닉네임·핸들 (선택, 카드 아래 `🙋` 표시) |
| `votes` | 반응·득표 수(0 이상 정수, 기본 0). **인기순(득표 내림차순 → 만든 앱 수 내림차순)** 정렬 기준 |
| `builds` | 그 요청으로 만든 앱 목록. `{"name": "앱 이름", "url": "https://…"}`. `https://` 주소만 링크로 붙고 `http://`·`javascript:` 등은 빠집니다(빌드 시 경고). 없으면 “아직 만든 앱이 없어요 — 첫 번째로 만들어 볼까요?” 표시 |
| `id` | 구분용 (선택) |

**운영 방법 (요청 → 보드)**

1. 「요청 올리기」 폼 응답이 오면 구글 폼 응답 목록에서 확인하고, `requests.json`에 `title`·`desc`·`nick`·`votes`(0)·`builds: []`로 한 건 추가합니다. (개인정보가 담기지 않게 닉네임만 씁니다.)
2. 「만든 앱 올리기」 폼에 “○○ 요청을 만들었어요” 제보가 오면 해당 요청의 `builds`에 `{"name", "url"}`을 추가합니다.
3. 반응·득표가 쌓이면 `votes`를 올립니다 — 카드 순서는 자동으로 다시 정렬됩니다.
4. `python3 scripts/build_board.py` 실행(또는 GitHub에서 `requests.json`만 수정 커밋). 이 스크립트가 **세 곳**의 보드 영역을 같은 내용으로 다시 씁니다 — 이 저장소의 `index.html`(라이브), `mini-apps/today-solo-app/index.html`(허림 님 개인 미니앱 원본), `mini-apps/bf-translator/index.html`(스토어 「오늘의 1인앱」 사본 · 스크립트 없이 정적 HTML). 라이브 페이지는 열 때 `requests.json`을 한 번 더 읽으므로 JSON 수정만으로도 반영됩니다. `--check`는 파일을 쓰지 않고 검사만 합니다.
5. 보드 데이터는 전부 HTML 이스케이프되며, `builds[].url`은 `https://`만 링크가 됩니다.

## 내 앱 웹 버전 (`apps/<slug>/`)

- 주소 형식: `https://hyphersence.github.io/today-solo-app/apps/<slug>/`
- 2026-12-26 1차 공개(17개): `word-write-note`, `speaking-practice`, `mycar-allinone`, `home-calc-note`, `hospital-allinone`, `today-menu`, `today-wear`, `weekend-plan`, `gf-translator`, `bf-translator`, `ideal-type`, `lotto-picker`, `lotto-hotspots`, `vanishing-point-cam`, `retro-tank`, `pickle-up`, `pickle-run`
- 원본은 `mini-apps/<slug>/` 이고, 웹 복사본만 손봅니다(상단 복귀 바·OG 메타·`prompt:` 링크 대체·지도 API가 필요한 탭 정리 등).
- 앱별 `icon.png`(192×192)와 `og-image.png`(1200×630)가 각 폴더에 함께 있습니다.

### 앱 내리기
제작자가 "내려 주세요"라고 하면 해당 블록을 지우고 커밋합니다. (또는 Pickle에게 말하면 됩니다.)

## 제보 버튼 · 구글 폼 연결

- 헤더의 **'내 앱 무료로 올리기'** 버튼을 누르면 **'30초 등록 · 구글 폼 열기'** 버튼과 4줄 빠른 양식(복사 버튼)이 뜹니다.
- 구글 폼 주소는 `index.html` 안의 아래 한 줄에 들어 있어요. 폼을 바꾸면 이 값만 바꾸면 됩니다.

```js
var FORM_URL = 'https://docs.google.com/forms/d/e/.../viewform';
```

- 공식 스레드 채널: @todays1app (https://www.threads.com/@todays1app)

## 보안 점검 (배포 전 필수)

새 앱을 올리거나 `apps.json`을 고친 뒤에는 아래 명령으로 보안 검수를 통과시킵니다.

```bash
python3 scripts/validate_apps.py
```

검사 항목: 필수 필드·ID 형식·중복 ID · URL 스킴(`https:`·내부 상대경로만, `http:`·`javascript:`·`data:`·단축 URL 차단) · XSS/스크립트 삽입 패턴(`<script`, `on*=` 등) · 금지어(`광고 없음`·`fromkei8282`·`다단계`) · 아이콘 경로·파일 존재. 통과하면 `PASS`가 출력됩니다.

허브(`index.html`)에 적용된 보호:

- `Content-Security-Policy` 메타: 스크립트·스타일·이미지·연결 대상을 제한(`object-src 'none'`, `base-uri 'self'`, `form-action https://docs.google.com`).
- `referrer` 메타(`strict-origin-when-cross-origin`)와 하위 앱 17개 전체의 동일 referrer 메타.
- `innerHTML`에 들어가는 `apps.json` 값은 전부 `esc()`로 이스케이프하고, 링크는 `safeUrl()`로 `https:`/내부 경로만 허용합니다. `target="_blank"`에는 모두 `rel="noopener noreferrer"`.
- `?ref=<id>`는 영문 소문자·숫자·하이픈 1~48자 + `apps.json`에 실제 있는 `id`만 허용(화이트리스트), 집계는 세션당 1회, `sessionStorage` 저장값은 100자 이하.
- 푸터·등록 모달에 “외부 링크 앱은 각 제작자가 운영해요. 이상한 앱·위험한 링크 신고 → @todays1app” 안내 1줄.

## 응원·유입 랭킹 (공유 링크 `?ref=<id>`)

- 각 앱 카드의 **공유 링크 복사** 버튼은 `https://hyphersence.github.io/today-solo-app/?ref=<id>`를 클립보드에 복사합니다.
- 그 링크로 들어오면 페이지가 GoatCounter 이벤트 `ref/<id>`를 세션당 1회 전송합니다. `?me=1`·`navigator.webdriver`·로컬 주소 같은 제외 대상은 `?me=` 본인 제외 규칙과 똑같이 전송하지 않습니다.
- 유효한 `?ref=<id>`(apps.json에 있는 `id`만 허용)이면 상단에 한 줄 응원 배너가 뜨고 그 앱 카드가 맨 앞에 강조 표시됩니다. 배너의 ✕를 누르면 강조도 함께 사라집니다.
- **가짜 숫자 금지**: 실제 방문이 쌓이기 전에는 `score`가 0이라 순위를 만들지 않고 `NEW`(added 7일 이내) / `시드` 상태로 둡니다.
- **하루 1회 집계 반영**: GoatCounter 대시보드(https://hyphersence.goatcounter.com/) → Paths/Events에서 `ref/<id>` 수를 확인해 `apps.json`의 해당 앱 `score`에 적습니다. `score > 0`인 앱이 생기면 점수 내림차순 자동 정렬 + 상위 3개에 `1위`·`2위`·`3위` 배지가 자동으로 붙습니다.
- 사이트 문구는 항상 **‘응원·유입 랭킹’**으로 씁니다.

## 2주 검증 기준 (2026-12-26 ~ 2027-01-09)

| 기준 | 목표 | 확인 방법 |
|---|---|---|
| 제작자 제보 | **10건 이상** | 구글 폼 응답 수 (폼 만든 뒤) / 스레드로 받은 제보 · 이상한 앱 신고(@todays1app) |
| 일 방문자 | **100명 이상** (하루라도) | GoatCounter → Pages → `/today-solo-app/` |

- GoatCounter: https://hyphersence.goatcounter.com/ (로그인 `nos2317@gmail.com`)
- 본인 방문 제외: 폰에서 https://hyphersence.github.io/today-solo-app/?me=1 을 한 번 열면 그 브라우저는 집계에서 빠집니다(발음 변환기 3종과 같은 `pk_ignore_visit` 설정). 해제는 `?me=0`.
- 두 기준을 넘으면 상단 추천(스폰서)·배너 광고를 검토하고, 못 넘으면 가볍게 접습니다.

## 운영 원칙

- 실제로 열리는 앱만 올립니다. 가짜·더미 앱 금지.
- 앱 소개는 외부 링크로만 연결합니다. 앱 내 결제·데이터·문제는 각 제작자 서비스 기준을 따릅니다.
- 등록은 무료. 올린 뒤에도 제작자가 원하면 언제든 내립니다.
