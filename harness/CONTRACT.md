# 검증 기준 (CONTRACT) — bakerydemo를 Wagtail 8.1 · Django 6.0 · Python 3.12로 올린다

> 초안. 사람이 읽고 보완해 확정한다. 확정 뒤에는 에이전트가 이 파일을 고치지 않는다(「기록」 절만 예외).
> 근거 문서: `CLAUDE.md` · `notes/request.md` · `notes/keep.md` · `notes/gap.md` · `notes/problems.md` · `notes/decisions.md`

## 1. 목표 — 끝나면 참이 되는 것 (판 번호로)

| 항목 | 지금(원본) | 목표 |
|---|---|---|
| Python | 3.10.22 (`.venv`) | **3.12.x** (`.venv312`) |
| Django | 4.0.10 | **6.0.x** (D-001) |
| Wagtail | 2.16.3 | **8.1.x** |
| 유저가 쓰는 기능 | `notes/keep.md` 그대로 | 그대로 |
| 방식 | — | 한 번에 올린다. 막히면 기준점에서 판을 나눠 올린다(D-002) |

## 2. 유지할 기능 — `notes/keep.md`의 줄 (4부에서 줄마다 테스트가 붙는다)

| 도메인 | 기능 ID | 한 줄 | 비고 |
|---|---|---|---|
| COMMON | F-COMMON-001~005 | 메뉴 · 홈 · 갤러리 · About | 002(☰)는 **수동 확인**(D-003) |
| BLOG | F-BLOG-001~004 | 목록 순서 · 태그 단추 · 태그 필터 · 없는 태그 | ⚠ 태그는 경로로만 동작 |
| BREAD | F-BREAD-001~002 | 목록(원산지 · 종류) · 상세 | |
| LOCATION | F-LOCATION-001~003 | 목록 · 영업시간 · 영업 상태 문구 | 🕒 시각 고정 · ⚠ 제목과 슬러그가 어긋남 |
| SEARCH | F-SEARCH-001~003 | 검색 결과 · 결과 없음 · 빈 검색어 | |
| CONTACT | F-CONTACT-001~003 | 폼 항목 · 제출 → 감사 화면 · 필수 누락 | ✍ 테스트 DB에서만 |
| API | F-API-001~004 | pages 30 · limit 400 · images 37 · 주소 호스트 | ⚠ 호스트는 DB의 Site(`127.0.0.1:8000`) |
| DATA | F-DATA-001~002 | 페이지 31 · 이미지 37 | |

원본의 이상한 동작(⚠)은 고치지 않고 지킨다. 새 판이 그 동작을 바꾸면 사람이 결정하고 `notes/decisions.md`에 적는다.

## 3. 완료 기준 — 내가 돌릴 명령과 기대하는 결과

명령 창(PowerShell), `modernize\bakerydemo`에서. 에이전트의 요약이 아니라 **내가 돌린 출력**으로 본다.

| # | 확인 | 명령 | 기대하는 결과 |
|---|---|---|---|
| C-1 | 목표 판 | `.\.venv312\Scripts\python.exe --version` | `Python 3.12.x` |
| C-1 | | `.\.venv312\Scripts\python.exe -m pip show wagtail django` | Wagtail `8.1.x` · Django `6.0.x` |
| C-1 | 의존성 충돌 | `.\.venv312\Scripts\python.exe -m pip check` | `No broken requirements found.` |
| C-2 | 시스템 점검 | `.\.venv312\Scripts\python.exe manage.py check` | `no issues` |
| C-2 | 빠진 마이그레이션 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | `No changes detected` |
| C-3 | 기능 보존 | `.\.venv312\Scripts\python.exe -Wa manage.py test` | `OK` · 실패 0 · 건너뜀 0 · **테스트 수 ≥ 기준점 때의 수** |
| C-4 | 테스트 · 기대값 불변 | `git diff --stat tests-baseline -- tests` | 출력이 **비어 있다** |
| C-5 | 데이터 보존 | `manage.py shell`로 `Page.objects.count()` · `Image.objects.count()` (`.venv312`) | **31 · 37** (올리기 전과 같다) |
| C-5 | API 보존 | 같은 테스트의 F-API 항목 | pages `total_count` 30 · images 37 · 항목 이름과 값이 기대값과 같다 |
| C-6 | 화면 | 새 서버(`.venv312`, 8040)에서 `keep.md`를 한 줄씩 | 원본과 같다. ☰는 창을 좁혀 직접 눌러 본다 |
| C-7 | 기준점과 결과 커밋 | `git log --oneline` · `git status` | 기준점 태그와 올린 커밋이 있고, 남은 변경이 없다 |

