# 테스트 구축 기준 (초안 — 사람이 읽고 보완) — Fixture · Factory · Parameterized

> `CLAUDE.md` 6·7절의 원칙을 이 프로젝트의 스택에 맞춰 구체화한 문서다. 5단계(`feature-tests` 스킬)는 이 문서를 따라 테스트를 만든다.
> 표시: **확인** = 이번에 코드·파일로 확인 / **가정** = 5단계에서 만들면서 검증할 것(틀리면 이 문서를 고친다).

## 0. 가장 큰 제약 — 같은 테스트가 두 판에서 **수정 없이** 돌아야 한다

테스트는 지금 판(Python 3.10 · Django 4.0 · Wagtail 2.16)에서 만들고, 기준점 뒤로는 고치지 않으며(C-4), 같은 파일이 목표 판(3.12 · 6.0 · 8.1)에서 그대로 통과해야 한다. 그래서:

1. **새 의존성을 넣지 않는다.** `factory_boy` · `pytest-django` · `freezegun` 등은 쓰지 않는다. Django 표준 `unittest` 기반(`django.test.TestCase`)과 표준 라이브러리만 쓴다. (이유: 새 패키지가 두 판 모두에서 설치되는지가 새 변수가 된다.)
2. **Wagtail의 테스트 도구를 쓰지 않는다.** `wagtail.tests.utils`(2.16)는 `wagtail.test.utils`(이후 판)로 옮겨졌다. 필요한 일은 Django 테스트 클라이언트로 한다.
3. **판마다 이름이 바뀌는 import는 한 곳에서만 한다**: `tests/compat.py` (예: `Page` · `Site`가 `wagtail.core.models`인지 `wagtail.models`인지). 다른 테스트 파일은 `compat`만 import한다. 이 파일이 두 판에서 모두 도는 유일한 분기 지점이다.
4. 판마다 달라질 수 있는 것(HTML 구조 · 클래스 이름 · 내부 필드 · 쿼리 모양)은 확인하지 않는다. 화면의 **보이는 글 · 순서 · 링크**, API의 **JSON 값**, **저장된 수**만 확인한다.
5. 새 판에서 **데이터 fixture를 고쳐야** 로드되는 일이 생기면 그것은 테스트 입력의 변경이다. 기대값은 그대로 두고 fixture 변경 사유를 `notes/decisions.md`에 적는다(가정 — 5단계에서 현 판으로 만들 때는 해당 없음).

## 1. 폴더 구조

```
tests/
├── __init__.py
├── compat.py          ← 판마다 다른 import를 한 곳에서 (0절 3번)
├── base.py            ← Fixture: 공통 TestCase · 데이터 로드 · 미디어 · 시각 고정 · 화면 글자 뽑기
├── factories.py       ← Factory: 추가 데이터를 만드는 함수들
├── test_common.py     ← 도메인마다 한 파일: F-COMMON-xxx
├── test_blog.py · test_bread.py · test_location.py · test_search.py
├── test_contact.py · test_api.py · test_data.py
└── expected/          ← 기대값(원본 출력). 한 번 만들고 고치지 않는다
    └── <도메인>.json
harness/extract_expected.py   ← 원본(.venv, legacy-start)에서 기대값을 뽑는 스크립트 (4절)
```

- 실행은 저장소 맨 위에서 `.\.venv\Scripts\python.exe manage.py test`(확인: `tests/`가 패키지면 Django가 찾는다. **가정** — 5단계에서 첫 테스트로 확인).
- 한 파일에 한 도메인(`CLAUDE.md` 7절의 DOMAIN). 파일 이름이 영향 범위 선별의 단위가 된다.

## 2. Fixture 기준 — 환경 설정 · 초기화 · 정리를 공통화한다

공통 부모 `FeatureTestCase`(`tests/base.py`)가 다음을 맡는다. 테스트 파일은 상속만 한다.

