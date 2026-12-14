"""공통 Factory — 예제 데이터(fixture)로는 못 만드는 경계값 · 상태별 데이터를 만드는 함수(notes/TEST_STANDARD.md 3절).

원칙: 기본값을 주고 키워드 인자로 재정의한다. 같은 일을 하는 함수를 새로 만들지 않는다.
`harness/extract_expected.py`도 같은 함수를 써서 기대값을 뽑는 조건과 테스트 조건이 같게 한다.
"""
from contextlib import contextmanager
from datetime import date

from django.utils.text import slugify

from bakerydemo.blog.models import BlogIndexPage, BlogPage

from .compat import Page


def make_blog_post(title, *, parent=None, tags=(), introduction="", date_published=date(2019, 1, 1), **overrides):
    """블로그 글 하나를 예제 데이터의 블로그 목록 아래에 만든다(공개 상태)."""
    parent = parent or BlogIndexPage.objects.get()
    page = BlogPage(
        title=title, slug=slugify(title), introduction=introduction, date_published=date_published, **overrides
    )
    parent.add_child(instance=page)
    for name in tags:
        page.tags.add(name)
    if tags:
        page.save()
    return page


@contextmanager
def search_pagination_posts(count=11):
    """제목에 「Pagination probe」가 든 블로그 글 `count`개를 만들고, 끝나면 지운다.

    예제 데이터의 검색 결과는 최대 8건이라 「쪽당 10건」 경계를 만들 수 없다. 그 경계를 보려고 쓴다.
    """
    ids = [make_blog_post("Pagination probe %02d" % number).id for number in range(count)]
    try:
        yield ids
    finally:
        for page in Page.objects.filter(id__in=ids):
            page.delete()


# perform()의 request["setup"]이 이름으로 부른다: {"setup": {"search_pagination_posts": {"count": 11}}}
SETUPS = {"search_pagination_posts": search_pagination_posts}
