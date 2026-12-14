# 기능 → 테스트 계획 (초안 — 사람이 읽고 승인한 뒤 테스트를 쓴다)

> `feature-tests` 스킬의 첫 단계: 어느 `F-…`가 어느 `T-…`가 되는지, 기대값을 어디서 가져오는지, ⚠ · 🕒 · ✍를 어떻게 다루는지.
> 기준: `notes/TEST_STANDARD.md` · `notes/keep.md`. 기대값은 전부 원본(`.venv`, `legacy-start`)에서 `harness/extract_expected.py`로 뽑는다(D-017).
> 파일 = `tests/test_<도메인>.py`. 한 메서드 = 표 하나(Parameterized). **메서드 수가 Django의 「Ran N tests」**이고 행 수는 `subTest`다.

## 계획

| 기능 | 테스트 ID(예정) | 확인하는 것 (Given → When → Then) | 행(예정) | 기대값 · 특이 |
|---|---|---|---|---|
| F-COMMON-001 | T-COMMON-001-FUNC-001 | 예제 데이터 → 화면 6곳을 연다 → 200이고 메뉴 글이 순서대로 보인다 | 6 + 메뉴 | 메뉴 글 순서는 원본 추출 |
| F-COMMON-002 | T-COMMON-002-FUNC-001 | → 홈을 연다 → 「Toggle navigation」과 메뉴 항목 글이 있다 | 1 | ☰ **동작은 수동**(D-003). 테스트는 보이는 글까지만 |
| F-COMMON-003 | T-COMMON-003-FUNC-001 | → `/` → 제목 · 빵 4 · 매장 3 · 블로그 6의 글과 순서 | 3구역 | ⚠ 홈 블로그 순서가 목록과 다름 |
| F-COMMON-004 | T-COMMON-004-FUNC-001 | → `/gallery/` → 이미지 제목 11개 | 11 | |
| F-COMMON-005 | T-COMMON-005-FUNC-001 | → `/about/` → 제목과 본문 글 | 본문 줄 | |
| F-BLOG-001 | T-BLOG-001-FUNC-001 | → `/blog/` → 글 6개의 제목 · 날짜 · 저자와 순서 | 6 | 날짜순 |
| F-BLOG-002 | T-BLOG-002-FUNC-001 | → `/blog/` → 태그 단추 8개와 순서 | 8 | |
| F-BLOG-003 | T-BLOG-003-FUNC-001 | → `/blog/tags/<태그>/` → 그 태그의 글만, 순서 포함 | 8 태그(정상) + `?tag=` 1(⚠ 전체 목록) | ⚠ 날짜순이 아님 |
| F-BLOG-004 | T-BLOG-004-FUNC-001 | → 없는 태그 → 302와 이동 대상 | 1(비정상) | 이동 대상은 추출 |
| F-BREAD-001 | T-BREAD-001-FUNC-001 | → `/breads/` → 빵 11개의 이름 · 원산지(복수 포함) · 종류와 순서 | 11 + `?page=2` 1(⚠ 같은 목록) | |
| F-BREAD-002 | T-BREAD-002-FUNC-001 | → 빵 상세 11개 → 이름 · 원산지 · 종류 · 설명 | 11 | |
| F-LOCATION-001 | T-LOCATION-001-FUNC-001 | → `/locations/` → 6곳의 제목 · 주소와 순서 | 6 + 슬러그 3(⚠) | ⚠ 제목≠슬러그 |
| F-LOCATION-002 | T-LOCATION-002-FUNC-001 | → 매장 6곳 상세 → 요일별 영업시간 7줄 | 6 × 7 | |
| F-LOCATION-003 | T-LOCATION-003-FUNC-001 | 🕒 시각 고정 → 매장 상세 → open / closed 문구 | Akranes 7 + 다른 매장 2 + 일요일 1 | 경계: 시작 직전 · 정각 · 끝 정각 · 끝 직후. **시각은 입력, 문구는 추출** |
| F-SEARCH-001 | T-SEARCH-001-FUNC-001 | → `/search/?q=<말>` → 결과 제목 · 종류 표시 · 순서 | `bread` + 원본에서 뽑은 3~4개 말 + 쪽 경계(10건) | 쪽당 10건 경계는 결과가 11건 이상인 말을 원본에서 찾는다 |
| F-SEARCH-002 | T-SEARCH-002-FUNC-001 | ✍ → 없는 말 → 「No results found」 | 1 | 테스트 DB에서만 |
| F-SEARCH-003 | T-SEARCH-003-FUNC-001 | ✍ → 빈 검색어 → 결과 없이 열림 | 1(누락) | |
| F-CONTACT-001 | T-CONTACT-001-FUNC-001 | → `/contact-us/` → 항목 5개와 필수(*) 표시 | 5 | |
| F-CONTACT-002 | T-CONTACT-002-FUNC-001 | ✍ → 올바른 입력을 보낸다 → 감사 글이 뜨고 제출 기록이 1건 늘어난다 | 1 + Purpose 3가지 | 감사 글은 원본 추출 |
| F-CONTACT-003 | T-CONTACT-003-FUNC-001 | ✍ → 항목을 하나씩 비우거나 잘못된 이메일로 보낸다 → 폼이 다시 나오고 제출 기록이 그대로다 | 5 + 이메일 형식 1 | 누락 · 비정상 |
| F-API-001 | T-API-001-FUNC-001 | → `/api/v2/pages/` → 총 30, 항목 키, 첫 쪽 20 · 둘째 쪽 10, 유형 필터 | 3~4 | 항목 `id` · `slug` · `title`은 전부 추출 |
| F-API-002 | T-API-002-FUNC-001 | → `limit` 20 / 21 / 100 → 200 / 400 / 400과 메시지 | 3(경계) | |
| F-API-003 | T-API-003-FUNC-001 | → `/api/v2/images/` → 총 37, 항목 키와 값 | 2 | |
| F-API-004 | T-API-004-FUNC-001 | → 페이지 API → `detail_url` · `html_url`이 `http://127.0.0.1:8000/…` | 2 | ⚠ 요청 호스트와 무관(A7 확인 완료) |
| F-DATA-001 | T-DATA-001-FUNC-001 | → 예제 데이터 → 유형별 페이지 수와 합 31 | 11 유형 | 실제 DB 수는 C-5가 따로 본다 |
| F-DATA-002 | T-DATA-002-FUNC-001 | → 이미지 37, Site 1(`127.0.0.1:8000`) | 2 | |

