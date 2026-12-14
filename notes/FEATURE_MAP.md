# 기능 ↔ 코드 ↔ 테스트 매핑 (6단계 초안)

> 초안. 사람이 읽고 보완해야 확정한다. 기능 ID는 `notes/keep.md`, 테스트 ID는 `tests/test_*.py` 주석의 `T-…`가 원천이고, 이 표는 둘을 잇는다.
> 이 표의 형식 · 중복 · 누락 · 끊어진 참조는 `harness/check_map.py`가 검사한다(`.venv\Scripts\python.exe harness\check_map.py`).
> 코드 열은 `파일:줄`이다. 줄은 2022 원본(`legacy-start`) 기준이고, 업그레이드 뒤에는 검사기가 **파일 존재만** 본다(줄은 사람이 갱신).
> 한 기능이 여러 테스트에, 한 테스트가 여러 기능에 걸리면 행을 나눠 적는다(다대다).
> 영향 범위 선별 실행: `manage.py test --tag F-BLOG-003` (테스트마다 `@tag("F-…")`).

## 1. 기능 → 코드 → 테스트

| 기능 ID | 기능 | 코드 | 테스트 ID | 테스트 함수 |
|---|---|---|---|---|
| F-COMMON-001 | 위 메뉴 · 홈 링크로 화면이 열린다 | `bakerydemo/base/templatetags/navigation_tags.py:41` · `bakerydemo/templates/includes/header.html` · `bakerydemo/templates/tags/top_menu.html` | T-COMMON-001-FUNC-001 | `tests/test_common.py::test_common_001_menu_pages_open` |
| F-COMMON-002 | ☰ 단추와 메뉴 항목 글(동작은 수동 확인) | `bakerydemo/templates/includes/header.html:9` · `bakerydemo/static/js/bootstrap.min.js` · `bakerydemo/static/js/jquery-1.12.4.min.js` | T-COMMON-002-FUNC-001 | `tests/test_common.py::test_common_002_menu_toggle_text_and_items` |
| F-COMMON-003 | 홈의 빵 · 매장 · 블로그 구역 | `bakerydemo/base/models.py:134` · `bakerydemo/templates/base/home_page.html:43` | T-COMMON-003-FUNC-001 | `tests/test_common.py::test_common_003_home_sections` |
| F-COMMON-004 | 갤러리 이미지 제목 | `bakerydemo/base/models.py:286` · `bakerydemo/templates/base/gallery_page.html` | T-COMMON-004-FUNC-001 | `tests/test_common.py::test_common_004_gallery_titles` |
| F-COMMON-005 | About 화면 | `bakerydemo/base/models.py:106` · `bakerydemo/templates/base/standard_page.html` | T-COMMON-005-FUNC-001 | `tests/test_common.py::test_common_005_about_page` |
| F-BLOG-001 | 블로그 목록 · 날짜순 | `bakerydemo/blog/models.py:170` · `bakerydemo/templates/blog/blog_index_page.html` | T-BLOG-001-FUNC-001 | `tests/test_blog.py::test_blog_001_list_order` |
| F-BLOG-002 | 태그 단추 | `bakerydemo/blog/models.py:213` · `bakerydemo/templates/blog/blog_index_page.html` | T-BLOG-002-FUNC-001 | `tests/test_blog.py::test_blog_002_tag_buttons` |
| F-BLOG-003 | 태그별 글(경로) | `bakerydemo/blog/models.py:183` · `bakerydemo/blog/models.py:206` | T-BLOG-003-FUNC-001 | `tests/test_blog.py::test_blog_003_tag_filter` |
| F-BLOG-004 | 없는 태그 → 목록 이동 | `bakerydemo/blog/models.py:185` | T-BLOG-004-FUNC-001 | `tests/test_blog.py::test_blog_004_unknown_tag_redirects` |
| F-BREAD-001 | 빵 목록 | `bakerydemo/breads/models.py:150` · `bakerydemo/templates/breads/breads_index_page.html` | T-BREAD-001-FUNC-001 | `tests/test_bread.py::test_bread_001_list_origin_and_type` |
| F-BREAD-002 | 빵 상세 | `bakerydemo/breads/models.py:86` · `bakerydemo/templates/breads/bread_page.html:32` | T-BREAD-002-FUNC-001 | `tests/test_bread.py::test_bread_002_detail_pages` |
| F-LOCATION-001 | 매장 목록 | `bakerydemo/locations/models.py:86` · `bakerydemo/templates/locations/locations_index_page.html` | T-LOCATION-001-FUNC-001 | `tests/test_location.py::test_location_001_list_titles_and_addresses` |
| F-LOCATION-002 | 매장 상세 · 요일별 영업시간 | `bakerydemo/locations/models.py:127` · `bakerydemo/templates/locations/location_page.html` | T-LOCATION-002-FUNC-001 | `tests/test_location.py::test_location_002_detail_hours` |
| F-LOCATION-003 | 영업 중 / 종료 문구 | `bakerydemo/locations/models.py:185` | T-LOCATION-003-FUNC-001 | `tests/test_location.py::test_location_003_open_status_follows_time` |
| F-SEARCH-001 | 검색 결과 · 쪽 나누기 | `bakerydemo/search/views.py:13` · `bakerydemo/templates/search/search_results.html` | T-SEARCH-001-FUNC-001 | `tests/test_search.py::test_search_001_results_and_pages` |
| F-SEARCH-002 | 결과 없음 | `bakerydemo/search/views.py:43` · `bakerydemo/templates/search/search_results.html` | T-SEARCH-002-FUNC-001 | `tests/test_search.py::test_search_002_no_results` |
| F-SEARCH-003 | 빈 검색어 | `bakerydemo/search/views.py:15` · `bakerydemo/templates/search/search_results.html` | T-SEARCH-003-FUNC-001 | `tests/test_search.py::test_search_003_empty_query` |
| F-CONTACT-001 | 문의 화면 항목 | `bakerydemo/base/models.py:330` · `bakerydemo/templates/base/form_page.html` | T-CONTACT-001-FUNC-001 | `tests/test_contact.py::test_contact_001_form_fields` |
| F-CONTACT-002 | 문의 보내기 → 감사 화면 · 기록 +1 | `bakerydemo/base/models.py:342` · `bakerydemo/templates/base/form_page_landing.html:10` | T-CONTACT-002-FUNC-001 | `tests/test_contact.py::test_contact_002_submit_shows_thanks` |
| F-CONTACT-003 | 잘못된 입력 → 폼 다시 · 기록 그대로 | `bakerydemo/base/models.py:342` · `bakerydemo/templates/base/form_page.html` | T-CONTACT-003-FUNC-001 | `tests/test_contact.py::test_contact_003_invalid_submit_shows_form` |
| F-API-001 | 페이지 API 목록 · 필터 | `bakerydemo/api.py:13` · `bakerydemo/urls.py:23` | T-API-001-FUNC-001 | `tests/test_api.py::test_api_001_pages_list` |
| F-API-002 | `limit` 최대 20 | `bakerydemo/api.py:13` · `bakerydemo/settings/base.py` | T-API-002-FUNC-001 | `tests/test_api.py::test_api_002_limit_boundary` |
| F-API-003 | 이미지 API | `bakerydemo/api.py:14` | T-API-003-FUNC-001 | `tests/test_api.py::test_api_003_images_list` |
| F-API-004 | API 주소가 DB 사이트 호스트 | `bakerydemo/api.py:13` · `bakerydemo/base/fixtures/bakerydemo.json` | T-API-004-FUNC-001 | `tests/test_api.py::test_api_004_urls_use_site_host` |
| F-DATA-001 | 유형별 페이지 수 | `bakerydemo/base/fixtures/bakerydemo.json` · `bakerydemo/base/management/commands/load_initial_data.py` | T-DATA-001-FUNC-001 | `tests/test_data.py::test_data_001_page_counts` |
| F-DATA-002 | 이미지 수 · 사이트 | `bakerydemo/base/fixtures/bakerydemo.json` · `bakerydemo/base/management/commands/load_initial_data.py` | T-DATA-002-FUNC-001 | `tests/test_data.py::test_data_002_images_and_site` |

## 2. 기능 위험(gap.md)과 연결된 곳

`notes/gap.md`의 코드 위험이 어느 기능을 깨뜨릴 수 있는지의 연결은 9단계 ROADMAP에서 이 표를 근거로 쓴다. 이 표에서 코드 열의 파일이 업그레이드로 바뀌면 그 행의 테스트를 먼저 돌린다.

## 3. 알려진 빈틈

| 구분 | 내용 | 근거 |
|---|---|---|
| 메뉴 필터 | `navigation_tags.py:42`의 `in_menu()`를 빼도 테스트가 통과한다. 예제 데이터에는 메뉴에 안 들어가는 최상위 쪽이 없다 | 5단계 일부러 깨 보기 M9 |
| ☰ 동작 | 단추를 눌러 메뉴가 펼쳐지는 JS 동작은 테스트가 보지 않는다(D-003 수동 확인) | `notes/decisions.md` D-003 |