| 책임 | 방법 | 이유 |
|---|---|---|
| **데이터** | 원본이 쓰는 `bakerydemo/base/fixtures/bakerydemo.json`을 `setUpTestData`에서 `loaddata`로 한 번 로드하고 `update_index`를 돈다. 확인: 이 파일이 `load_initial_data`가 쓰는 원본이고 252개 객체(페이지 31 · 이미지 37 · 사이트 1)다. 검색이 DB 백엔드라(`settings/base.py:179`) 색인이 필요하다. | 「테스트 DB에는 원본 서버와 같은 예제 데이터」(교안). 클래스마다 한 번만 로드해 느려지지 않게 한다 |
| **격리** | `django.test.TestCase`(테스트마다 트랜잭션 롤백). 쓰기 테스트(문의 제출 · 검색 기록)도 여기서 돈다 | 테스트끼리 데이터가 새지 않고 재현된다. 실제 DB `bakerydemodb`는 절대 쓰지 않는다(테스트 DB는 별도 · 메모리) |
| **미디어** | `MEDIA_ROOT`를 임시 폴더로 바꾸고(`override_settings`) 원본 `base/fixtures/media`를 복사해 둔다. 끝나면 지운다 | 화면이 이미지 렌더(rendition)로 파일을 만들 수 있어, 저장소의 `bakerydemo/media`를 건드리지 않게 한다 |
| **시각 고정** | `mock.patch("bakerydemo.locations.models.datetime")`로 `datetime.now()`를 고정하는 도우미 `at(요일, 시각)` | 영업 상태(`locations/models.py:185-186`)가 `from datetime import datetime`(`:1`)으로 `datetime.now()`를 쓴다. 표준 라이브러리 `unittest.mock`만 쓴다(0절 1번) |
| **화면 글자** | `visible_text(response)` — 표준 `html.parser`로 `<script>` · `<style>`을 빼고 줄 단위 글자 목록을 돌려준다 | HTML 구조가 달라도 보이는 글이 같으면 통과(0절 4번) |
| **요청** | `self.client`를 쓴다. 호스트는 기본값이다. **가정**: Wagtail이 기본 사이트(`127.0.0.1:8000`, `is_default_site`)로 이어 준다. 아니면 `HTTP_HOST="127.0.0.1"`을 넣는다(확인: `settings/dev.py`가 `ALLOWED_HOSTS=['*']`) | |

규칙: 테스트 파일은 `setUp`에서 데이터를 새로 만들지 않는다. 공통 로드는 `FeatureTestCase`에만 둔다.

## 3. Factory 기준 — 추가 데이터를 만드는 공통 함수

fixture만으로는 못 만드는 **경계값 · 비정상값 · 상태별** 데이터를 `tests/factories.py`의 함수로 만든다(`CLAUDE.md` 6절 3번).

- 함수 하나가 도메인 객체 하나를 만든다. **기본값**을 주고 키워드 인자로 **재정의**한다: 예 `make_location(title="Test", hours={"MON": ("09:00", "18:00")}, **overrides)`.
- 의존 관계(부모 페이지 · 시간표 · 태그)는 함수 안에서 만든다. 부모는 fixture의 인덱스 페이지(`LocationsIndexPage` 등)에 `add_child`로 붙인다(`add_child`는 두 판에서 같다 — **가정**).
- 같은 일을 하는 함수를 새로 만들지 않는다. 있는 것을 먼저 쓰고, 없을 때만 `factories.py`에 **한 곳에** 더한다.
- 만들 후보(5단계에서 필요한 만큼만): `make_location` · `make_blog_post(tags=[...])` · `make_bread`.
- 원본 fixture의 객체는 Factory로 다시 만들지 않는다(중복).

## 4. 기대값 기준 — 원본이 실제로 낸 출력

