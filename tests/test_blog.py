"""BLOG 기능의 테스트 — 기대값은 tests/expected/blog.json(원본 출력)에서만 온다."""
from django.test import tag

from .base import FeatureTestCase


class BlogTests(FeatureTestCase):
    # 기능: 블로그 목록의 글 · 날짜 · 저자와 순서가 원본과 같다 · F-BLOG-001 · T-BLOG-001-FUNC-001
    @tag("F-BLOG-001")
    def test_blog_001_list_order(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("blog", "T-BLOG-001-FUNC-001")

    # 기능: 목록 위에 태그 단추가 순서대로 보인다 · F-BLOG-002 · T-BLOG-002-FUNC-001
    @tag("F-BLOG-002")
    def test_blog_002_tag_buttons(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("blog", "T-BLOG-002-FUNC-001")

    # 기능: 태그를 누르면(경로) 그 태그의 글만 남는다. 쿼리 문자열 tag는 필터가 아니다(⚠) · F-BLOG-003 · T-BLOG-003-FUNC-001
    @tag("F-BLOG-003")
    def test_blog_003_tag_filter(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("blog", "T-BLOG-003-FUNC-001")

    # 기능: 없는 태그는 목록으로 이동한다(⚠ 302) · F-BLOG-004 · T-BLOG-004-FUNC-001
    @tag("F-BLOG-004")
    def test_blog_004_unknown_tag_redirects(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("blog", "T-BLOG-004-FUNC-001")
