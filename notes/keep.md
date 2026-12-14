# 지킬 기능 체크리스트 (초안 — 사람이 화면에서 확인하고 보완)

> 기준: 2022년 원본(`legacy-start` + `.venv`, 서버 8040)이 **실제로 낸 출력**. 2026-12-14에 에이전트가 `curl`로 받아 확인했다(**확인** 열). 사람은 브라우저로 한 줄씩 확인해 실제 그런 줄만 남긴다.
> 형식: `F-{DOMAIN}-{NNN}` · 한 줄 = 「유저가 하는 일 → 보이는 결과」 · 줄 아래 `입력 → 정답`이 4부에서 테스트 데이터가 된다.
> 표시: ⚠ = 원본의 이상한 동작(지키고 표시만 한다) · 🕒 = 시각에 따라 바뀜(테스트에서 시각 고정) · ✍ = 실행 확인 못 하고 코드로만 본 것(추측).
> `request.md`의 여덟 줄은 아래 F-COMMON-001·002 / F-BLOG / F-BREAD / F-LOCATION / F-SEARCH / F-CONTACT / F-API / F-DATA에 모두 들어 있다.

## COMMON — 메뉴 · 홈 · 갤러리

- **F-COMMON-001** 위 메뉴(Breads · Locations · Blog · Gallery · Contact Us · About)와 홈 링크로 각 화면에 간다 → 화면이 열리고 제목이 맞다 (확인: `/` `/breads/` `/locations/` `/blog/` `/gallery/` `/contact-us/` 모두 200)
  - `/ → 200` · `/breads/ → 200` · `/locations/ → 200` · `/blog/ → 200` · `/gallery/ → 200` · `/contact-us/ → 200`
  - 메뉴의 「About」은 `/about/`(StandardPage, live)로 간다 (확인: 홈 HTML의 링크 + DB). `/about/` 열림은 테스트 때 확인한다.
- **F-COMMON-002** 좁은 창에서 ☰ 단추를 누른다 → 메뉴가 펼쳐진다 — **수동 확인**(D-003). 근거: `templates/includes/header.html:8` `data-toggle="collapse"`, 동작은 `static/js/jquery-1.12.4.min.js` + `bootstrap.min.js`.
  - 테스트로는 「단추와 `#main-navigation`이 HTML에 있다」까지만 지킨다(✍ 동작 자체는 사람이 본다).
- **F-COMMON-003** 홈을 연다 → 제목 `Welcome to the Wagtail Bakery!`, 「Our most excellent bread」, 빵 · 매장 · 블로그 구역이 보인다 (확인)
  - 빵 구역: Anadama · Anpan · Appam · Arepa (이 순서)
  - 매장 구역: Hof · Reykjavik · Vik
  - 블로그 구역: Tracking Wild Yeast · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread · Desserts with Benefits
  - ⚠ 홈 블로그 구역의 순서가 `/blog/` 목록 순서와 다르다 (확인).
- **F-COMMON-004** 갤러리를 연다 → 이미지 제목이 보인다 (확인): Breads 1~6 · Yeast · Bedouins · Ølandshvedebrød · Soda Bread · Sandwich Bread
- **F-COMMON-005** 메뉴의 About(`/about/`)을 연다 → 제목 `About`, 부제 `Welcome to the Wagtail Demo Site!`, Wagtail 장점 목록과 두 학습 경로(소스 코드 · 공식 tutorial)가 보인다 (확인: 200, 본문 글자를 코드로 받음)

## BLOG

- **F-BLOG-001** 블로그 목록을 연다 → 글이 최신 날짜순으로 보인다 (확인)
  - 순서: The Great Icelandic Baking Show(March 21, 2019) → Desserts with Benefits(Feb. 24) → Bread and Circuses(Feb. 14) → The Joy of (Baking) Soda(Feb. 8) → The Greatest Thing Since Sliced Bread(Feb. 2) → Tracking Wild Yeast(Jan. 12)
  - 글마다 저자: Lightnin' Hopkins · Olivia Ava · Olivia Ava · Lightnin' Hopkins, Roberta Johnson · Roberta Johnson, Lightnin' Hopkins · Roberta Johnson
- **F-BLOG-002** 목록 위의 태그 단추를 본다 → 태그 8개: baking · dessert · fermentation · fire · grain · sandwich · soda · yeast (확인, 이 순서)
- **F-BLOG-003** 태그 `yeast`를 누른다(`/blog/tags/yeast/`) → 「Viewing all blog posts by yeast」와 그 태그의 글 셋만 남는다 (확인)
  - `yeast → Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda` (이 순서 — ⚠ 날짜순이 아니다)
  - 나머지 태그 일곱은 원본에서 뽑아 데이터에 넣는다(`태그 → 글 목록`).
