"""COMMON 기능의 테스트 — 기대값은 tests/expected/common.json(원본 출력)에서만 온다."""
from django.test import tag

from .base import FeatureTestCase


class CommonTests(FeatureTestCase):
    # 기능: 위 메뉴와 홈 링크로 가는 화면이 모두 열리고 보이는 글이 원본과 같다 · F-COMMON-001 · T-COMMON-001-FUNC-001
    @tag("F-COMMON-001")
    def test_common_001_menu_pages_open(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("common", "T-COMMON-001-FUNC-001")

    # 기능: ☰ 단추 글(Toggle navigation)과 메뉴 항목이 순서대로 보인다(동작은 수동 확인) · F-COMMON-002 · T-COMMON-002-FUNC-001
    @tag("F-COMMON-002")
    def test_common_002_menu_toggle_text_and_items(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("common", "T-COMMON-002-FUNC-001")

    # 기능: 홈에 제목과 빵 · 매장 · 블로그 구역이 원본과 같게 보인다 · F-COMMON-003 · T-COMMON-003-FUNC-001
    @tag("F-COMMON-003")
    def test_common_003_home_sections(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("common", "T-COMMON-003-FUNC-001")

    # 기능: 갤러리에 이미지 제목이 원본과 같게 보인다 · F-COMMON-004 · T-COMMON-004-FUNC-001
    @tag("F-COMMON-004")
    def test_common_004_gallery_titles(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("common", "T-COMMON-004-FUNC-001")

    # 기능: About 화면의 제목과 본문이 원본과 같다 · F-COMMON-005 · T-COMMON-005-FUNC-001
    @tag("F-COMMON-005")
    def test_common_005_about_page(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("common", "T-COMMON-005-FUNC-001")
