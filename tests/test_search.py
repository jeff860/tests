"""SEARCH 기능의 테스트 — 기대값은 tests/expected/search.json(원본 출력)에서만 온다."""
from django.test import tag

from .base import FeatureTestCase


class SearchTests(FeatureTestCase):
    # 기능: 검색 결과의 제목 · 종류 · 순서와 쪽(쪽당 10건)이 원본과 같다 · F-SEARCH-001 · T-SEARCH-001-FUNC-001
    @tag("F-SEARCH-001")
    def test_search_001_results_and_pages(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("search", "T-SEARCH-001-FUNC-001")

    # 기능: 맞는 것이 없으면 No results found가 나온다 · F-SEARCH-002 · T-SEARCH-002-FUNC-001
    @tag("F-SEARCH-002")
    def test_search_002_no_results(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("search", "T-SEARCH-002-FUNC-001")

    # 기능: 빈 검색어는 결과 없이 열린다 · F-SEARCH-003 · T-SEARCH-003-FUNC-001
    @tag("F-SEARCH-003")
    def test_search_003_empty_query(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("search", "T-SEARCH-003-FUNC-001")
