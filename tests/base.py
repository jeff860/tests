"""공통 Fixture — 데이터 로드 · 격리 · 미디어 · 시각 고정 · 요청 실행 · 기대값 비교.

테스트 파일은 `FeatureTestCase`를 상속만 한다(notes/TEST_STANDARD.md 2 · 5절).
`harness/extract_expected.py`도 같은 `load_example_data` · `perform`을 써서, 기대값을 뽑는 조건과
테스트가 확인하는 조건이 어긋나지 않게 한다(D-017).
"""
import json
import os
import shutil
import tempfile
from contextlib import ExitStack, contextmanager
from datetime import datetime
from html.parser import HTMLParser
from unittest import mock
from urllib.parse import urlsplit

from django.apps import apps
from django.conf import settings
from django.core.management import call_command
from django.test import Client, TestCase, override_settings

from . import factories
from .compat import Page, Site

FIXTURES_DIR = os.path.join(settings.PROJECT_DIR, "base", "fixtures")
EXPECTED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expected")

# 시각을 정하지 않은 요청은 이 시각으로 고정한다(2026-12-14 월요일 12:00). 영업 상태 문구가 늘 같게 나온다.
DEFAULT_NOW = (2026, 12, 14, 12, 0)


class _TextLines(HTMLParser):
    """<script> · <style>을 뺀 보이는 글을 줄 단위로 모은다."""

    def __init__(self):
        super().__init__()
        self.lines = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if self._skip:
            return
        text = " ".join(data.split())
        if text:
            self.lines.append(text)


def visible_text(response):
    """응답 HTML에서 보이는 글 줄 목록을 돌려준다. HTML 구조가 달라도 글이 같으면 같다."""
    parser = _TextLines()
    parser.feed(response.content.decode("utf-8"))
    return parser.lines


def freeze_now(year, month, day, hour, minute):
    """`LocationPage.is_open()`이 쓰는 `datetime.now()`를 고정한다. `with` 문으로 쓴다."""
    fixed = datetime(year, month, day, hour, minute)

    class _Frozen(datetime):
        @classmethod
        def now(cls, tz=None):
            return fixed

    return mock.patch("bakerydemo.locations.models.datetime", _Frozen)


def _copy_tree(src, dst):
    for root, _dirs, files in os.walk(src):
        target = os.path.join(dst, os.path.relpath(root, src))
        os.makedirs(target, exist_ok=True)
        for name in files:
            shutil.copy2(os.path.join(root, name), os.path.join(target, name))


@contextmanager
def temp_media():
    """MEDIA_ROOT를 임시 폴더로 바꾸고 원본 예제 이미지를 복사해 둔다. 저장소의 media를 건드리지 않는다."""
    path = tempfile.mkdtemp(prefix="bakerydemo-media-")
    try:
        _copy_tree(os.path.join(FIXTURES_DIR, "media"), path)
        with override_settings(MEDIA_ROOT=path):
            yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)


def load_example_data():
    """load_initial_data와 같은 순서: 설치 때 만든 기본 Site · Page를 지우고 예제 데이터를 불러와 색인한다."""
    Site.objects.filter(hostname="localhost").delete()
    Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
    call_command("loaddata", os.path.join(FIXTURES_DIR, "bakerydemo.json"), verbosity=0)
    call_command("update_index", verbosity=0)


# ---------------------------------------------------------------- 요청 실행과 기대값 비교

def _count(app_label, model):
    return apps.get_model(app_label, model).objects.count()


_MEASURES = {
    "form_submissions": lambda: _count("wagtailforms", "FormSubmission"),
}


def _state(name):
    if name == "page_counts":
        counts = {}
        for model in Page.objects.values_list("content_type__model", flat=True):
            counts[model] = counts.get(model, 0) + 1
        return {"total": Page.objects.count(), "by_type": dict(sorted(counts.items()))}
    if name == "image_count":
        return {"images": _count("wagtailimages", "Image")}
    if name == "sites":
        return [
            {"hostname": s.hostname, "port": s.port, "is_default_site": s.is_default_site}
            for s in Site.objects.order_by("id")
        ]
    raise KeyError(name)


