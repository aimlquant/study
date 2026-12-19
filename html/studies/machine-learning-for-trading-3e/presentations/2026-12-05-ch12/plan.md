# ML4T 3판 12장 발표자료 제작 계획

발표 회차: `2026-12-05-ml4t-ch12` · 발표 범위: Chapter 12 · 발표자: 이문창
원자료: `materials/quant/active/machine-learning-for-trading-3e/chapter_12_advanced_models_for_tabular_data/12_chapter_12_advanced_models_for_tabular_data_ko_explained.md`
기준 회차: `html/studies/machine-learning-for-trading-3e/presentations/2026-11-28-ch11/`

## 1. 리포트 목차

| 절 | 제목 | 원본 좌표 |
|---|---|---|
| 0 | 핵심 요약 | `summary` (요약) |
| 12.1 | 결정 트리에서 앙상블로 — 분산 감소와 편향 보정의 차이 | `section:12.1`, `figure:12.1` |
| 12.2 | 그래디언트 부스팅 머신 — 공통 원리와 세 엔진의 선택 기준 | `section:12.2`, `table:12.1` |
| 12.3 | 표 형식 데이터를 위한 딥러닝 대안 — GBM 밖의 선택지를 언제 시험할까? | `section:12.3`, `box:12.1`, `table:12.2`, `box:12.2` |
| 12.4 | Optuna를 활용한 고급 하이퍼파라미터 조정 — 적은 시행으로 좋은 영역 찾기 | `section:12.4`, `box:12.3` |
| 12.5 | SHAP을 이용한 모델 설명 가능성 — 기여도에서 드리프트까지 | `section:12.5`, `figure:12.2` |
| 12.6 | 사례 연구 통찰 — 유연성이 실제 순위 신호를 더하는가? | `section:12.6`, `table:12.3`, `figure:12.3`–`12.6`, `table:12.4` |
| 12.7 | 요약 — 기본값은 GBM이지만 검증은 문제별로 | `section:12.7` |
| 부록 A | 핵심 용어 | 용어집 표 |
| 부록 B | 참고 자료와 도형 출처 | 참고 문헌 |

각 절의 소제목(`h3`)은 해설판의 원문 소제목을 그대로 따르며, 원본 좌표의 요소는 원본 순서대로 배치한다.
본문은 해설판 순서를 뼈대로 하되 원서·번역·해설판을 대조하고, 원문에 없는 수치는 쓰지 않는다.
작은 계산 예는 모두 "이해를 위한 예"로 구분한다.

## 2. 슬라이드 목록(30장 안팎)

