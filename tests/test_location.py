"""LOCATION 기능의 테스트 — 기대값은 tests/expected/location.json(원본 출력)에서만 온다."""
from django.test import tag

from .base import FeatureTestCase


class LocationTests(FeatureTestCase):
    # 기능: 매장 목록의 이름 · 주소와 순서가 원본과 같다(⚠ 제목과 슬러그가 어긋난다) · F-LOCATION-001 · T-LOCATION-001-FUNC-001
    @tag("F-LOCATION-001")
    def test_location_001_list_titles_and_addresses(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("location", "T-LOCATION-001-FUNC-001")

    # 기능: 매장 상세의 요일별 영업시간이 원본과 같다 · F-LOCATION-002 · T-LOCATION-002-FUNC-001
    @tag("F-LOCATION-002")
    def test_location_002_detail_hours(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("location", "T-LOCATION-002-FUNC-001")

    # 기능: 시각에 따라 영업 상태 문구가 원본과 같다(⚠ 화 · 목은 늘 closed) · F-LOCATION-003 · T-LOCATION-003-FUNC-001
    @tag("F-LOCATION-003")
    def test_location_003_open_status_follows_time(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("location", "T-LOCATION-003-FUNC-001")
