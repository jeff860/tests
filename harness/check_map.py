"""기능–코드–테스트 매핑 검사기 (CLAUDE.md 7절, 6단계).

실행: .venv\\Scripts\\python.exe harness\\check_map.py   (저장소 맨 위에서, 표준 라이브러리만 쓴다)

검사 (하나라도 어기면 종료 코드 1):
  1. 형식   기능 ID  F-{DOMAIN}-{NNN},  테스트 ID  T-{DOMAIN}-{NNN}-{TYPE}-{NNN}  (DOMAIN · TYPE은 승인 목록)
  2. 중복   notes/keep.md의 기능 ID 중복, FEATURE_MAP의 (기능, 테스트) 쌍 중복, 테스트 파일의 테스트 ID 중복
  3. 누락   keep.md의 기능이 매핑에 없다 / 테스트가 하나도 없다
  4. 끊김   매핑의 기능이 keep.md에 없다, 매핑의 테스트 ID나 함수가 tests/에 없다, 코드 열의 파일이 없다
  5. 일치   테스트 함수 위의 @tag("F-…")와 매핑의 기능이 같다, 테스트 ID의 도메인 · 번호가 기능과 같다
"""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOMAINS = {"COMMON", "BLOG", "BREAD", "LOCATION", "SEARCH", "CONTACT", "API", "DATA"}
TYPES = {"FUNC", "INT", "REG", "PERF"}
F_RE = re.compile(r"^F-([A-Z]+)-(\d{3})$")
T_RE = re.compile(r"^T-([A-Z]+)-(\d{3})-([A-Z]+)-(\d{3})$")

sys.stdout.reconfigure(encoding="utf-8")
problems = []


def bad(kind, text):
    problems.append("[%s] %s" % (kind, text))


def check_feature_id(value, where):
    m = F_RE.match(value)
    if not m or m.group(1) not in DOMAINS:
        bad("형식", "%s: 기능 ID `%s`" % (where, value))
        return None
    return m


def check_test_id(value, where):
    m = T_RE.match(value)
    if not m or m.group(1) not in DOMAINS or m.group(3) not in TYPES:
        bad("형식", "%s: 테스트 ID `%s`" % (where, value))
        return None
    return m


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


# 1) keep.md의 기능 ID — 표의 첫 칸이나 제목에 `F-…`로 쓰인 것
keep_ids = []
for line in read("notes/keep.md").splitlines():
    m = re.match(r"^- \*\*(F-[A-Z]+-\d+)\*\*", line)
    if m:
        keep_ids.append(m.group(1))
for fid in keep_ids:
    check_feature_id(fid, "notes/keep.md")
for fid in sorted({i for i in keep_ids if keep_ids.count(i) > 1}):
    bad("중복", "notes/keep.md: %s가 두 번 이상" % fid)

# 2) tests/ — 테스트 함수의 (T-ID 주석, @tag F-ID)
tests = {}  # T-ID -> (F-ID들, "파일::함수")
for path in sorted((ROOT / "tests").glob("test_*.py")):
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines()
    for node in ast.walk(ast.parse(source)):
        if not (isinstance(node, ast.FunctionDef) and node.name.startswith("test_")):
            continue
        where = "tests/%s::%s" % (path.name, node.name)
        tags = [a.value for d in node.decorator_list if isinstance(d, ast.Call) and getattr(d.func, "id", "") == "tag"
                for a in d.args if isinstance(a, ast.Constant)]
        first = min([d.lineno for d in node.decorator_list] + [node.lineno])
        above = []  # 데코레이터 바로 위에 이어진 주석 줄만 본다(앞 테스트의 주석을 읽지 않게)
        k = first - 2
        while k >= 0 and lines[k].lstrip().startswith("#"):
            above.append(lines[k])
            k -= 1
        nearby = "\n".join(above)
        tids = re.findall(r"T-[A-Z]+-\d+-[A-Z]+-\d+", nearby)
        if len(tids) != 1:
            bad("끊김", "%s: 위 주석에 테스트 ID가 정확히 하나여야 한다(%d개)" % (where, len(tids)))
            continue
        check_test_id(tids[0], where)
        for t in tags:
            check_feature_id(t, where)
        if tids[0] in tests:
            bad("중복", "%s: 테스트 ID %s가 %s에도 있다" % (where, tids[0], tests[tids[0]][1]))
        tests[tids[0]] = (tags, where)

# 3) FEATURE_MAP의 1절 표
rows = []
for line in read("notes/FEATURE_MAP.md").splitlines():
    m = re.match(r"^\|\s*(F-\S+)\s*\|(.*)\|\s*(T-\S+)\s*\|\s*`([^`]+)`\s*\|\s*$", line)
    if m:
        rows.append((m.group(1), m.group(2), m.group(3), m.group(4)))
seen = set()
mapped_features = set()
for fid, middle, tid, func in rows:
    fm = check_feature_id(fid, "FEATURE_MAP")
    tm = check_test_id(tid, "FEATURE_MAP")
    if (fid, tid) in seen:
        bad("중복", "FEATURE_MAP: (%s, %s) 행이 두 번" % (fid, tid))
    seen.add((fid, tid))
    mapped_features.add(fid)
    if fid not in keep_ids:
        bad("끊김", "FEATURE_MAP: %s가 notes/keep.md에 없다" % fid)
    if fm and tm and (fm.group(1), fm.group(2)) != (tm.group(1), tm.group(2)):
        bad("일치", "FEATURE_MAP: %s ↔ %s 도메인 · 번호가 다르다(다대다면 같은 도메인 번호로 맞추거나 사람이 승인)" % (fid, tid))
    if tid not in tests:
        bad("끊김", "FEATURE_MAP: %s가 tests/에 없다" % tid)
    else:
        tags, where = tests[tid]
        if fid not in tags:
            bad("일치", "FEATURE_MAP: %s 테스트(%s)의 @tag에 %s가 없다(%s)" % (tid, where, fid, tags))
        if where != func:
            bad("끊김", "FEATURE_MAP: %s의 함수가 `%s`인데 tests/에는 `%s`" % (tid, func, where))
    for ref in re.findall(r"`([^`]+)`", middle.rsplit("|", 1)[-1]):  # 코드 열(마지막 칸)만
        file_part = re.sub(r":\d+$", "", ref)
        if not (ROOT / file_part).exists():
            bad("끊김", "FEATURE_MAP: %s의 코드 `%s`가 없다" % (fid, ref))

# 4) 누락 — keep.md의 기능이 매핑에 없다, 테스트에 걸린 T-ID가 매핑에 없다
for fid in keep_ids:
    if fid not in mapped_features:
        bad("누락", "FEATURE_MAP: %s에 행이 없다" % fid)
for tid, (_, where) in tests.items():
    if not any(t == tid for _, _, t, _ in rows):
        bad("누락", "FEATURE_MAP: %s(%s)에 행이 없다" % (tid, where))

print("기능 %d · 매핑 행 %d · 테스트 %d" % (len(set(keep_ids)), len(rows), len(tests)))
if problems:
    print("\n".join(problems))
    print("실패: %d건" % len(problems))
    sys.exit(1)
print("OK")