| # | 유형 | 내용 | 원본 좌표 | 리포트 참조 |
|---|---|---|---|---|
| 1 | 표지 | Chapter 12 표 형식 데이터를 위한 고급 모델 | — | `summary` |
| 2 | 도입 | 이 장의 질문 세 가지 | — | `summary`, `table-overview` |
| 3 | 흐름 | 결정 트리에서 검증·배포까지 학습 흐름 | — | `summary` |
| 4 | 구분 | 12.1 결정 트리에서 앙상블로 | `section:12.1` | `s121` |
| 5 | 그림 | 배깅과 부스팅의 비교(원본 그림 12.1) | `section:12.1`, `figure:12.1` | `s121`, `fig-src-12-1` |
| 6 | 그림 | 잔차를 순서대로 고치는 부스팅 | `section:12.1` | `s121`, `fig-12-1-boosting-residual` |
| 7 | 구분 | 12.2 그래디언트 부스팅 머신 | `section:12.2` | `s122` |
| 8 | 수식·그림 | F0에서 보정을 쌓는 GBM 업데이트 | `section:12.2` | `s122`, `fig-12-2-gbm-iteration`, `eq-gbm-update` |
| 9 | 그림 | 표 형식 자료에서 GBM이 강한 이유 | `section:12.2` | `s122`, `fig-12-2-tabular-bias` |
| 10 | 그림 | 세 엔진의 공통점과 차이 | `section:12.2` | `s122`, `fig-12-2-engines` |
| 11 | 그림 | XGBoost의 정규화와 희소성 | `section:12.2` | `s122`, `fig-12-2-xgb`, `eq-xgb-objective` |
| 12 | 그림 | LightGBM의 속도 장치 | `section:12.2` | `s122`, `fig-12-2-lgbm` |
| 13 | 그림 | CatBoost의 범주형 처리 | `section:12.2` | `s122`, `fig-12-2-catboost` |
| 14 | 표·그림 | 라이브러리 선택 기준과 비교표 | `section:12.2`, `table:12.1` | `s122`, `tab-src-12-1`, `fig-12-2-library-choice` |
| 15 | 그림 | 내장 특성 중요도의 한계 | `section:12.2` | `s122`, `fig-12-2-importance` |
| 16 | 그림 | 순위 학습의 목적 함수 | `section:12.2` | `s122`, `fig-12-2-ltr-objective` |
| 17 | 그림 | LTR이 유리한 조건과 실습 예제 | `section:12.2` | `s122`, `fig-12-2-ltr-tradeoff` |
| 18 | 그림 | 단조 제약으로 방향 강제하기 | `section:12.2` | `s122`, `fig-12-2-monotonic` |
| 19 | 구분 | 12.3 표 형식 데이터를 위한 딥러닝 대안 | `section:12.3` | `s123` |
| 20 | 그림 | 표 형식 기초 모델과 문맥 내 학습 | `section:12.3` | `s123`, `fig-12-3-tfm-icl` |
| 21 | 그림 | TabM의 랭크-1 어댑터 앙상블 | `section:12.3` | `s123`, `fig-12-3-tabm-rank1` |
| 22 | 그림 | TabR의 검색과 예견 편향 | `section:12.3`, `box:12.1` | `s123`, `fig-12-3-tabr-retrieval`, `box-12-1` |
| 23 | 그림·표 | GBM을 넘어설 조건 | `section:12.3`, `table:12.2`, `box:12.2` | `s123`, `fig-12-3-decision-map`, `tab-src-12-2`, `box-12-2` |
| 24 | 구분 | 12.4 Optuna를 활용한 고급 하이퍼파라미터 조정 | `section:12.4` | `s124` |
| 25 | 그림 | TPE와 획득 함수 | `section:12.4` | `s124`, `fig-12-4-tpe` |
| 26 | 그림 | define-by-run과 가지치기 | `section:12.4` | `s124`, `fig-12-4-define-by-run` |
| 27 | 그림 | GBM 튜닝의 세 계열과 검증 과적합 | `section:12.4`, `box:12.3` | `s124`, `fig-12-4-tuning-groups`, `box-12-3` |
| 28 | 그림 | 다목적 최적화와 파레토 프런티어 | `section:12.4` | `s124`, `fig-12-4-pareto`, `fig-12-4-ic-turnover` |
| 29 | 구분 | 12.5 SHAP을 이용한 모델 설명 가능성 | `section:12.5` | `s125` |
| 30 | 그림 | TreeSHAP의 주효과·상호작용 분해 | `section:12.5` | `s125`, `fig-12-5-interaction`, `eq-shap-decomp` |
| 31 | 그림 | SHAP 기반 드리프트 탐지 | `section:12.5`, `figure:12.2` | `s125`, `fig-src-12-2`, `fig-12-5-drift-alert` |
| 32 | 그림 | 라쇼몽 효과와 특성 선택 | `section:12.5` | `s125`, `fig-12-5-rashomon`, `fig-12-5-shap-pruning` |
| 33 | 그림 | 불확실성 정량화와 등각 예측 | `section:12.5` | `s125`, `fig-12-5-conformal` |
| 34 | 구분 | 12.6 사례 연구 통찰 | `section:12.6` | `s126` |
| 35 | 표·그림 | 사례 연구별 IC와 HAC 신뢰구간 | `section:12.6`, `table:12.3`, `figure:12.3` | `s126`, `tab-src-12-3`, `fig-src-12-3` |
| 36 | 그림 | 손실 함수와 리프 예산이 IC에 미치는 영향 | `section:12.6`, `figure:12.4` | `s126`, `fig-src-12-4`, `fig-12-6-loss-choice` |
| 37 | 그림 | 상승 효과의 지속성 | `section:12.6`, `figure:12.5` | `s126`, `fig-src-12-5` |
| 38 | 표·그림 | 회귀 대 분류 교차 평가 | `section:12.6`, `table:12.4` | `s126`, `tab-src-12-4`, `fig-12-6-reg-vs-cls` |
| 39 | 그림 | SHAP 비스웜으로 모델 읽기 | `section:12.6`, `figure:12.6` | `s126`, `fig-src-12-6` |
| 40 | 그림 | IC에서 수익성으로 | `section:12.6` | `s126`, `fig-12-6-ic-to-pnl` |
| 41 | 구분 | 12.7 요약 — 기본값은 GBM이지만 검증은 문제별로 | `section:12.7` | `s127` |
| 42 | 실습 | 같은 분할에서 선형과 HistGradientBoosting 비교(코드) | `section:12.1` | `s121`, `nb-tabular-models-demo` |
| 43 | 실습 | 기록된 출력 표와 해석 | `section:12.1` | `s121`, `nb-tabular-models-demo`, `nb-tabular-models-output` |
| 44 | 정리 | 판단 기준과 확인 질문 | — | `s127`, `summary` |

