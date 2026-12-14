# 차이 분석 (초안 — 사람이 읽고 보완) — Python 3.10 · Django 4.0.10 · Wagtail 2.16.3 → Python 3.12 · Django 6.0 · Wagtail 8.1

> 이 문서는 찾기만 했다. 아무것도 고치거나 설치하지 않았다.
> **확인** = 이번에 코드·명령 출력·공식 문서를 직접 봄. **추측** = 아직 직접 확인 못 함(근거 URL은 `notes/REFERENCES_CANDIDATES.md`, 확인은 9단계에서).
> 설치된 판(`py -3.12 ..\setup\kituv.py pip list -p .venv`): django 4.0.10 · wagtail 2.16.3 · wagtailfontawesome 1.1.4 · django-debug-toolbar 3.8.1 · pillow 9.5.0 · setuptools 81.0.0 · django-modelcluster 5.3 · django-taggit 2.1.0 · django-treebeard 4.7.1 · django-filter 21.1 · djangorestframework 3.15.1 · willow 1.4.1 · telepath 0.3.1.

## 1. 패키지 (올리기를 막는 것)

| # | 구분 | 항목 | 어느 패키지가 어느 범위를 요구하나 | 근거 | 상태 |
|---|---|---|---|---|---|
| G-P1 | 막음 | Django 핀 | `Django>=4.0,<4.1`이라 6.0을 못 깐다 | `requirements/base.txt:1` | 확인 |
| G-P2 | 막음 | Wagtail 핀 | `wagtail>=2.16,<2.17`이라 8.1을 못 깐다. 2.16은 Django 3.2·4.0 / Python 3.10까지, 8.1은 Django 5.2·6.0·6.1 / Python 3.11~3.15 | `base.txt:3` · 공식 Upgrading 표 | 확인 |
| G-P3 | 막음 | `wagtailfontawesome` | `>=1.1.3,<1.2`로 묶임(설치 1.1.4). PyPI 최신은 1.2.1(2020-01-20)이고 Wagtail 분류가 없다. 코드가 `from pkg_resources import parse_version`을 쓴다 → `pkg_resources`는 setuptools 몫이고 Python 3.12 새 가상환경에는 setuptools가 기본으로 없다. 키트가 원본에 `setuptools==81.0.0`을 따로 박은 까닭이 이것이다 | `base.txt:4` · `.venv\lib\site-packages\wagtailfontawesome\wagtail_hooks.py:2` · `setup\lock-2022.txt:2,25` · 서버 시작 경고 | 확인 / 8.1에서 동작은 **추측** |
| G-P4 | 막음 | `django-debug-toolbar` | `>=3.2,<4` 핀(설치 3.8.1). 최신 9.0.0은 Django 5.2·6.0·6.1을 지원 [PyPI]. `urls.py`가 **조건 없이** `import debug_toolbar`(`:5`)하고 `debug_toolbar.urls`(`:24`)를 걸어서, 이 패키지가 없거나 맞지 않으면 서버 전체가 안 뜬다 | `base.txt:5` · `bakerydemo/urls.py:5,24` · `settings/base.py:66,78` | 확인 |
| G-P5 | 막음 | `Pillow` | 설치 9.5.0. Wagtail 2.16이 Pillow를 10 아래로 묶고 9.5에는 Python 3.12용 설치 파일이 없다(교안 1부 표). 알려진 취약점의 절반이 Pillow | `setup\lock-2022.txt:22` | 교안 인용 — 직접 확인 **추측** |
| G-P6 | 막음 | `wagtail.contrib.modeladmin` | **Wagtail 6.0에서 코어 제거**, 외부 `wagtail-modeladmin`으로 이동 [6.0 노트 확인]. 그 패키지 2.5.0은 `Wagtail>=7.0`을 요구하고 설명상 7.0·7.4·8.0까지 명시 [PyPI 확인]. 8.1은 **추측** | `settings/base.py:57` · `base/wagtail_hooks.py:1-2,71-72` | 확인 / 8.1 호환 추측 |
| G-P7 | 판단 | `requirements.txt`가 `-r requirements/production.txt`(uwsgi · psycopg2 · boto3 1.9 · elasticsearch 5.5 …)를 끌어온다 | 키트 lock(38개)은 `base.txt` 기준이라 이 줄들은 이관 대상이 아니다. 새 가상환경은 `base.txt`로 설치할지 정해야 한다(uwsgi는 Windows 불가 — 추측) | `requirements.txt:1` · `requirements/production.txt` | 확인 / 판단 필요 |