- **테스트 수 하한**: 기준점 때의 수 = `____`개 (5단계 테스트 구축이 끝나면 사람이 적는다). 이 수보다 줄면 실패다.
- 새 판이 원본 버그를 고쳐 결과가 달라졌다면 실패로 두고 멈춘다. 지킬지 기대값을 바꿀지는 사람이 정한다.

## 4. 변경 범위

**고쳐도 되는 것** (단계가 정한 파일만, 고칠 때마다 확인)

| 대상 | 조건 |
|---|---|
| `requirements/base.txt` | 목표 판으로 핀 변경(D-010). 고치기 전에 묻는다 |
| `bakerydemo/**/*.py` · `bakerydemo/templates/**` | `notes/analysis-<문제>.md`에서 승인한 「바꿀 파일」만 |
| `bakerydemo/settings/*.py` | 같은 조건 |
| `bakerydemo/*/migrations/*.py` | 새 판이 요구해 승인한 것만(G-C3). 기존 마이그레이션을 고치면 사유를 `decisions.md`에 적는다 |
| `notes/` | 자유롭게 쓴다 |
| `CLAUDE.md` 3절 실행 명령 | `.venv` → `.venv312`로 바꾼다. 묻고 고친다 |
| `.venv312/` · `bakerydemodb` | 생성 · 올리기는 묻고, DB는 `..\bakerydemodb.before` 백업 뒤에만 |

**고치면 안 되는 것**

| 대상 | 까닭 |
|---|---|
| `tests/` (기준점 뒤) · `tests/expected/` | 기능 보존의 기준. 통과시키려고 고치지 않는다 |
| `.venv/` (원본 가상환경) | 원본 출력을 다시 뽑을 기준 |
| 태그 `legacy-start` · 기준점 태그 | 돌아올 곳 |
| `bakerydemodb` (백업 · 테스트 통과 전) | 원본 데이터 |
| `requirements/production.txt` | 이번 범위 밖(D-010) |
| `bakerydemo/static/js/*`(jQuery · bootstrap) | 이번에 올리지 않는다(D-009) |
| `harness/`의 문서 이외 | 검증 도구 |
| `.claude/` · `srcBU/` | 사람이 확인(`.claude/`) · 백업 복사만(`srcBU/`) |

## 5. 기준점과 되돌리기

1. **기준점 1 `legacy-start`**: 원본. 이미 있다.
2. **기준점 2 `tests-baseline`** (D-013): 기능 중심 테스트가 지금 판에서 모두 통과한 커밋. 이 뒤로 `tests/`를 고치지 않는다. C-4의 `<기준점 태그>`는 이 이름이다. 업그레이드가 끝난 뒤의 태그는 `modernized-8.1`을 추천한다(그때 정한다).
3. 올리기 전 `Copy-Item bakerydemodb ..\bakerydemodb.before`. 되돌리기: `Copy-Item ..\bakerydemodb.before bakerydemodb -Force`. git은 가상환경과 DB를 되돌리지 않는다.
4. 막히면: 기준점 2로 돌아가 판을 나눠 올린다. 순서는 8단계 `ROADMAP.md`가 미리 정한다. 이유와 결정은 `notes/decisions.md`에 적는다.

## 6. 기록 (이 절만 확정 뒤에도 고친다)

| 날짜 | 단계 | 명령 | 출력 요약 | 통과? | 확인한 사람 |
|---|---|---|---|---|---|
| | | | | | |