## 3. 그림 목록

### 원본 그림 재작도(6)
1. 그림 12.1 · 배깅과 부스팅의 비교 → `assets/figs/fig-12-1-bagging-vs-boosting.svg` (`fig-src-12-1`, structural-redraw)
2. 그림 12.2 · SHAP 기반 드리프트 탐지 → `assets/figs/fig-12-2-shap-drift.svg` (`fig-src-12-2`, structural-redraw)
3. 그림 12.3 · 사례 연구별 최고 IC 구성과 HAC 95% 신뢰구간 → `assets/figs/fig-12-3-family-ic-ci.svg` (`fig-src-12-3`, source-reading)
4. 그림 12.4 · 손실 함수·리프 예산별 일별 IC → `assets/figs/fig-12-4-loss-leaf-ic.svg` (`fig-src-12-4`, source-reading)
5. 그림 12.5 · 그래디언트 부스팅과 선형 기준선의 이동 3개월 IC → `assets/figs/fig-12-5-rolling-ic.svg` (`fig-src-12-5`, source-reading)
6. 그림 12.6 · ETF·SP500 옵션 SHAP 비스웜 → `assets/figs/fig-12-6-shap-beeswarm.svg` (`fig-src-12-6`, source-reading)

### AIML Quant 도해(35)
- 12.1: `fig-12-1-rf-variance`, `fig-12-1-boosting-residual`
- 12.2: `fig-12-2-gbm-iteration`, `fig-12-2-tabular-bias`, `fig-12-2-engines`, `fig-12-2-xgb`, `fig-12-2-lgbm`, `fig-12-2-catboost`, `fig-12-2-library-choice`, `fig-12-2-importance`, `fig-12-2-ltr-objective`, `fig-12-2-ltr-tradeoff`, `fig-12-2-lambdamart-mse`, `fig-12-2-monotonic`
- 12.3: `fig-12-3-tfm-icl`, `fig-12-3-tabm-rank1`, `fig-12-3-tabr-retrieval`, `fig-12-3-decision-map`
- 12.4: `fig-12-4-tpe`, `fig-12-4-define-by-run`, `fig-12-4-tuning-groups`, `fig-12-4-pareto`, `fig-12-4-ic-turnover`, `fig-12-4-notebooks`
- 12.5: `fig-12-5-interaction`, `fig-12-5-drift-alert`, `fig-12-5-rashomon`, `fig-12-5-shap-pruning`, `fig-12-5-conformal`
- 12.6: `fig-12-6-ci-evidence`, `fig-12-6-loss-choice`, `fig-12-6-reg-vs-cls`, `fig-12-6-ic-to-pnl`
- 12.7: `fig-12-7-decision`, `fig-12-7-workflow`

### 원본 표 재작도(4)와 리포트 표
- 표 12.1 GBM 라이브러리 특성 → `tab-src-12-1`
- 표 12.2 모델 선택을 위한 휴리스틱 → `tab-src-12-2`
- 표 12.3 사례 연구별 IC → `tab-src-12-3`
- 표 12.4 회귀 대 분류 교차 평가 → `tab-src-12-4`
- 그 밖에 핵심 요약 논리표, 실습 출력 표, 핵심 용어 표를 둔다.

## 4. 작성 순서
1. 해설판 순서대로 12.1 → 12.7 본문 절을 쓰고 각 절의 원본 좌표 요소·도해·수식·검증 메모를 배치한다.
2. `source-inventory.json`에 원문·해설판의 수식·이미지·시각자료 발생을 모두 매핑한다.
3. `validate-site.py`로 12장 오류 0건을 확인한 뒤 리포트를 기반으로 슬라이드를 파생한다.
4. content/deck/reader 검토 기록을 실제 해시로 남기고 `sessions.toml`에 artifacts를 등록한다.
5. `build_site.py`와 `build_site.py --check`, `validate-site.py --site html`을 다시 돌린다.
