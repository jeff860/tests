# 풀 문제 (초안 — 사람이 읽고 고른다)

> `notes/gap.md`에서 「올리기를 막는 줄」과 「`notes/keep.md`의 기능을 깨뜨릴 수 있는 줄」만 올렸다. 확인 명령은 목표 가상환경 `.venv312` 기준이다(만들기 전에는 실행되지 않는다).
> 문제 PR-1~PR-4는 서로 얽혀 있어 **한 번에** 풀어야 한다(결정 D-002). 따로 풀면 하나만 올릴 때 다른 것이 깨진다.

## PR-1 설치 판이 목표 판을 막는다
- **무엇이 막나**: Django 4.0.x 핀, Wagtail 2.16 핀, Pillow 9.5(3.12 설치 파일 없음), debug-toolbar `<4`
- **근거**: gap G-P1 · G-P2 · G-P4 · G-P5 — `requirements/base.txt:1,3,5`, `setup\lock-2022.txt:22`, `bakerydemo/urls.py:5,24`
- **완료 상태**: Python 3.12 가상환경에 Wagtail 8.1 · Django 6.0이 깔리고 의존성 충돌이 없다(`pip check`)
- **확인 방법**: `.\.venv312\Scripts\python.exe --version` → 3.12 · `-m pip show wagtail django` → 8.1 · 6.0 · `-m pip check`

## PR-2 `wagtailfontawesome`가 새 판에서 서버를 막을 수 있다
- **무엇이 막나**: 2020년 이후 갱신이 없고 `pkg_resources`(setuptools)에 기댄다. 안 뜨면 `{% load wagtailfontawesome %}`(헤드)까지 깨진다
- **근거**: gap G-P3 · G-T1 — `base.txt:4`, `wagtailfontawesome/wagtail_hooks.py:2`, `templates/includes/head.html:30`
- **완료 상태**: 서버가 뜨고 홈 화면의 헤드가 깨지지 않는다(유지하거나 대체한 방법은 `notes/decisions.md`에 적는다)
- **확인 방법**: `manage.py check` 오류 없음 · 서버를 켜고 `/`를 연다

## PR-3 `wagtail.contrib.modeladmin`이 코어에서 없어졌다
- **무엇이 막나**: 앱 목록과 `base/wagtail_hooks.py`가 이 앱을 import해서 서버 시작이 막힌다
- **근거**: gap G-P6 — `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72`
- **완료 상태**: 서버가 뜬다(관리 화면은 범위 밖이므로 `/admin/`의 모델 목록 동작은 지키지 않아도 되는지 사람이 정한다)
- **확인 방법**: `manage.py check` 오류 없음

## PR-4 옛 import · 패널 · StreamField 코드가 새 판에서 깨진다
- **무엇이 깨지나**: `wagtail.core.*` 18개 파일, `ImageChooserPanel`·`StreamFieldPanel` 등, StreamField 본문과 마이그레이션 36곳. 블로그 · 빵 · 매장 · 문의 · 검색 · 홈이 모두 이 코드에 걸려 있다
- **근거**: gap G-C1 · G-C2 · G-C3 (제거 시점은 추측 — 릴리스 노트로 확인)
- **완료 상태**: `manage.py check`와 `makemigrations --check --dry-run`이 깨끗하고, 기능 중심 테스트(F-BLOG · F-BREAD · F-LOCATION · F-SEARCH · F-CONTACT · F-API)가 모두 통과한다
- **확인 방법**: `.\.venv312\Scripts\python.exe manage.py check` · `... makemigrations --check --dry-run` · `... manage.py test`

## PR-5 실제 DB를 올려도 데이터와 API가 그대로여야 한다
- **무엇이 깨질 수 있나**: 마이그레이션으로 본문 변환, 검색 색인, API 주소의 호스트
- **근거**: gap G-D1 · G-D2 · G-D3 — `notes/keep.md` F-DATA-001·002 · F-API-004
- **완료 상태**: 페이지 31(live 31) · 이미지 37, Site `127.0.0.1:8000`, `/api/v2/pages/` `total_count` 30 · `/api/v2/images/` 37이 올리기 전과 같다
- **확인 방법**: `manage.py shell`로 `Page.objects.count()` · `Image.objects.count()` · 같은 테스트 · `..\bakerydemodb.before`와 견준다

## 올리지 않은 줄 (이유)

| 줄 | 이유 |
|---|---|
| G-C4 `USE_L10N` | 낮은 위험(추측). 새 판에서 경고나 무시로 끝나는지 PR-4 확인 중에 보고 정한다 |
| G-C5 v2 API 폐기 예고 | 예고일 뿐 8.1에서 동작은 유지. 테스트(F-API)가 지킨다 |
| G-C6 `is_open` 시각 | 문제가 아니라 테스트 조건(시각 고정) |
| G-C7 검색 | PR-4 · PR-5의 테스트로 지킨다 |
| G-F1 낡은 JS | 올리기를 막지 않고 기능도 깨지지 않을 가능성이 높다(추측). **사람이 이번에 올릴지 정한다** — 올리지 않으면 ☰는 수동 확인(D-003) |
| G-P7 production.txt | 이관 대상이 아니다. 새 가상환경은 `base.txt`로 설치할지 **사람이 정한다** |
| G-D4 지워지는 데이터 | 미확인 — PR-5 진행 중에 확인 |

## 사람이 판단할 것
1. 위 5건을 풀 문제로 받을지, 빼거나 더할 줄이 있는지
2. PR-2: `wagtailfontawesome`를 유지(대체 패키지 탐색)할지, 아이콘을 다른 방법으로 대체할지는 9단계에서 정한다
3. G-F1 · G-P7 판단
