# 참조 문서·MCP 후보 레포트 (적용 전 — 사람이 판단)

> 분석과 근거 기반 추천만 담았다. 적용은 사람이 이 문서를 읽고 지시한다. 지시 전에는 MCP를 설치하지 않고 `CLAUDE.md`에도 옮기지 않는다.
> 작성일 2026-12-14. **[확인]** = 이번에 공식 페이지를 직접 읽어 확인. **[미확인]** = 이름·URL을 알지만 이번에 열어 보지 않음(적용 전 열어 볼 것).

## 먼저 알 것 (핵심 발견 3)

1. **목표 판 조합은 공식 지원 표 안에 있다 [확인].** Wagtail 8.1 = Django 5.2·6.0·6.1 / Python 3.11~3.15. **결정: Django 6.0**(`notes/decisions.md` D-001).
2. **공식 권고와 교안 방식이 충돌한다 [확인].** Wagtail 문서: "한 번에 한 feature release씩, 여러 판 뒤처졌어도"(2.16→8.1은 약 20개 릴리스), Django·Python 업그레이드는 Wagtail과 **별도 단계**로. **결정: 교안대로 한 번에**(D-002). 막히면 기준점에서 나눠 올리며, 그 순서는 8단계 로드맵에 미리 적는다.
3. **Wagtail 2.16이 지원하는 Python은 3.10까지, 8.1은 3.11부터 [확인]** → 새 `.venv312`에서 중간 판(예: 2.16→…)을 거치려면 중간 판이 3.12를 지원하는 구간(5.2부터 — 1부 표 기준)이 필요해, 나눠 올릴 때 Python 판도 함께 계획해야 한다.

## 단계별 추천 (근거 3줄 이내)

### ① 체크리스트 설계 (3단계)
참고: **A** 프로젝트 자체 코드(`urls.py` · `api.py` · 앱별 `models.py` · `templates/`) · **B** Wagtail API v2 설정 `https://docs.wagtail.org/en/stable/advanced_topics/api/v2/configuration.html` · 사용법 `.../usage.html` [확인] (두 페이지 모두 "v2 API 폐기 예정" 경고가 있다. 8.1 노트의 예고와 일치)
- A: 공식 문서는 "있을 수 있는 기능"을 말하고, 코드가 "이 사이트가 실제 제공하는 기능"을 말한다. 기능 식별의 1차 근거다.
- B: `/api/v2/pages/` 응답 필드 규칙(필터·fields·검색 파라미터)을 알아야 API 기능의 경계값 케이스를 빠뜨리지 않는다.
- MCP는 필요 없다. 로컬 코드와 실제 서버 실행이 근거다.

### ② 테스트 구축 기준 설계 (4단계)
참고: **C** Django 테스트 문서 `https://docs.djangoproject.com/en/6.0/topics/testing/` [확인] · **D** Wagtail 테스트 문서 `https://docs.wagtail.org/en/stable/advanced_topics/testing.html` [확인]
- C: `TestCase` · `subTest`(Parameterized) · fixtures · 시각 고정이 모두 표준 도구로 가능해 새 의존성 없이 기준을 정할 수 있다.
- D: Wagtail 페이지 트리 생성·`WagtailPageTestCase`·`wagtail.test` 도구가 Factory 설계의 근거다(페이지 트리 데이터는 일반 Django 모델과 다르다).
- 추가 후보(판단 필요): `factory_boy`·`pytest-django`는 선택지이나 의존성이 늘고 8.1 호환 확인이 필요하다 [미확인]. 표준 `unittest`만으로 시작하는 쪽이 이관 변수를 줄인다.

