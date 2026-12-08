# 2차 고도화 — 시장 신호 수집 및 HTML/XML 파싱

## 확인한 실제 데이터

- Wikimedia Analytics API (CC0): 영어 위키백과 성분 문서 8종의 일별 사용자 조회. 최초 90일 조회, 공백은 NULL 및 날짜 누락으로 표시. 매일 최근 90일을 재확인하여 지연 및 정정을 반영하며 이전 일자를 보존한다. 정확히 같은 문서 제목의 조회이며 검색량·구매 의도·브랜드 수요와는 측정 단위가 다르다.
- Open Beauty Facts (ODbL): Anua, Medicube, Torriden, Goodal의 검색 결과에서 브랜드 필드 또는 상품명이 일치하는 바코드. 최초 38개. 매일 수집일별 스냅샷을 생성한다. 카탈로그 변경은 제품 실제 출시/철수와 독립적이다.
- Open Prices (ODbL): 대표 바코드 5개를 정확히 조회. 초기 90일 범위 실제 기록 0개. 공급이 생기면 관측일·통화·중앙가격과 할인 관측 수를 유지한다.
- Open Beauty Facts 공개 HTML: 대표 상품 5개에서 h1[itemprop=name], span#barcode, meta[property=og:title] 읽기. 요청한 바코드와 응답 바코드 일치 시만 적재. 공개 DB의 HTML 상품 사실을 수집하며 고객 리뷰는 제공하지 않는다.
- 판매처 공식 리뷰: 4개 채널 모두 새 승인 데이터 미확보. Bluesky 공개 검색 시험도 HTTP 403, GDELT 검색 시험은 429. 반복 우회나 비공개 엔드포인트 추측을 하지 않았다.

## 구조 및 실행

Airflow DAG anua_live_open_market_daily가 06:00 KST에 4개 소스 태스크를 실행한다. 식별 가능한 정규화 JSON 영수증을 기록한 다음 dbt로 5개 마트 및 키·수치 검사를 실행한다. 원천별 오류 시 실패 상태를 표시하고 정상 원천은 부분 발행한다. 실패 원천의 마지막 정상 값을 보존한다. 배치 후 원장은 안정적인 복합 키를 기준으로 증분 교체·보존한다. 공개 JSON은 dbt 통과 이후에만 교체한다. 기존 SQLite 승인 리뷰 원장과 공개 데이터셋은 분리된다.

기존 Docker 환경에서 재현한다.

    AIRFLOW_UID=$(id -u) docker compose up --build -d
    docker compose exec airflow airflow dags trigger anua_live_open_market_daily
    python3 step6/live/tests.py
    python3 -m unittest discover -s step6/tests

Python 3.13 환경에서 step2/requirements.lock.txt를 설치하면 단독으로 실행할 수도 있다.

    python step6/live/pipeline.py run ./open-market-state manual-001

GitHub Actions의 Live open market collection은 동일 수집·dbt 모듈을 호스팅 러너에서 실행하고 공개 집계 및 정규화 영수증만 main에 저장한다. 공개 dashboard는 live-release.json 및 상태를 60초마다 조회한다. 백엔드 수집은 하루 1회다. cloud에서는 Actions가 예약 실행을 담당하고 로컬에서는 Airflow가 담당한다.

## 실제 리뷰 HTML/XML 수집 계약

기존 feeds.json의 permission_reference는 실제 승인 근거를 운영자가 등록해야 한다. format=html은 HTML script[type=application/ld+json] 내부 Product/Review 및 @graph를 해석한다. 상품은 sku/gtin/identifier, 리뷰는 identifier/@id, reviewBody, reviewRating/ratingValue, datePublished/dateModified, inLanguage를 추출한다. format=xml은 Google Product Reviews 피드의 review_id, review_timestamp, content, products/product/product_ids/gtins/gtin 또는 skus/sku, ratings/overall과 제공되는 수정 시각을 읽는다. 입력은 개인정보 제거 후 전달해야 한다. 작성자 정보는 저장하지 않는다. ID와 타임존이 있는 revision은 필수이며 구조 변경 시 실패 처리한다. NDJSON 기존 경로도 사용 가능하다. HTML/XML 리뷰 형식은 현재 스키마 계약 기반 합성 시험으로 검증되었다. 실제 쇼핑몰 리뷰 DOM과 페이지네이션은 승인 자료 확보 후 채널별로 검증한다.

## 출처