- **F-BLOG-004** ⚠ 없는 태그(`/blog/tags/nonexistent/`)를 연다 → 302로 이동한다 (확인, 이동 대상은 테스트 때 확인)
- ⚠ `/blog/?tag=yeast`는 필터가 아니라 전체 목록이 나온다 (확인). 태그는 경로(`/blog/tags/<태그>/`)로만 동작한다.

## BREAD

- **F-BREAD-001** 빵 목록을 연다 → 빵 11개가 이름 · 원산지 · 종류와 함께 보인다 (확인, 아래 순서)
  - `Bolani → Afghanistan · Flatbread` · `Black bread → Scandinavia · Rye bread` · `Bhakri → India, Pakistan · Unleavened Flatbread` · `Bazin → Libya · Unleavened bread` · `Bammy → Jamaica · Flatbread` · `Baguette → France · Yeast bread` · `Bagel → Polish/Ashkenazi Jewish · Yeast bread` · `Arepa → South America (Northern) · Cornbread` · `Appam → India (Kerala), Sri Lanka · Varies widely` · `Anpan → Japan · Sweet bun` · `Anadama → United States (New England) · Yeast bread`
  - 원산지가 둘인 빵(Bhakri · Appam)은 둘 다 보인다. ⚠ 목록 순서는 이름 순이 아니다 (확인).
  - 쪽 이동: 한 쪽만 있다(`1 (current)`). `?page=2`는 200으로 같은 목록이 나온다 (확인).
- **F-BREAD-002** 빵 하나(`/breads/anadama-bread/`)를 연다 → 설명, Origin `United States (New England)`, Type `Yeast bread`가 보인다 (확인)

## LOCATION

- **F-LOCATION-001** 매장 목록을 연다 → 매장 6곳이 제목 순으로 이름 · 주소와 함께 보인다 (확인): Akranes · Hof · Höfn · Reykjavik · Selfoss · Vik
  - ⚠ 슬러그와 제목이 어긋난다 (확인): 제목 Hof=`/locations/new-york/` · Vik=`/locations/london/` · Selfoss=`/locations/wellington/` · Höfn=`/locations/hofn/` · Akranes=`/locations/akranes/` · Reykjavik=`/locations/reykjavik/`. `/locations/hof/`는 404.
  - 주소 예: `Akranes → Skagabraut 43, 300 Akranes, Iceland`
- **F-LOCATION-002** 매장 하나를 연다 → 요일별 영업시간이 보인다 (확인)
  - `Akranes → MON 9 a.m.-6 p.m. · TUES 9 a.m.-8 p.m. · WED 6 a.m.-6 p.m. · THUR 9 a.m.-10 p.m. · FRI 9 a.m.-6 p.m. · SAT 9 a.m.-1 p.m. · SUN Closed`
  - `Vik(/locations/london/) → MON 6 a.m.-8 p.m. · TUES 5 a.m.-9 p.m. · WED 8 a.m.-6 p.m. · THUR 7 a.m.-7 p.m. · FRI Closed …` (SAT 이하는 테스트 때 뽑는다)
- **F-LOCATION-003** 🕒 매장을 연다 → 영업 상태 문구가 지금 시각에 따라 `This location is currently open` 또는 `Sorry, this location is currently closed`로 나온다
  - 확인: 월요일 16시대에 Akranes → `currently open` (영업시간 MON 9-6과 맞음). 코드: `locations/models.py:185` `is_open()` — `datetime.now()`(시간대 없음, 서버 시각), 요일 `%a` 대문자, `opening_time <= 지금 <= closing_time`(양끝 포함).
  - 정답 데이터(✍ 코드에서 읽은 규칙, 시각을 고정해 원본에서 값을 뽑아 확정한다): `Akranes 월 08:59 → closed` · `월 09:00 → open` · `월 18:00 → open` · `월 18:01 → closed` · `일 12:00 → closed` · `토 13:00 → open` · `토 13:01 → closed`
  - 경계값 직전·직후를 모두 넣는다(위 줄이 그 근거).

## SEARCH