### ③ 실제 테스트 구축 (5단계)
참고: **E** Django `manage.py test` 문서 · **F** Playwright MCP(`https://github.com/microsoft/playwright-mcp`)[미확인] 또는 스킬 `..\optional-skills\tdd` (Playwright MCP는 GitHub 페이지 존재만 [확인], **결정: 사용하지 않고 ☰는 수동 확인** — D-003)
- E: `-Wa` 지원 중단 경고, 테스트 DB 분리, `--parallel` 동작은 공식 문서가 기준이다.
- F(후보): ☰ 모바일 메뉴처럼 **JS 동작은 Django 테스트 클라이언트로 못 본다.** 실제 브라우저로 열어 확인할 도구가 필요하다. 다만 설치·브라우저 다운로드 비용이 있다. 판단: ☰는 Playwright 없이 수동 확인(체크리스트 한 줄)으로 갈지 결정 필요(질문 3).
- `tdd` 공개 스킬은 "테스트 먼저" 철학만 가져오고 머리말은 8절 표준으로 고친다.

### ④ 기능–코드–테스트 매핑 (6단계)
참고: **G** `git diff --name-only` · **H** Django `manage.py test <라벨>` 선별 실행
- 외부 문서·MCP는 필요 없다. 매핑은 우리 파일(`notes/FEATURE_MAP.md`)과 git이 근거다.
- Python `ast`·`grep` 수준으로 import 의존성을 뽑는 자체 검증 도구를 `harness/`에 두는 설계가 노이즈가 적다.

### ⑤ 안전한 이관 — 단계별 수정 (9단계)
참고(필수): **I** Wagtail 업그레이드 절차 `https://docs.wagtail.org/en/stable/releases/upgrading.html` [확인] · **J** Wagtail 릴리스 노트 `https://docs.wagtail.org/en/stable/releases/<X.Y>.html`(예: 8.1은 [확인], 2.16 이후 각 판) · **K** Django 업그레이드 가이드 `https://docs.djangoproject.com/en/6.0/howto/upgrade-version/` [확인]와 릴리스 노트 6.0 `https://docs.djangoproject.com/en/6.0/releases/6.0/` [확인] · 6.1 `https://docs.djangoproject.com/en/6.1/releases/6.1/` [확인]
- I: 지원 표와 단계별 절차(`-Wa` 경고 정리 → 릴리스 노트 → DB 백업 → 핀 변경 → migrate → 테스트)가 있어 단계 설계의 뼈대다.
- J: 각 판의 "Upgrade considerations"에 고칠 것이 적혀 있다. 8.1에는 `ajax_template` 캐시 변경, Python 3.10 제거, v2 API 폐기 예고(우리 API 기능과 직결) 등이 있다. 이 사이트 코드에 걸리는지는 [미확인].
- K: Django 4.0→6.x에서 제거된 API·설정을 알려 준다. 이 프로젝트의 `settings/base.py`·템플릿·`MIDDLEWARE`가 대상이다.

### ⑥ 의존성·보안 (9단계의 일부)
참고: **L** Pillow 릴리스 노트 `https://pillow.readthedocs.io/en/stable/releasenotes/index.html` [확인] (이전 안의 `/releases/index.html`은 404였다) · **M** Python 3.12 What's New `https://docs.python.org/3.12/whatsnew/3.12.html` [확인] · **N** `pip check` · `pip-audit`(PyPA 도구, MCP 아님; PyPI 페이지 [확인], 최신 2.10.1)
- L: 취약점의 절반이 Pillow라서, 이미지 처리(`wagtailimages` · 갤러리·썸네일)가 Pillow 10+에서 달라지는 점을 알아야 한다.
- M: Python 3.12가 제거한 모듈을 2022년 패키지가 쓰면 설치부터 깨진다. `distutils` · `asynchat` · `asyncore` · `imp`는 제거 [확인], `smtpd`도 제거라고 요약에 나왔으나 원문 확인은 못 했다.
- N: 설치 후 충돌과 남은 취약점을 명령 출력으로 확인한다(「확인하지 못한 것은 추측」 원칙에 맞음).
- **이 프로젝트 고유 위험 (이번에 확인한 사실):**
  - `wagtail.contrib.modeladmin`(`settings/base.py:57`): **Wagtail 6.0에서 코어 제거**, 외부 패키지 `wagtail-modeladmin`으로 이동 [확인 — 6.0 노트]. 그 패키지 최신 2.5.0은 `Wagtail>=7.0`, Django 5.2·6.0·6.1 분류, **유지보수 모드** [확인 — PyPI]. → 8.1에서 쓰려면 앱 경로·설치 변경이 필요하다. 8.1 호환은 패키지 설명상 Wagtail 7.0·7.4·8.0만 명시돼 **8.1은 미확인**이다.
  - `wagtailfontawesome`(`requirements/base.txt`): PyPI 최신 **1.2.1(2020-01-20)**, `wagtail>=1.4.0`만 요구하고 Wagtail 분류 없음 [확인 — PyPI JSON]. 5년 넘게 갱신이 없어 8.1에서 동작하는지는 **추측**이고 설치·`manage.py check`로만 확인된다. 교체나 제거 판단이 필요할 수 있다.
  - `django-debug-toolbar<4`: 최신 9.0.0이 Django 5.2·6.0·6.1을 지원 [확인 — PyPI]. 핀(`<4`)을 올려야 한다. 이 프로젝트의 `base.txt`가 `<4`로 묶은 것이 6.0과 충돌하는 원인이다.