- 기대값은 `tests/expected/<도메인>.json`에 둔다. **손으로 쓰지 않고** `harness/extract_expected.py`가 원본(`.venv`, 태그 `legacy-start`)에서 뽑는다. 같은 스크립트를 다시 돌리면 같은 값이 나와야 한다(재현성).
- 스크립트는 테스트와 **같은** `FeatureTestCase` 데이터 로드 · 시각 고정으로 화면을 요청해 `visible_text` 결과와 API JSON을 저장한다. 그러면 기대값과 테스트의 데이터 조건이 어긋나지 않는다.
- 뽑은 값은 `notes/keep.md`에 적힌 실측(서버 `curl`)과 대조한다. 다르면 멈추고 사람에게 묻는다.
- ⚠ 원본의 이상한 동작은 기대값에 그대로 넣고 `note` 필드에 ⚠를 적는다(`keep.md`의 표시와 같게).
- **권한**: `tests/expected/`는 쓰기가 막혀 있다. 처음 만들 때만 사람이 그 폴더의 Edit · Write 두 줄을 잠시 풀고, 끝나면 다시 막는다. 그 뒤로 기대값은 고치지 않는다(C-4).

## 5. Parameterized 기준 — 입력 · 기대 · 테스트 ID를 한 데이터 구조로

같은 실행 · 검증 흐름이면 테스트 메서드 **하나**에 **표 하나**를 둔다. 확장은 표에 행을 더하는 것뿐이다.

```python
# 기능: 블로그에서 태그를 누르면 그 태그의 글만 남는다 · F-BLOG-003 · T-BLOG-003-FUNC-001
@tag("F-BLOG-003")
def test_tag_filter_shows_only_that_tag(self):
    for row in EXPECTED["tag_filter"]:                       # 표: tests/expected/blog.json
        with self.subTest(test_id=row["id"], tag=row["tag"]):
            resp = self.client.get(f"/blog/tags/{row['tag']}/")   # When: 태그 경로를 연다
            self.assertEqual(titles(resp), row["titles"])         # Then: 보이는 글 제목과 순서
```

행의 모양: `{"id": "T-BLOG-003-FUNC-001", "kind": "normal|boundary|abnormal|missing", "tag": "yeast", "titles": [...], "note": "⚠ …"}`.

- `kind`로 정상값 · 경계값 · 비정상값 · 누락값을 구분해 커버리지를 한눈에 본다(`FEATURE_CHECKLIST` 7항의 분류).
- 경계값은 **바뀌는 바로 그 값과 한 칸 넘은 값**을 둘 다 행으로 둔다(영업 상태: 18:00 open / 18:01 closed).
- 행마다 `id`가 있어 실패 메시지에 테스트 ID가 나온다.
- 구조(Given · When · Then)는 주석으로 나눈다(`CLAUDE.md` 6절 2번).

## 6. ID · 태그 규칙 (선별 실행을 기계적으로 하기 위해)

- 모든 테스트 메서드에 `@tag("F-…")`(기능 ID, 여러 기능이면 여러 개)를 단다. Django가 `--tag`로 골라 돌려 준다 — 예: `manage.py test --tag F-BLOG-003`. (확인: `django.test.tag`는 오래된 표준 기능이다. **가정**: 두 판에서 같게 동작 — 5단계에서 확인.)
- 테스트 ID(`T-DOMAIN-NNN-TYPE-NNN`)는 메서드 바로 위 주석과 표 행의 `id`에 적는다.
- 파일 이름 `test_<도메인>.py`와 `@tag`가 **영향 범위 선별**의 두 키다: 코드가 바뀌면 `notes/FEATURE_MAP.md`(6단계)가 기능 ID를 알려 주고, 그 ID의 태그로 돌린다.
- 한 테스트가 여러 기능이면 태그를 여럿 달고 매핑에 다대다로 적는다(`CLAUDE.md` 7절).

## 7. 리뷰 · 하네스 검증 항목 (5단계 이후 늘 확인)

리뷰(`review-diff`)와 6단계 하네스가 다음을 확인한다.

