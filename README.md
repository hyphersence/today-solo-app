# 오늘의 1인앱

바이브코딩으로 만든 한국어 1인 앱·게임·툴을 모아 보여 주는 링크 기반 큐레이션 보드입니다.

- 라이브: https://hyphersence.github.io/today-solo-app/
- 저장소: https://github.com/hyphersence/today-solo-app (public, GitHub Pages · `main` 브랜치 root)
- 방문자 집계: GoatCounter `https://hyphersence.goatcounter.com/count` (발음 변환기 3종과 같은 계정, 페이지 경로 `/today-solo-app/`)

## 파일 구성

| 파일 | 역할 |
|---|---|
| `index.html` | 사이트 전체 (디자인·필터·검색·제보 모달이 이 파일 하나에 들어 있음) |
| `apps.json` | 앱 목록. **새 앱은 여기에만 추가하면 됩니다.** |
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
| `url` | ✅ | `https://` 또는 `http://`로 시작하는 외부 링크 |
| `category` | ✅ | `게임` · `생활툴` · `AI/자동화` · `학습` 중 하나 (정확히 이 글자) |
| `badges` | 선택 | 배열. `무료` · `웹 체험` (배지 필터에 쓰임) |
| `author` | 선택 | 카드에 `만든 사람 @닉네임`으로 표시 |
| `author_url` | 선택 | 제작자 스레드 등 프로필 링크 |
| `id` | 선택 | 구분용 영문 이름 |
| `added` | 선택 | 추가한 날짜 `YYYY-MM-DD` |

### 앱 내리기
제작자가 "내려 주세요"라고 하면 해당 블록을 지우고 커밋합니다. (또는 Pickle에게 말하면 됩니다.)

## 제보 버튼 · 구글 폼 연결

- 헤더의 **'내 앱 무료로 올리기'** 버튼을 누르면 **'30초 등록 · 구글 폼 열기'** 버튼과 4줄 빠른 양식(복사 버튼)이 뜹니다.
- 구글 폼 주소는 `index.html` 안의 아래 한 줄에 들어 있어요. 폼을 바꾸면 이 값만 바꾸면 됩니다.

```js
var FORM_URL = 'https://docs.google.com/forms/d/e/.../viewform';
```

- 공식 스레드 채널: @todays1app (https://www.threads.com/@todays1app)

## 2주 검증 기준 (2026-12-26 ~ 2027-01-09)

| 기준 | 목표 | 확인 방법 |
|---|---|---|
| 제작자 제보 | **10건 이상** | 구글 폼 응답 수 (폼 만든 뒤) / 스레드로 받은 제보 |
| 일 방문자 | **100명 이상** (하루라도) | GoatCounter → Pages → `/today-solo-app/` |

- GoatCounter: https://hyphersence.goatcounter.com/ (로그인 `nos2317@gmail.com`)
- 본인 방문 제외: 폰에서 https://hyphersence.github.io/today-solo-app/?me=1 을 한 번 열면 그 브라우저는 집계에서 빠집니다(발음 변환기 3종과 같은 `pk_ignore_visit` 설정). 해제는 `?me=0`.
- 두 기준을 넘으면 상단 추천(스폰서)·배너 광고를 검토하고, 못 넘으면 가볍게 접습니다.

## 운영 원칙

- 실제로 열리는 앱만 올립니다. 가짜·더미 앱 금지.
- 앱 소개는 외부 링크로만 연결합니다. 앱 내 결제·데이터·문제는 각 제작자 서비스 기준을 따릅니다.
- 등록은 무료. 올린 뒤에도 제작자가 원하면 언제든 내립니다.