### ⑦ 코드 리뷰 설계 (7단계 · 9단계)
참고: **O** 기존 스킬 `module\app\.claude\skills\code-review · review-diff · requesting-code-review` · **P** (선택) 내장 `/code-review`, `/security-review`
- O: 이미 만든 철학을 이 프로젝트 보고 체계로 옮기는 것이 비용이 가장 낮다.
- P: 이관 후 한 번 더 독립 시각으로 보는 용도로 적합하다. 스킬이 아니라 사용자 호출이다.

## MCP 종합 (설치 전 판단용)

| 후보 | 쓸 곳 | 이점 | 비용·위험 | 추천 |
|---|---|---|---|---|
| Context7 (`upstash/context7`) [미확인] | 판 맞춤 라이브러리 문서 조회 | 판별 API 문서를 대화에 바로 가져옴 | 커뮤니티 색인이라 정확성 보증 없음(검색 결과의 면책 문구). **위 공식 URL을 직접 읽는 쪽이 일관적이고 근거가 분명하다** | 보류 |
| Playwright MCP [미확인] | ☰ 메뉴 · 화면 전후 비교 | JS 동작 확인 | 브라우저 설치, 7.8GB RAM에 부담 | 3단계에서 ☰를 수동 확인으로 갈지 정한 뒤 결정 |
| 그 외 (Django MCP 서버 등) | — | — | `django-mcp-server`는 앱에 MCP를 **노출**하는 라이브러리이지 개발 보조 도구가 아님 [미확인] | 불필요 |

→ **결론 한 줄:** 지금은 MCP를 설치하지 않고 공식 문서 URL(I·J·K·L·M)을 `CLAUDE.md`의 참조 항목으로 고정하는 편이 노이즈와 변수가 가장 적다.

## 결정 사항 (2026-12-14, `notes/decisions.md`에도 기록)

1. Django 목표 **6.0** · 2. 올리는 방식 **교안대로 한 번에**(막히면 분할) · 3. ☰ 메뉴 **수동 확인** · 4. URL 검증 **완료**(위 [확인] 표시. 실패했던 두 URL은 바로잡았다).

## 남은 [미확인]

- Context7 · Playwright MCP는 GitHub 저장소 존재만 확인했다(둘 다 이번엔 쓰지 않기로 해 더 볼 필요 없음).
- `wagtail-modeladmin`의 Wagtail 8.1 호환, `wagtailfontawesome`의 8.1 동작, 8.1 노트의 `ajax_template` 변경이 이 사이트에 걸리는지 — 코드·설치로만 확인된다(9단계에서).

## 적용 방법

적용하려면 "위 N·M… 항목을 참조로 적용해"처럼 항목을 골라 지시하면, 선택한 것만 설치하고 `CLAUDE.md`에 URL과 핵심을 매핑한다.