def _path(url):
    parts = urlsplit(url)
    return parts.path + (("?" + parts.query) if parts.query else "")


def perform(request):
    """요청 하나를 실행해 비교할 수 있는 응답 요약을 돌려준다.

    요청마다 새 Client(새 방문자)를 쓴다. 앞 요청이 남긴 세션 · 메시지가 다음 요청에 섞이지 않는다.
    request: {"path", "method"="GET", "data", "follow"=False, "frozen"=DEFAULT_NOW, "measure"=[...], "setup"={이름: 인자}} 또는 {"state": 이름}
    setup은 tests/factories.py의 SETUPS 이름이다. 요청 동안만 데이터를 더하고 끝나면 지운다.
    응답: {"status", "redirect", "redirect_chain", "lines" | "json", "effects"}
    """
    if "state" in request:
        return {"state": _state(request["state"])}

    client = Client()
    before = {name: _MEASURES[name]() for name in request.get("measure", [])}
    with ExitStack() as stack:
        for name, kwargs in request.get("setup", {}).items():
            stack.enter_context(factories.SETUPS[name](**kwargs))
        stack.enter_context(freeze_now(*request.get("frozen", DEFAULT_NOW)))
        if request.get("method", "GET") == "POST":
            response = client.post(request["path"], request.get("data", {}))
        else:
            response = client.get(request["path"], follow=request.get("follow", False))

    result = {"status": response.status_code}
    if getattr(response, "redirect_chain", None):
        result["redirect_chain"] = [[_path(url), code] for url, code in response.redirect_chain]
    location = response.get("Location")
    if location:
        result["redirect"] = _path(location)
    content_type = response.get("Content-Type", "")
    if content_type.startswith("application/json"):
        result["json"] = json.loads(response.content)
    elif content_type.startswith("text/html") and response.content:
        result["lines"] = visible_text(response)
    if before:
        result["effects"] = {name: _MEASURES[name]() - before[name] for name in before}
    return result


def load_expected(domain):
    """tests/expected/<도메인>.json을 읽는다. 기대값은 이 파일에서만 온다."""
    with open(os.path.join(EXPECTED_DIR, domain + ".json"), encoding="utf-8") as handle:
        return json.load(handle)


def _is_subsequence(wanted, lines):
    it = iter(lines)
    return all(any(item == line for line in it) for item in wanted)


class FeatureTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(bakerydemo.json)를 한 번 로드하고, 미디어는 임시 폴더를 쓴다."""

    @classmethod
    def setUpClass(cls):
        cls._media = temp_media()
        cls._media.__enter__()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media.__exit__(None, None, None)

    @classmethod
    def setUpTestData(cls):
        load_example_data()

    def check_rows(self, domain, test_id):
        """기대값 파일에서 이 테스트 ID의 행을 모두 실행해 비교한다(Parameterized)."""
        rows = [row for row in load_expected(domain)["rows"] if row["id"] == test_id]
        self.assertTrue(rows, "기대값에 %s 행이 없다" % test_id)
        for row in rows:
            with self.subTest(test_id=test_id, case=row["case"], kind=row["kind"]):
                actual = perform(row["request"])
                self.assert_response(actual, row["response"])

    def assert_response(self, actual, expected):
        for key in ("status", "redirect", "redirect_chain", "json", "state", "effects"):
            if key in expected:
                self.assertEqual(actual.get(key), expected[key], key)
        if "status_line" in expected:  # 영업 상태 문구("currently open/closed")가 든 줄
            self.assertEqual([l for l in actual.get("lines", []) if "currently" in l], expected["status_line"])
        if "lines" in expected:
            self.assertEqual(actual.get("lines"), expected["lines"], "lines")
        if "lines_in_order" in expected:
            self.assertTrue(
                _is_subsequence(expected["lines_in_order"], actual.get("lines", [])),
                "순서대로 보이지 않는다: %s" % expected["lines_in_order"],
            )