- **F-SEARCH-001** 검색창에 `bread`를 쓴다(`/search/?q=bread`) → 「You searched for “bread”」와 결과 6건이 이 순서로 나온다 (확인)
  - `bread → Bread: Bagel · Bread: Black bread · Blog post: Bread and Circuses · Blog post: The Great Icelandic Baking Show · Blog post: The Joy of (Baking) Soda · Blog post: The Greatest Thing Since Sliced Bread`
  - 코드: `search/views.py:16-41` — 글 · 빵 · 매장 순으로 id를 모아 `Page`에서 다시 거른다(`:26-37`). 쪽당 10건(`:48`).
  - ⚠ 이 요청은 DB에 검색어 조회 기록(`query.add_hit()`, `views.py:41`)을 남긴다. 테스트는 테스트 DB에서만 돌린다.
- **F-SEARCH-002** ✍ 맞는 것이 없는 말을 검색한다 → `No results found` (근거: `templates/search/search_results.html:34`)
  - `zzzz → No results found` (실행은 DB 기록 때문에 테스트 DB에서 확인)
- **F-SEARCH-003** ✍ 빈 검색어(`/search/`)로 연다 → 결과 없이 열린다 (근거: `views.py:44` `Page.objects.none()`)

## CONTACT

- **F-CONTACT-001** 문의 화면을 연다 → 항목 Subject · Your Name · Your Email · Purpose(Comment · Question · Feedback) · Body가 모두 필수(*)로 보인다 (확인). 폼 필드 이름: `subject` `your_name` `your_email` `purpose` `body` (확인)
- **F-CONTACT-002** ✍ 문의를 보낸다(`subject=Hello · your_name=Jeff · your_email=a@b.co · purpose=Question · body=Test`) → 감사 화면(`form_page_landing.html`, `thank_you_text`)이 뜬다. 감사 글은 DB에 들어 있어 테스트 DB 구성 뒤에 값을 확정한다.
  - 실행하지 않았다: 제출은 실제 DB에 제출 기록을 남긴다. 테스트 DB에서 확인한다.
- **F-CONTACT-003** ✍ 필수 항목을 비우고 보낸다 → 감사 화면이 아니라 폼이 다시 나온다 (Wagtail 폼 기본 동작, 확인 필요)

## API

- **F-API-001** `/api/v2/pages/`를 연다 → `meta.total_count`가 **30**이고, 항목은 `id` · `meta`{`type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`} · `title`이다 (확인)
  - 첫 항목: `id 60 · base.HomePage · slug home · title "Welcome to the Wagtail Bakery!"`, 다음 `id 3 Breads(breads.BreadsIndexPage)`, `id 34 Anadama(breads.BreadPage)`
  - `type=locations.LocationPage → total_count 6`: `64 Hof(new-york)` · `65 Reykjavik` · `66 Vik(london)` · `67 Selfoss(wellington)` · `78 Höfn(hofn)` · `79 Akranes`
- **F-API-002** ⚠ `limit=100`을 준다 → 400 `{"message": "limit cannot be higher than 20"}` (확인)
- **F-API-003** `/api/v2/images/`를 연다 → `total_count` **37**, 항목은 `id` · `meta`{`type` · `detail_url` · `tags` · `download_url`} · `title` (확인). 첫 항목 `id 8 · Roberta Johnson · /media/original_images/roberta_johnson.jpeg`
- **F-API-004** ⚠ `detail_url` · `html_url`의 주소가 `http://127.0.0.1:8000/…`이다(서버 포트 8040이 아니라 DB의 Site 값) (확인). 테스트 DB의 Site도 `127.0.0.1:8000`으로 맞춘다.
- `/api/v2/documents/`도 등록돼 있다(`bakerydemo/api.py:15`). 응답은 테스트 때 확인한다(✍).

## DATA

- **F-DATA-001** DB의 페이지 수 → **31**(전부 live)이고 API가 보이는 30은 Root를 뺀 수다 (확인). 유형별: BlogIndexPage 1 · BlogPage 6 · BreadPage 11 · BreadsIndexPage 1 · FormPage 1 · GalleryPage 1 · HomePage 1 · LocationPage 6 · LocationsIndexPage 1 · StandardPage 1 · Page(Root) 1
- **F-DATA-002** DB의 이미지 수 → **37** (확인). 사이트는 `127.0.0.1:8000` 하나(기본 사이트).

## 결정된 것 (2026-12-14, `notes/decisions.md` D-007~010)

1. 갤러리는 새 도메인 없이 `COMMON`에 둔다. 2. `/about/`는 F-COMMON-005로 더했다. 3. 쓰기 동작(문의 제출 · 검색 기록)은 테스트 DB에서만 확인한다.
