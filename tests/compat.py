"""판마다 이름이 바뀌는 import를 한 곳에서 처리한다(notes/TEST_STANDARD.md 0절 3번).

같은 테스트 파일이 Wagtail 2.16(`wagtail.core.models`)과 8.1(`wagtail.models`)에서 모두 돌도록,
다른 테스트 파일은 Wagtail 모듈을 직접 import하지 않고 이 파일에서 가져간다.
"""

try:
    from wagtail.models import Page, Site  # noqa: F401  Wagtail 3.0 이후
except ImportError:  # pragma: no cover - 판에 따라 한쪽만 실행된다
    from wagtail.core.models import Page, Site  # noqa: F401  Wagtail 2.16