## 2. 코드 (올리면 깨질 수 있는 것)

| # | 구분 | 항목 | 근거 | 상태 |
|---|---|---|---|---|
| G-C1 | 깨짐 | `wagtail.core.*` import — 18개 파일. 3.0에서 `wagtail`로 이름이 바뀌었고 옛 경로는 이후 판에서 제거됐다 | `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `base/blocks.py:3` · `search/views.py:5` · `base/templatetags/navigation_tags.py:3` · `urls.py:9` · `settings/base.py:60` `'wagtail.core'` · `load_initial_data.py:8` | 사용처 확인 / 제거 시점 **추측** |
| G-C2 | 깨짐 | `ImageChooserPanel` · `StreamFieldPanel` · `wagtail.admin.edit_handlers` · `wagtail.images.edit_handlers` · `wagtail.snippets.edit_handlers` — 이후 판에서 `FieldPanel`과 `wagtail.admin.panels`로 통합 | `base/models.py:8-19,60,129,253,261,265,320,356` · `blog/models.py:13-18,82,156` · `breads/models.py:7-14,127,174` · `locations/models.py:10,13,123,169` | 사용처 확인 / 제거 시점 **추측** |
| G-C3 | 깨짐 | `StreamField(...)` 정의(`use_json_field` 없음)와 마이그레이션 36곳의 `wagtail.core`·`StreamField` 참조 — 본문이 JSON으로 바뀌는 판을 지나므로 마이그레이션·데이터 변환이 필요하다 | `base/models.py`(`body`) · `blog/models.py` · `breads/models.py` · `locations/models.py` · `bakerydemo/*/migrations/*.py` | 사용처 확인 / 영향 **추측** |
| G-C4 | 올림 | `USE_L10N = True` — Django 5.0에서 설정이 제거됨 | `settings/base.py:152` | **추측**(낮은 위험) |
| G-C5 | 영향 | 8.1 노트의 「v2 API 폐기 예고」「`ajax_template` 캐시 변경」「내부 admin API 교체」 — 이 사이트 API는 `wagtail.api.v2`를 쓴다(예고만, 동작은 유지) | `bakerydemo/api.py:1-15` · 8.1 릴리스 노트 | 노트 확인 / 사이트 영향 **추측** |
| G-C6 | 주의 | `LocationPage.is_open()`이 `datetime.now()`(시간대 없음)를 쓰고 `USE_TZ=True`다 — 판을 올려도 값이 같아야 하는 동작. 테스트는 시각 고정 | `locations/models.py:185` · `settings/base.py:154` | 확인 |
| G-C7 | 영향 | 검색: DB 백엔드 `Query` · `add_hit` · 검색 색인 | `search/views.py:4,40-41` · `settings/base.py:179` | 확인 / 8.1 영향 **추측** |

## 3. 템플릿 · 프런트

| # | 구분 | 항목 | 근거 | 상태 |
|---|---|---|---|---|
| G-T1 | 막음 | `{% load wagtailfontawesome %}` — G-P3과 같은 패키지. 8.1에서 안 뜨면 헤드가 깨진다 | `templates/includes/head.html:30` | 확인 |
| G-F1 | 지원 끝 | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond(IE8용). ☰ 메뉴가 `data-toggle="collapse"`로 이 JS에 기댄다 | `templates/base.html:42-43` · `includes/head.html:46-47` · `includes/header.html:8` · `static/js/` | 확인 |
| | | 판을 올리는 것을 **막지 않는다**. 사이트가 자기 `static/js`를 쓰므로 Wagtail 판과 무관 — 올린 뒤에도 같게 동작할 가능성이 높다 | — | **추측** → ☰는 수동 확인(D-003) |

## 4. 데이터

| # | 구분 | 항목 | 근거 | 상태 |
|---|---|---|---|---|
| G-D1 | 깨짐 | 실제 DB `bakerydemodb`(페이지 31 · 이미지 37)를 Wagtail 2.16 → 8.1 마이그레이션으로 올려야 한다. 본문(StreamField) 변환 포함. 백업 `..\bakerydemodb.before` 먼저 | `notes/keep.md` F-DATA-001·002 | 확인(수) / 변환 영향 **추측** |
| G-D2 | 영향 | API 주소의 호스트가 DB의 Site(`127.0.0.1:8000`)에서 나온다 — 올린 뒤에도 같아야 한다 | F-API-004 | 확인 |
| G-D3 | 영향 | 올린 뒤 검색 색인을 다시 만들어야 한다(DB 검색 백엔드, 교안 부록 「실제 DB 올리기」) | 교안 4부 | **추측** |
| G-D4 | 판단 | 올리는 동안 지워지는 데이터가 있는지 — 아직 확인 못 함 | — | **추측** |

## 5. 내 체크리스트(`notes/keep.md`)의 기능별 위험

| 기능 | 위험 | 막는/깨는 줄 |
|---|---|---|
| F-COMMON-001~004 (메뉴 · 홈 · 갤러리) | 헤드가 `wagtailfontawesome`에 기댄다. 홈은 `navigation_tags`(`wagtail.core` import) | G-P3 · G-T1 · G-C1 |
| F-COMMON-002 (☰) | JS 자체는 안전, 템플릿이 깨지면 같이 | G-F1 |
| F-BLOG-001~004 (목록 · 태그) | `RoutablePageMixin`, modelcluster/taggit 호환, 모델의 StreamField | G-C1 · G-C3 |
| F-BREAD-001~002 | 모델 · 패널 · StreamField · snippets | G-C1 · G-C2 · G-C3 |
| F-LOCATION-001~003 (매장 · 영업 상태) | `is_open()`의 시각 처리(값은 같아야 함), 모델 | G-C6 · G-C1 |
| F-SEARCH-001~003 | 검색 뷰의 `wagtail.core` import, 색인 | G-C1 · G-C7 · G-D3 |
| F-CONTACT-001~003 (문의) | `wagtail.contrib.forms`, 감사 글(`thank_you_text`) 데이터 | G-C1 · G-C3 |
| F-API-001~004 | `wagtail.api.v2`(예고), Site 주소, `limit` 상한 20 | G-C5 · G-D2 |
| F-DATA-001~002 | 마이그레이션 | G-D1 |
| (관리 화면 `/admin/`) | 범위 밖이지만 G-P6 modeladmin 제거는 `base/wagtail_hooks.py`를 통해 **서버 시작 자체**를 막는다 | G-P6 |

## 6. 이관 방식 관련 (결정 D-002 연동)

- 공식 문서는 한 번에 한 feature release씩 올리라고 권한다(2.16 → 8.1은 약 20개 릴리스). 교안대로 한 번에 시도하되, 막히면 분할할 순서를 8단계 로드맵에 미리 적는다.
- Wagtail 3.0 이후 5.2부터 Python 3.12를 지원한다(Upgrading 표). 분할할 때 Python 판을 맞출 구간이 필요하다.

## 읽을 곳 · 사람이 판단할 것

- 이 표에서 `확인` 열이 **추측**인 줄은 9단계(단계별 수정)에서 릴리스 노트로 확인한다.
- G-P7(production.txt를 새 가상환경에 설치할지), G-F1(낡은 JS를 이번에 올릴지)은 사람이 정해 `notes/decisions.md`에 적는다.
