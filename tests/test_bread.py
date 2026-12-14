"""BREAD 기능의 테스트 — 기대값은 tests/expected/bread.json(원본 출력)에서만 온다."""
from django.test import tag

from .base import FeatureTestCase


class BreadTests(FeatureTestCase):
    # 기능: 빵 목록의 이름 · 원산지 · 종류와 순서가 원본과 같다 · F-BREAD-001 · T-BREAD-001-FUNC-001
    @tag("F-BREAD-001")
    def test_bread_001_list_origin_and_type(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("bread", "T-BREAD-001-FUNC-001")

    # 기능: 빵 상세의 이름 · 원산지 · 종류 · 설명이 원본과 같다 · F-BREAD-002 · T-BREAD-002-FUNC-001
    @tag("F-BREAD-002")
    def test_bread_002_detail_pages(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("bread", "T-BREAD-002-FUNC-001")
