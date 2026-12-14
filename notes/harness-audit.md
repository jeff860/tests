# 하네스 구멍 점검 (초안) — 찾기만 했다, 고치지 않았다

> 점검 대상: `CLAUDE.md` · `.claude/settings.json` · `.claude/settings.local.json`. 2026-12-14.
> **확인** = 직접 시험하거나 명령으로 봄. **추측** = 규칙을 읽고 판단했을 뿐 시험하지 않음.
> 막을 규칙은 제안일 뿐이다. 적용은 사람이 정하고, `.claude/`는 묻고 고친다.

## 1. 기대값 파일(`tests/expected/`)을 고칠 길이 남았나

| 길 | 상태 | 근거 |
|---|---|---|
| Edit · Write 도구로 쓰기 | **막힘** | 확인 — `tests/expected/_probe.txt` 쓰기가 "denied by your permission settings"로 거부됐고 파일은 생기지 않았다(`settings.json` deny) |
| 셸로 쓰기 (`Set-Content` · `Out-File` · `>` · `cp` · `python -c "open(...)"`) | **열려 있다** | 확인 — deny에 셸 규칙이 없다(`settings.json:29-46`). 실제로 시험하지는 않았다(우회 시도가 되므로). 기본 모드에서는 허용 목록 밖 명령이라 묻는 창이 뜨지만, 사람이 눌러 주는 것에 기댄다 |
| `git restore --source=<옛 커밋> tests/expected` | **열려 있다(위험 낮음)** | 확인 — `git restore*`가 allow다(`settings.json:16-17`). 일부러 깨 보기에 필요해서 열었다 |
| 사후 탐지 | **있다** | 완료 기준 C-4 `git diff --stat <기준점> -- tests`가 비어야 한다(`harness/CONTRACT.md`) |

**막을 규칙(제안)**: `PowerShell(*tests\expected*)` · `Bash(*tests/expected*)`를 deny에 더한다. 단 읽기 명령(`Get-Content`)도 함께 막힌다. 기대값을 읽는 것은 Read 도구로 하게 한다. 완벽하지 않으니 C-4를 최종 방어선으로 둔다.

## 2. 원본 가상환경(`.venv`)을 바꿀 길이 남았나

| 길 | 상태 | 근거 |
|---|---|---|
| `.venv`의 Python으로 `-m pip install` | **막힘** | deny(`settings.local.json:45` deny 블록). 또 `.venv`에는 pip이 없다(`kituv.py pip list` 출력) |
| `.venv`로 `manage.py migrate` | **막힘** | 같은 deny — 실제 DB를 원본 판으로 바꾸는 길 |
| `.venv` 파일을 Edit · Write | **막힘** | `settings.json` deny `.venv/**` |
| 키트의 uv로 설치 (`kituv.py … install -p .venv` · `..\.tools\…\uv`) | **열려 있다(묻는 창)** | 확인 — 이 명령은 allow에 없고 `ask`의 `*install*`에 걸리지만 deny는 아니다. 사람이 승인하면 `.venv`가 바뀐다 |
| `Remove-Item` 외의 삭제(`rmdir` · `del` · `Move-Item`) | **열려 있다** | 확인 — deny는 `Remove-Item*.venv*`와 `rm *.venv*`만이다 |

**막을 규칙(제안)**: `PowerShell(*kituv.py*install*-p .venv*)` deny, `PowerShell(Move-Item*.venv*)` · `PowerShell(rmdir*.venv*)` · `PowerShell(del*.venv*)` deny.

## 3. 실제 DB(`bakerydemodb`)를 바꿀 길이 남았나

| 길 | 상태 | 근거 |
|---|---|---|
| Edit · Write 도구 | **막힘** | `settings.json` deny `bakerydemodb` |
| `.venv`의 `migrate` | **막힘** | 위 2절 |
| `.venv312`의 `migrate` · `update_index` | **묻는다** | `settings.local.json` ask — 의도한 것(업그레이드 단계) |
| 서버 실행·유저 요청이 DB에 쓴다 | **열려 있다** | 확인 — `DATABASES`가 `bakerydemodb`를 가리키고(`settings/base.py:119`) 검색은 `Query.add_hit()`로(`search/views.py:41`), 문의 제출은 제출 기록으로 DB에 쓴다. 서버 실행은 allow에 없어 묻는 창이 뜬다 |
| `manage.py shell` · `loaddata` · `flush` · `load_initial_data` | **열려 있다(묻는 창)** | 확인 — 허용 목록에 없을 뿐 deny가 아니다 |
| 덮어쓰기 `Copy-Item … bakerydemodb -Force` | **열려 있다(의도)** | 백업에서 되돌리는 길이라 사람이 하도록 둔다 |