1. 모든 테스트에 `@tag("F-…")`와 테스트 ID 주석이 있고 형식(`F-DOMAIN-NNN` · `T-…-TYPE-NNN`)이 맞다. ID 중복 · 끊어진 참조(없는 기능 ID)가 없다.
2. `keep.md`의 기능이 테스트 없이 남지 않았다. 테스트가 없는 기능은 ✍·수동(☰)으로 표시돼 있다.
3. **중복 구현 없음**: 데이터 로드 · 시각 고정 · 글자 뽑기 · 객체 생성이 `base.py` · `factories.py` 밖에 새로 생기지 않았다.
4. 같은 흐름의 케이스가 메서드 복사가 아니라 **표의 행**으로 늘었다.
5. 확인은 보이는 글 · 순서 · 링크 · JSON 값 · 저장된 수뿐이다(HTML 클래스 · 쿼리 개수 · 함수 이름이 없다).
6. 기대값은 `tests/expected/`의 파일에서만 오고, 테스트 파일에 숫자 · 문장을 새로 박지 않았다(경계 시각처럼 입력인 것은 예외).
7. 실제 DB · 네트워크 · `sleep`을 쓰지 않는다. 쓰기 테스트는 테스트 DB에서만.
8. 새 의존성이 없다(`requirements/` 변경 없음).
9. 테스트 수가 `CONTRACT.md`의 기준점 수보다 줄지 않았다.

## 8. 5단계에서 만들며 검증할 가정 (틀리면 이 문서를 고친다)

| # | 가정 | 확인 방법 |
|---|---|---|
| A1 | `tests/` 패키지가 `manage.py test`에서 발견된다 | 빈 테스트 하나 |
| A2 | 기본 클라이언트 호스트로 사이트가 기본 사이트로 이어져 화면이 열린다 | 홈 200 |
| A3 | `loaddata` + `update_index`로 테스트 DB에 31 페이지 · 37 이미지가 생긴다 | F-DATA 테스트 |
| A4 | `search`가 테스트 DB에서 원본과 같은 6건을 같은 순서로 낸다 | F-SEARCH-001 |
| A5 | `mock.patch("bakerydemo.locations.models.datetime")`로 영업 상태가 시각을 따른다 | F-LOCATION-003 |
| A6 | `--tag`로 기능 ID 선별이 된다 | `test --tag F-BLOG-003` |
| A7 | API 주소의 호스트가 `127.0.0.1:8000`으로 나온다(요청 호스트와 무관) | F-API-004 |
| A8 | 임시 `MEDIA_ROOT`로도 화면(이미지 포함)이 열린다 | 홈 · 빵 상세 200 |

## 9. 만들 순서 (5단계)

1. `tests/__init__.py` · `compat.py` · `base.py`(+ A1·A2·A3) 와 `harness/extract_expected.py`의 뼈대
2. `feature-tests` 스킬의 첫 단계: 기능 → 테스트 표를 사람에게 보인다
3. 도메인 하나씩 테스트와 기대값 → 현 판에서 모두 통과
4. 일부러 깨 보기(한 번에 버그 하나, `git restore`로 되돌림)
5. 테스트 수를 `CONTRACT.md`에 적고, 사람이 `tests-baseline`을 커밋 · 태그

## 사람이 판단할 것

1. **새 의존성 없이 표준 `unittest`만**(0절 1·2번)으로 가도 되는지 — 대안은 `factory_boy` · `pytest-django`이나 두 판 모두의 설치가 새 변수다.
2. 테스트를 저장소 루트 `tests/`에 두는 것(교안 구조)을 유지할지 — 앱 안(`bakerydemo/*/tests`)에 두면 파일이 흩어져 `tests-baseline` 비교가 어렵다.
3. 기대값을 **스크립트로 추출**(`harness/extract_expected.py`)하는 방식 — 손으로 쓰는 것보다 재현되지만 파일이 하나 더 늘고 `harness/`는 5단계에서 새로 만든다.
