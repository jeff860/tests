"""CONTACT 기능의 테스트 — 기대값은 tests/expected/contact.json(원본 출력)에서만 온다."""
from django.test import tag

from .base import FeatureTestCase


class ContactTests(FeatureTestCase):
    # 기능: 문의 화면의 항목이 원본과 같다 · F-CONTACT-001 · T-CONTACT-001-FUNC-001
    @tag("F-CONTACT-001")
    def test_contact_001_form_fields(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("contact", "T-CONTACT-001-FUNC-001")

    # 기능: 문의를 보내면 감사 화면이 뜨고 제출 기록이 하나 늘어난다 · F-CONTACT-002 · T-CONTACT-002-FUNC-001
    @tag("F-CONTACT-002")
    def test_contact_002_submit_shows_thanks(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("contact", "T-CONTACT-002-FUNC-001")

    # 기능: 필수 항목을 비우거나 이메일이 틀리면 폼이 다시 나오고 기록이 늘지 않는다 · F-CONTACT-003 · T-CONTACT-003-FUNC-001
    @tag("F-CONTACT-003")
    def test_contact_003_invalid_submit_shows_form(self):
        # Given: 원본 예제 데이터 · When: 표의 요청을 실행한다 · Then: 보이는 결과가 기대값과 같다
        self.check_rows("contact", "T-CONTACT-003-FUNC-001")