**막을 규칙(제안)**: `flush` · `loaddata` · `load_initial_data` · `sqlflush` deny, `runserver` · `shell`은 ask에 명시한다. 테스트는 테스트 DB를 쓰므로 영향 없음(`feature-tests` 스킬에 적었다).

## 4. 「됐다」를 무엇으로 확인하나

- `CONTRACT.md` 3절의 명령과 기대 결과(C-1~C-7)로 확인한다. 에이전트의 요약 문장은 근거가 아니다(`CLAUDE.md` 4절).
- **구멍**: 테스트 수 하한이 아직 비어 있다(`CONTRACT.md` 3절 「____개」). 5단계 뒤 사람이 적어야 「테스트를 지워서 통과」를 막는다.
- **구멍**: 기준점 2의 태그 이름이 정해지지 않았다. C-4 명령의 `<기준점 태그>`가 그것이다.

## 5. 커밋에 셋업 파일이 끼지 않나

확인 — `git check-ignore`: `bakerydemodb` · `.venv/` · `.venv312/` · `srcBU/` · `.claude/settings.local.json` 모두 **무시된다**. `.claude/settings.json` · `.claude/skills/` · `CLAUDE.md` · `harness/` · `notes/`는 추적 대상이다. `git add .`을 해도 셋업 파일은 끼지 않는다.
- 주의: `tests/expected/`는 추적 대상이다(기대값은 커밋해야 기준점이 된다). `bakerydemo/static`(59개 파일)은 원본 그대로다.

## 6. 그 밖에 찾은 것

| 항목 | 내용 | 상태 |
|---|---|---|
| 스킬이 가리키는 파일 | `harness/CONTRACT.md`는 이번에 만들었다. `notes/FEATURE_MAP.md`는 아직 없다(6단계) | 확인 |
| 모델 라우팅 | 스킬 4개 `model: inherit`, 공개 스킬 2개는 `model` 생략(=세션 모델). 서브에이전트(`review-diff`의 `agent: Explore`)는 자기 에이전트 정의의 모델을 쓴다 | **추측** — 실제 모델은 호출 시 확인해야 한다 |
| 규칙 중복 | 폴더 규칙이 `CLAUDE.md` 5절 표와 `CONTRACT.md` 4절 표에 둘 다 있다. 하나를 바꾸면 다른 하나도 바꿔야 한다 | 확인 — 사람 판단(CONTRACT를 기준으로 삼고 CLAUDE.md는 가리키게 할지) |
| auto 모드 | 이 세션의 deny 규칙이 자동 판정에도 적용되는 것을 확인했다(세션 알림에 규칙 목록이 보임) | 확인 |

## 처리 결과 (D-012~014)

1~3절의 제안 가운데 셸 `tests/expected` 규칙만 보류하고 나머지는 `.claude/settings.local.json`에 넣었다. 기준점 2 태그는 `tests-baseline`, 폴더 규칙 기준은 `CONTRACT.md` 4절이다.
- 부작용: `.venv*` 패턴의 삭제 deny는 `.venv312`에도 걸린다. `.venv312`를 지우고 다시 만들 때는 사람이 직접 한다.

## (처리 전) 사람이 판단한 것

1. 위 「막을 규칙(제안)」을 `.claude/settings*.json`에 넣을지(1 · 2 · 3절). 추천: **3절의 `flush`·`loaddata` deny와 2절의 `kituv … -p .venv` deny는 넣는다**, 1절 셸 규칙은 읽기까지 막으므로 보류하고 C-4로 지킨다.
2. 기준점 2의 태그 이름 정하기(예: `tests-baseline`).
3. 폴더 규칙 중복을 어떻게 정리할지.
