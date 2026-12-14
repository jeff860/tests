"""공통 Fixture — 데이터 로드 · 격리 · 미디어 · 시각 고정 · 화면 글자 뽑기.

테스트 파일은 `FeatureTestCase`를 상속만 한다(notes/TEST_STANDARD.md 2절).
"""
import os
import shutil
import tempfile
from datetime import datetime
from html.parser import HTMLParser
from unittest import mock

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

from .compat import Page, Site

FIXTURES_DIR = os.path.join(settings.PROJECT_DIR, "base", "fixtures")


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


class FeatureTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(bakerydemo.json)를 한 번 로드하고, 미디어는 임시 폴더를 쓴다."""

    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix="bakerydemo-media-")
        _copy_tree(os.path.join(FIXTURES_DIR, "media"), cls._media_dir)
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        # load_initial_data와 같은 순서: Wagtail이 설치할 때 만든 기본 Site · Page를 지우고 불러온다.
        Site.objects.filter(hostname="localhost").delete()
        Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
        call_command("loaddata", os.path.join(FIXTURES_DIR, "bakerydemo.json"), verbosity=0)
        call_command("update_index", verbosity=0)
