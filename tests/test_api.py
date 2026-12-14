"""API 기능의 테스트 — 기대값은 tests/expected/api.json(원본 출력)에서만 온다."""
from django.test import tag

from .base import FeatureTestCase


class ApiTests(FeatureTestCase):
    # 기능: 페이지 API의 총 수 · 항목 이름과 값 · 쪽 나누기 · 유형 필터가 원본과 같다 · F-API-001 · T-API-001-FUNC-001
    @tag("F-API-001")
    def test_api_001_pages_list(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("api", "T-API-001-FUNC-001")

    # 기능: limit 20은 되고 21 이상은 400이다 · F-API-002 · T-API-002-FUNC-001
    @tag("F-API-002")
    def test_api_002_limit_boundary(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("api", "T-API-002-FUNC-001")

    # 기능: 이미지 API의 총 수 · 항목이 원본과 같다 · F-API-003 · T-API-003-FUNC-001
    @tag("F-API-003")
    def test_api_003_images_list(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("api", "T-API-003-FUNC-001")

    # 기능: API 주소의 호스트가 DB의 사이트(127.0.0.1:8000)다 · F-API-004 · T-API-004-FUNC-001
    @tag("F-API-004")
    def test_api_004_urls_use_site_host(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("api", "T-API-004-FUNC-001")
