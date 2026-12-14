"""원본(.venv, 태그 legacy-start)이 실제로 내는 출력을 tests/expected/<도메인>.json으로 뽑는다(D-017).

실행(저장소 맨 위에서, 원본 가상환경으로):
    .\\.venv\\Scripts\\python.exe harness\\extract_expected.py [--out 폴더]

- 테스트와 같은 `tests.base`의 데이터 로드 · 시각 고정 · 요청 실행을 쓴다. 테스트 DB(메모리)만 쓰고 실제 DB는 건드리지 않는다.
- 요청 입력(경로 · 검색어 · 경계 시각)은 이 파일이 정하고, 기대 응답은 원본이 낸 값을 그대로 적는다. 손으로 고치지 않는다.
- 같은 판 · 같은 데이터면 같은 파일이 나온다(재현성).
"""
import argparse
import json
import os
import platform
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "bakerydemo.settings.dev")

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402
from django.test.runner import DiscoverRunner  # noqa: E402

from tests.base import DEFAULT_NOW, load_example_data, perform, temp_media  # noqa: E402

DAY_DATES = {"MON": 14, "TUES": 15, "WED": 16, "THUR": 17, "FRI": 18, "SAT": 19, "SUN": 20}  # 2026-12
MENU = ["Toggle navigation", "Breads", "Locations", "Blog", "Gallery", "Contact Us", "About"]
CONTACT_OK = {"subject": "Hello", "your_name": "Jeff", "your_email": "a@b.co", "purpose": "Question", "body": "Test"}


class Extractor:
    def __init__(self):
        self.client = Client()
        self.rows = {}

    def add(self, domain, test_id, case, kind, request, note="", only=None):
        response = perform(request)
        if only:  # 응답의 일부만 기대값으로 남긴다
            response = {key: response[key] for key in only if key in response}
        row = {"id": test_id, "case": case, "kind": kind, "request": request, "response": response}
        if note:
            row["note"] = note
        self.rows.setdefault(domain, []).append(row)
        return response

    def links(self, path, pattern):
        """원본 화면의 링크에서 입력(슬러그)을 찾는다. 응답 HTML 원문은 기대값에 넣지 않는다."""
        html = self.client.get(path).content.decode("utf-8")
        found = []
        for match in re.findall(pattern, html):
            if match not in found:
                found.append(match)
        return found


