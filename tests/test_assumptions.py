"""임시 — notes/TEST_STANDARD.md 8절의 가정 A1~A8을 확인하는 탐색용 테스트.

기준점(tests-baseline) 전에 지운다. 값은 notes/keep.md의 원본 실측이다.
"""
import json

from django.test import tag

from wagtail.images.models import Image

from .base import FeatureTestCase, freeze_now, visible_text
from .compat import Page, Site


class AssumptionTests(FeatureTestCase):
    @tag("ASSUME")
    def test_a1_a3_data_loaded(self):  # A1 발견 · A3 데이터
        self.assertEqual(Page.objects.count(), 31)
        self.assertEqual(Image.objects.count(), 37)
        self.assertEqual(Site.objects.count(), 1)

    @tag("ASSUME")
    def test_a2_a8_pages_open(self):  # A2 호스트 · A8 임시 미디어
        for path in ["/", "/breads/", "/breads/anadama-bread/", "/blog/", "/locations/", "/gallery/",
                     "/contact-us/", "/about/", "/locations/akranes/"]:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    @tag("ASSUME")
    def test_a4_search_bread(self):  # A4 검색 결과와 순서
        lines = visible_text(self.client.get("/search/?q=bread"))
        self.assertIn("Bagel", lines)
        titles = [l for l in lines if l in (
            "Bagel", "Black bread", "Bread and Circuses", "The Great Icelandic Baking Show",
            "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread")]
        self.assertEqual(titles, [
            "Bagel", "Black bread", "Bread and Circuses", "The Great Icelandic Baking Show",
            "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread"])

    @tag("ASSUME")
    def test_a5_open_status_follows_time(self):  # A5 시각 고정 (Akranes: 월 9시~18시, 일 휴무)
        cases = [((2026, 12, 14, 8, 59), "closed"), ((2026, 12, 14, 9, 0), "open"),
                 ((2026, 12, 14, 18, 0), "open"), ((2026, 12, 14, 18, 1), "closed"),
                 ((2026, 12, 13, 12, 0), "closed")]  # 2026-12-14는 월요일
        for when, expected in cases:
            with self.subTest(when=when):
                with freeze_now(*when):
                    lines = visible_text(self.client.get("/locations/akranes/"))
                text = " ".join(lines)
                self.assertEqual("currently open" in text, expected == "open")
                self.assertEqual("currently closed" in text, expected == "closed")

    @tag("ASSUME")
    def test_a7_api(self):  # A7 API 주소 호스트 · limit
        body = json.loads(self.client.get("/api/v2/pages/").content)
        self.assertEqual(body["meta"]["total_count"], 30)
        self.assertEqual(body["items"][0]["meta"]["detail_url"], "http://127.0.0.1:8000/api/v2/pages/60/")
        self.assertEqual(self.client.get("/api/v2/pages/?limit=100").status_code, 400)
        self.assertEqual(json.loads(self.client.get("/api/v2/images/").content)["meta"]["total_count"], 37)

    @tag("ASSUME")
    def test_tag_route(self):  # F-BLOG-003 맛보기
        lines = visible_text(self.client.get("/blog/tags/yeast/"))
        self.assertEqual([l for l in lines if l in ("Tracking Wild Yeast", "Bread and Circuses",
                                                    "The Joy of (Baking) Soda")],
                         ["Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda"])
