"""DATA 기능의 테스트 — 기대값은 tests/expected/data.json(원본 출력)에서만 온다."""
from django.test import tag

from .base import FeatureTestCase


class DataTests(FeatureTestCase):
    # 기능: 페이지 수가 유형별로 원본과 같다 · F-DATA-001 · T-DATA-001-FUNC-001
    @tag("F-DATA-001")
    def test_data_001_page_counts(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("data", "T-DATA-001-FUNC-001")

    # 기능: 이미지 수와 사이트가 원본과 같다 · F-DATA-002 · T-DATA-002-FUNC-001
    @tag("F-DATA-002")
    def test_data_002_images_and_site(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("data", "T-DATA-002-FUNC-001")