def build(ex):
    # ---- COMMON
    for path in ["/", "/breads/", "/locations/", "/blog/", "/gallery/", "/contact-us/", "/about/"]:
        ex.add("common", "T-COMMON-001-FUNC-001", path, "normal", {"path": path})
    home = perform({"path": "/"})["lines"]
    start = home.index(MENU[0])
    ex.add("common", "T-COMMON-002-FUNC-001", "/", "normal", {"path": "/"}, note="☰ 동작은 수동 확인(D-003). 보이는 메뉴 글의 순서만 지킨다",
           only=["status"])
    ex.rows["common"][-1]["response"]["lines_in_order"] = home[start:start + len(MENU)]
    ex.add("common", "T-COMMON-003-FUNC-001", "/", "normal", {"path": "/"},
           note="⚠ 홈의 블로그 구역 순서가 /blog/ 목록 순서와 다르다")
    ex.add("common", "T-COMMON-004-FUNC-001", "/gallery/", "normal", {"path": "/gallery/"})
    ex.add("common", "T-COMMON-005-FUNC-001", "/about/", "normal", {"path": "/about/"})

    # ---- BLOG
    ex.add("blog", "T-BLOG-001-FUNC-001", "/blog/", "normal", {"path": "/blog/"})
    blog = perform({"path": "/blog/"})["lines"]
    tags = ex.links("/blog/", r'href="/blog/tags/([\w-]+)/?"')
    ex.add("blog", "T-BLOG-002-FUNC-001", "tags", "normal", {"path": "/blog/"}, only=["status"])
    ex.rows["blog"][-1]["response"]["lines_in_order"] = [t for t in blog if t in tags]
    for tag in tags:
        ex.add("blog", "T-BLOG-003-FUNC-001", tag, "normal", {"path": "/blog/tags/%s/" % tag})
    ex.add("blog", "T-BLOG-003-FUNC-001", "?tag=yeast", "abnormal", {"path": "/blog/?tag=yeast"},
           note="⚠ 쿼리 문자열 tag는 필터가 아니다. 전체 목록이 나온다")
    ex.add("blog", "T-BLOG-004-FUNC-001", "nonexistent", "abnormal", {"path": "/blog/tags/nonexistent/"},
           note="⚠ 없는 태그는 302로 목록에 이동한다")
    ex.add("blog", "T-BLOG-004-FUNC-001", "nonexistent 따라가기", "abnormal",
           {"path": "/blog/tags/nonexistent/", "follow": True},
           note="⚠ 이동한 목록에 There are no blog posts tagged with \"nonexistent\" 메시지가 보인다")

    # ---- BREAD
    ex.add("bread", "T-BREAD-001-FUNC-001", "/breads/", "normal", {"path": "/breads/"})
    ex.add("bread", "T-BREAD-001-FUNC-001", "?page=2", "boundary", {"path": "/breads/?page=2"},
           note="⚠ 쪽이 하나뿐이라 ?page=2도 같은 목록이 나온다")
    for slug in ex.links("/breads/", r'href="/breads/([\w-]+)/"'):
        ex.add("bread", "T-BREAD-002-FUNC-001", slug, "normal", {"path": "/breads/%s/" % slug})

    # ---- LOCATION
    ex.add("location", "T-LOCATION-001-FUNC-001", "/locations/", "normal", {"path": "/locations/"},
           note="⚠ 제목과 슬러그가 어긋난다(Hof=new-york · Vik=london · Selfoss=wellington)")
    slugs = ex.links("/locations/", r'href="/locations/([\w-]+)/"')
    for slug in slugs:
        ex.add("location", "T-LOCATION-002-FUNC-001", slug, "normal", {"path": "/locations/%s/" % slug})
    # 영업 상태 문구: 시간표에서 경계 시각을 뽑아 시각을 고정해 요청한다(🕒)
    from bakerydemo.locations.models import LocationPage

    picks = [("akranes", ["MON", "WED", "THUR", "SAT", "SUN"]), ("london", ["TUES", "WED", "FRI"])]
    for slug, days in picks:
        page = LocationPage.objects.get(slug=slug)
        hours = {h.day: h for h in page.hours_of_operation.all()}
        for day in days:
            hour = hours.get(day)
            date = DAY_DATES[day]
            cases = []
            if hour is not None and hour.opening_time and hour.closing_time:
                o, c = hour.opening_time, hour.closing_time
                cases = [("시작 1분 전", o.hour, o.minute - 1), ("시작 정각", o.hour, o.minute),
                         ("끝 정각", c.hour, c.minute), ("끝 1분 뒤", c.hour, c.minute + 1)]
            else:
                cases = [("휴무일 낮", 12, 0)]
            for label, h, m in cases:
                if m < 0:
                    h, m = h - 1, 59
                if m > 59:
                    h, m = h + 1, 0
                request = {"path": "/locations/%s/" % slug, "frozen": [2026, 12, date, h, m]}
                kind = "boundary" if len(cases) > 1 else "abnormal"
                ex.add("location", "T-LOCATION-003-FUNC-001", "%s %s %s %02d:%02d" % (slug, day, label, h, m), kind,
                       request, only=["status"])
                # 문구만 남긴다: 영업 상태 줄
                lines = perform(request)["lines"]
                ex.rows["location"][-1]["response"]["status_line"] = [l for l in lines if "currently" in l]

    # ---- SEARCH
    for query in ["bread", "baking", "yeast", "bagel", "reykjavik", "cake", "tiramisu", "a"]:
        ex.add("search", "T-SEARCH-001-FUNC-001", query, "normal", {"path": "/search/?q=%s" % query})
    ex.add("search", "T-SEARCH-001-FUNC-001", "bread page=2", "boundary", {"path": "/search/?q=bread&page=2"})
    ex.add("search", "T-SEARCH-001-FUNC-001", "bread page=abc", "abnormal", {"path": "/search/?q=bread&page=abc"})
    # 쪽당 10건 경계: 예제 데이터는 최대 8건이라 Factory로 글을 더한다(요청 동안만)
    for count, page in [(10, 1), (11, 1), (11, 2), (11, 3)]:
        ex.add("search", "T-SEARCH-001-FUNC-001", "pagination 글 %d개 page=%d" % (count, page),
               "boundary" if count == 11 or page == 1 else "abnormal",
               {"path": "/search/?q=pagination&page=%d" % page,
                "setup": {"search_pagination_posts": {"count": count}}})
    ex.add("search", "T-SEARCH-002-FUNC-001", "zzzz", "abnormal", {"path": "/search/?q=zzzzqqq"})
    ex.add("search", "T-SEARCH-003-FUNC-001", "빈 검색어", "missing", {"path": "/search/"})
    ex.add("search", "T-SEARCH-003-FUNC-001", "q=", "missing", {"path": "/search/?q="})

    # ---- CONTACT
    ex.add("contact", "T-CONTACT-001-FUNC-001", "/contact-us/", "normal", {"path": "/contact-us/"})
    for purpose in ["Comment", "Question", "Feedback"]:
        data = dict(CONTACT_OK, purpose=purpose)
        ex.add("contact", "T-CONTACT-002-FUNC-001", purpose, "normal",
               {"path": "/contact-us/", "method": "POST", "data": data, "measure": ["form_submissions"]})
    for field in ["subject", "your_name", "your_email", "purpose", "body"]:
        data = {k: v for k, v in CONTACT_OK.items() if k != field}
        ex.add("contact", "T-CONTACT-003-FUNC-001", "%s 누락" % field, "missing",
               {"path": "/contact-us/", "method": "POST", "data": data, "measure": ["form_submissions"]})
    ex.add("contact", "T-CONTACT-003-FUNC-001", "이메일 형식", "abnormal",
           {"path": "/contact-us/", "method": "POST", "data": dict(CONTACT_OK, your_email="not-an-email"),
            "measure": ["form_submissions"]})

    # ---- API
    ex.add("api", "T-API-001-FUNC-001", "pages", "normal", {"path": "/api/v2/pages/"})
    ex.add("api", "T-API-001-FUNC-001", "pages offset=20", "boundary", {"path": "/api/v2/pages/?offset=20"})
    ex.add("api", "T-API-001-FUNC-001", "type=blog.BlogPage", "normal", {"path": "/api/v2/pages/?type=blog.BlogPage"})
    ex.add("api", "T-API-001-FUNC-001", "type=LocationPage fields", "normal",
           {"path": "/api/v2/pages/?type=locations.LocationPage&fields=title,slug"})
    for limit in [20, 21, 100]:
        ex.add("api", "T-API-002-FUNC-001", "limit=%d" % limit, "boundary", {"path": "/api/v2/pages/?limit=%d" % limit})
    ex.add("api", "T-API-003-FUNC-001", "images", "normal", {"path": "/api/v2/images/"})
    ex.add("api", "T-API-004-FUNC-001", "page 60 상세", "normal", {"path": "/api/v2/pages/60/"},
           note="⚠ 주소의 호스트는 DB의 Site(127.0.0.1:8000)다. 요청 호스트와 무관")
    ex.add("api", "T-API-004-FUNC-001", "image 8 상세", "normal", {"path": "/api/v2/images/8/"})

    # ---- DATA
    ex.add("data", "T-DATA-001-FUNC-001", "page_counts", "normal", {"state": "page_counts"})
    ex.add("data", "T-DATA-002-FUNC-001", "image_count", "normal", {"state": "image_count"})
    ex.add("data", "T-DATA-002-FUNC-001", "sites", "normal", {"state": "sites"})


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", default=os.path.join(ROOT, "tests", "expected"))
    args = parser.parse_args()

    import wagtail

    runner = DiscoverRunner(verbosity=0, interactive=False)
    runner.setup_test_environment()
    old = runner.setup_databases()
    try:
        with temp_media():
            load_example_data()
            ex = Extractor()
            build(ex)
    finally:
        runner.teardown_databases(old)
        runner.teardown_test_environment()

    meta = {
        "source": "원본(.venv, 태그 legacy-start)이 실제로 낸 출력",
        "python": platform.python_version(), "django": django.get_version(), "wagtail": wagtail.__version__,
        "now": list(DEFAULT_NOW),
    }
    os.makedirs(args.out, exist_ok=True)
    for domain, rows in ex.rows.items():
        path = os.path.join(args.out, domain + ".json")
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            json.dump({"meta": meta, "rows": rows}, handle, ensure_ascii=False, indent=1)
            handle.write("\n")
        print("%-9s %3d행 → %s" % (domain, len(rows), path))


if __name__ == "__main__":
    main()