- Wikimedia Analytics API: https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/
- CC0 정책: https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html
- Open Beauty Facts: https://world.openbeautyfacts.org/data
- Open Prices 데이터·ODbL: https://github.com/openfoodfacts/open-prices/blob/main/docs/guides/data.md
- API 안내 및 요청 제한: https://openfoodfacts.github.io/documentation/docs/Product-Opener/api/
- Google Product Review XML: https://developers.google.com/product-review-feeds/schema

OBF 및 Open Prices의 선별 기록과 파생 카탈로그/가격 데이터는 ODbL로 제공한다. Wikimedia 관측 기록은 CC0이며 별도 원천 표기. 승인 판매처 비공개 자료나 리뷰 원문은 공개 데이터셋에 혼합하거나 배포하지 않는다.

## 미국 Sephora 리뷰 교차 검증 — 2026년 11월 공개 표본

Happy Endpoint 무료 자료는 자체 집계 및 시각화 공개가 허용되고 개별 원본 재배포가 금지된다. 총 1,500건에서 얼굴 스킨케어 8개 상품의 리뷰 400건(상품당 50건)을 분석했다. 아누아 리뷰와 섞지 않았다. 작성일은 2015-05-20~2026-09-28이고, 표본 방식상 날짜별 모집단 증가율을 해석할 수 없다. 집계 결과에서 point of view. PDRN·펩타이드 앰플은 별점 4~5점 43/50, 체험/대가 표기 35/50, 여부 미확인 1/50이다. 다음 분석에서 체험단·비체험 후기의 차이를 살펴볼 대상이다.

짧은 영어 원문 24건을 프로젝트 AI 보조자가 기존 모델 출력 전에 별도로 읽고 분류했다. 기존 규칙 일치 4/24, VADER 기반 혼합 감성 포함 일치 12/24였다. 영문에서는 특히 복합 감성 구분 성능이 낮아 운영상의 정확도 목표를 충족하지 못했다. 수작업 독립 인간 검수는 아직 없다. 문장 단위 감성과 주제 태깅은 탐색 지표이며, 자동 감성 결과로 불만 증가를 단정하지 않는다.

데이터 다운로드 방법 및 조건: https://huggingface.co/datasets/happyendpoint/sephora-us-product-reviews . reviews.csv, products.csv를 개인 임시 디렉터리에 다운로드한 뒤 vaderSentiment==3.3.2를 별도 설치하고 아래 명령을 실행한다. 원문과 개별 작성자 ID를 공개하지 않는다. 평가 재현용 표본은 원본 해시와 고정 시드를 사용한다.

    python step6/live/review_benchmark.py /path/to/temporary-input step6/live/evidence/review_benchmark.json

무료판의 다음 개정 시기는 보장되지 않는다. 지속 신규 리뷰의 정기 제공은 공급자의 유료 구독 또는 판매처 승인 피드 확보가 필요하다.

### 아누아 한국몰의 실제 DOM 확인

2026-12-08 공개 상세 페이지 https://anua.kr/article/review/4/181828/ 를 브라우저에서 열어 구조를 읽었다. 실제 본문은 #contents .xans-board-read-4 .detail .fr-view-article, 게시판 날짜는 같은 상세 영역의 span.txtNum, 상품 ID는 .information의 상품 상세 링크, 리뷰 ID는 /article/review/4/{id}/ 경로였다. 게시판 날짜 12/08과 네이버페이 원문 날짜 12/07이 달라 날짜의 출처를 구분한다. 별점은 확인되지 않아 NULL. DOM 확인은 1개 공개 페이지에 한정했다. 작성자 정보를 저장하지 않았다.

승인된 내보내기는 ANUA_KR 설정의 format=anua_kr_articles로 받을 수 있다. 날짜별 inbox에 ANUA_KR.articles.json 배열을 놓고 각 객체에 같은 디렉터리의 html_file, 공식 상세 source_url, 공급자가 제공한 timezone 포함 revision을 넣는다. 파서는 확인된 실제 요소만 사용하며 구조가 달라지면 실패한다. 본문에서 날짜·리뷰 ID·상품 ID를 추출해 기존 NDJSON 원장에 연결한다. 현 단계에서는 실제 DOM 구조를 본 뒤 이에 맞춘 합성 HTML로 시험했고, 반복 자동 크롤링과 실제 리뷰 원문 적재는 권한 확보 이후로 남아 있다.
