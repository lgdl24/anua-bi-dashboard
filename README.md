# ANUA BI Dashboard — Data Engineering Portfolio
**개인 포트폴리오 프로젝트 · 아누아의 공식 서비스가 아닙니다.**

올영세일 4일·7일 비교의 결론이 달라지는 문제를 출발점으로, 마케팅·영업·SCM·재무가 공통의 릴리스와 데이터 품질 기준을 활용할 수 있도록 구축한 읽기 전용 BI 대시보드입니다.

## 실데이터 2차 고도화

[시장 변화 모니터링](https://lgdl24.github.io/anua-bi-dashboard/market.html) | [기존 후기 및 시험](https://lgdl24.github.io/anua-bi-dashboard/market-archive.html) | [신규 수집 구조와 정책](LIVE_MARKET.md)

최초 실제 공개 API 관측은 4개 브랜드 상품 38개, 성분 8개 문서 90일 720행, 실제 HTML 5개 상품 페이지입니다. Open Prices 대표 SKU 5개에서 가격 기록이 없었으며 판매처 리뷰 API·XML 피드는 승인 대기 상태입니다. Wiki 조회는 제품 수요나 판매량이 아닙니다.

[재현 가능한 코드](ANUA_Live_Market_Source.zip). 공개 시장 데이터는 Open Beauty Facts/Open Prices ODbL 및 Wikimedia CC0입니다. 예약 실행은 서울 오전 6시(UTC 21시)입니다.

## 바로 보기

[올영세일 대시보드](https://lgdl24.github.io/anua-bi-dashboard/) · [고객의 목소리와 시장 관측](https://lgdl24.github.io/anua-bi-dashboard/market.html)

고객 분석은 PDRN 미스트 후기 요약 50건을 사용했습니다. 채널과 표본 수를 함께 보고, 올영세일 세럼의 가격 분석은 별도 상품 단위로 살펴볼 수 있습니다. 화면의 운영 검증 탭은 4개 채널·2일의 합성 자료입니다.

[시장 모니터링 코드와 검증 근거](ANUA_Monitoring_Source.zip) · [사업 분석과 성능 결과](RESULTS.md)

공개 화면은 저장된 관측과 검증된 집계를 읽습니다. 예약 점검과 승인 집계 동기화는 GitHub Actions, 새 소매 원천 수집은 권한을 가진 별도 Airflow 호스트가 담당합니다. 현재 실시간 소매 피드는 승인 대기 상태입니다.

## 실행하기
Node.js 22.13 이상이 필요합니다. 제공한 ZIP을 풀거나 소스 폴더를 받은 다음:
```bash
cd step5
npm start
# http://127.0.0.1:4173
# 별도 터미널에서 npm test
```
프론트엔드 빌드 결과를 포함하여 최초 실행에 npm 설치가 필요하지 않습니다.
소스 변경 시 `npm install`, `npm run build`를 실행합니다.

## 구현
- React 대시보드 4개 화면: 시장 인사이트, 내부 BI 검증, 데이터 운영, 지표 사전
- Node.js 읽기 전용 API 5개: meta, public, fixture, readiness, ops
- 실제 Airflow/Docker 검증으로 발행된 2개 릴리스의 스냅샷과 운영 기록 조회
- 각 릴리스 13개 CSV의 SHA-256 및 데이터 출처 검증
- 4일/7일 검색 비교, NULL을 0으로 치환하지 않는 합성 지표, 백필·오류 상태 표시

## 검증 결과
- Airflow 입력 5종 검증: 정상/백필 2건 발행, 중복 제외, 손상/키 오류 2건 실패, 초기 중복 실행 포함 총 6회.
- 두 릴리스 259행씩 총 518행의 DuckDB/CSV/API 대사 기록 보존.
- Node 자동 테스트 14/14 통과.
- 실제 내부 시스템은 미연결(0/84). 검색·가격·배송은 공개 관측 자료, 판매·광고·재고·정산은 합성 시험 자료.
- 본 공개용 저장소에는 대시보드 실행에 필요한 검증 릴리스 마트·운영 메타데이터만 포함합니다. 원천 파일·전체 DuckDB·Docker 라이브 상태·비밀번호는 포함하지 않습니다. 독립 DuckDB 대사 스크립트는 참고용이며 전체 DB가 있어야 재실행할 수 있습니다.

`step5/output/`에서 검증 결과를, `docs/`에서 구현 및 검증 상세를 볼 수 있습니다.