**규모**: 기능 26줄(COMMON 5 · BLOG 4 · BREAD 2 · LOCATION 3 · SEARCH 3 · CONTACT 3 · API 4 · DATA 2)당 메서드 1개 = **메서드 26개**. 행(`subTest`)은 약 150~200개(추출 결과에 따라).

## 이미 확인된 것 (뼈대, `tests/test_assumptions.py`)

| 가정 | 결과 | 근거 |
|---|---|---|
| A1 `tests/`가 `manage.py test`에서 발견된다 | **참** | 6개 발견 · 실행 |
| A2 기본 호스트로 화면이 열린다 | **참** | 9개 경로 모두 200 |
| A3 테스트 DB에 페이지 31 · 이미지 37 · 사이트 1 | **참** | 통과 |
| A4 검색 `bread`가 원본과 같은 6건 · 같은 순서 | **참** | 통과 |
| A5 `datetime` patch로 영업 상태가 시각을 따른다 | **참** | Akranes 5경계 통과(08:59 closed · 09:00 open · 18:00 open · 18:01 closed · 일요일 closed) |
| A6 `--tag`로 선별 | **참** | `--tag ASSUME` → 6개, 없는 태그 → 0개 |
| A7 API 주소 호스트 `127.0.0.1:8000`, `limit=100` → 400, 이미지 37 | **참** | 통과 |
| A8 임시 `MEDIA_ROOT`로 이미지 포함 화면이 열린다 | **참** | 빵 · 매장 상세 200, 저장소 `bakerydemo/media` 변경 없음 |

- 테스트 6개 실행 8초, 실제 DB `bakerydemodb`는 쓰지 않는다(테스트 DB는 메모리).

## 사람이 판단할 것

1. 위 계획 26개 메서드 구성이 맞는지(빼거나 더할 줄).
2. **기대값 추출 시점**: 다음 단계에서 `harness/extract_expected.py`를 만들어 `.venv`로 돌리면 `tests/expected/*.json`이 생긴다. 그때 `tests/expected/`의 Edit · Write 두 줄(`.claude/settings.json:40-41`)을 **잠시 풀어 주셔야 한다.** 승인하시면 푸는 시점을 알려 달라고 하시고, 끝난 뒤 다시 막는다.
3. `tests/test_assumptions.py`(탐색용 6개)는 기준점 전에 지운다. 그때까지 두는 것에 동의하는지.
4. **테스트 수 하한**(CONTRACT)은 Django의 「Ran N tests」(메서드 수)로 적을지, 행 수도 함께 적을지. 추천: 둘 다 적는다(행 수는 `harness/`의 점검 도구가 센다 — 6단계).
