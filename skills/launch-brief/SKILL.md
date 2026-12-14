---
name: launch-brief
description: 신제품 발표(스마트폰·태블릿·웨어러블·노트북 등)를 애플 스타일 스크롤형 HTML 출시 분석 페이지로 만든다. 제품 특징, 언론·소비자 반응, 경쟁 구도까지. '출시 분석', '발표 반응 정리', '신제품 리포트' 요청에 사용.
---

# Launch Brief

신제품 발표 하나를 **한 장짜리 스크롤형 HTML 페이지**로 정리한다. 메일에 첨부하거나 링크로 공유할 수 있게, 폰트와 이미지를 모두 넣은 단일 파일로 만든다.

페이지 구성(기본):
1. 히어로: 제품명, 한 줄 카피, 가격·출시일 칩, 대표 이미지, 핵심 사양 5개
2. Executive Summary: 결론 한 문장 + 카드 3개(각 섹션으로 이동)
3. 01 제품: 콜아웃 그림(제품 사진 + 지시선) → 기능 카드 6개
4. 02 반응: 목소리 4열 → 호평·엇갈림·우려 보드 → 발표 첫날 언론 30건 분석
5. 03 경쟁 구도: 판매·시장 lead → 사양 비교표(★ 우위) → 가격×무게 포지셔닝
6. 출처 · 기준과 방법

레이아웃은 `assets/template.html`에 고정돼 있다. 제품마다 바뀌는 내용은 JSON 한 개와 이미지 폴더에 들어간다. 섹션 안의 블록은 넣고 빼고 순서를 바꿀 수 있다.

## 작업 폴더

스킬 폴더는 읽기 전용으로 두고, 작업은 별도 폴더에서 한다. 아래에서 `$SKILL`은 이 SKILL.md가 있는 폴더다.

```
<work>/
  data/<slug>.json      내용 (examples/ 중 가까운 예시를 복사해서 시작)
  img/<slug>/           이미지 (이름 = JSON의 img/image 값, 썸네일은 t_ 로 시작)
  out/                  빌드 결과
```

```bash
pip install jinja2 pillow fonttools brotli opencv-python-headless playwright   # 없는 것만 (리눅스 샌드박스는 --break-system-packages)
mkdir -p data img/<slug> && cp $SKILL/examples/<가까운 예시>.json data/<slug>.json
```

## 순서

1. **범위 확인.** 사용자에게 한 번에 묻는다: 대상 제품, 주 경쟁작(별 비교 기준), 기준일, 작성 조직명(`meta.org`, 선택). 답이 없으면 가장 최근 발표·같은 폼팩터 1위 제품·오늘 날짜로 진행하고 그렇게 했다고 적는다.
2. **리서치.** `references/research.md`의 체크리스트대로 공식 발표, 경쟁작 사양, 시장 데이터, 초기 리뷰, 소비자 반응을 모은다. 모든 수치는 출처 기사로 확인한다. 확인 못 한 값은 `—`.
3. **언론 30건 코딩.** 같은 파일의 규칙대로 국내 15·해외 15건을 주제 플래그(`"YNY…"`)와 논조로 기록한다. 건수·막대는 빌드가 계산하므로 손으로 세지 않는다.
4. **이미지.** `references/images.md`. 공식 이미지를 우선 쓰고, 가공은 `scripts/img_tools.py`.
5. **JSON 작성.** `references/data-schema.md`를 보고 예시 파일의 모든 텍스트를 새 제품 내용으로 바꾼다. 예시 제품의 문장이 남지 않게 끝까지 훑는다. 쓰지 않는 블록은 지운다. 카테고리가 다르면 사양표 행(태블릿: 펜·저장장치 확장, 노트북: 메모리·포트 등)과 차트 축을 바꾼다.
6. **테마.** 발표 초대장·키비주얼 색으로 `theme.hero_*`를 정한다(`references/style-guide.md`).
7. **빌드.** 이미지가 다 모이기 전에는 `--placeholder`로 초안을 먼저 확인할 수 있다.
   ```bash
   python3 $SKILL/scripts/build.py data/<slug>.json [--placeholder]
   ```
8. **눈으로 검수.** 스크린샷을 직접 열어 겹침, 잘림, 가로 넘침, 남은 예시 문구를 확인한다.
   ```bash
   python3 $SKILL/scripts/shot.py out/<slug>.html 1440 light
   python3 $SKILL/scripts/shot.py out/<slug>.html 1440 dark
   python3 $SKILL/scripts/shot.py out/<slug>.html 390 light
   ```
9. **전달.** `out/<slug>.html`(그리고 `meta.file_name`이 있으면 그 이름의 복사본)을 사용자에게 파일로 보낸다. 환경에 아티팩트·페이지 게시 기능이 있으면 같은 HTML을 새 페이지로 게시해 링크도 준다. 메일 초안을 요청하면 `references/style-guide.md`의 형식을 쓴다.

## 지켜야 할 것

- **근거 없는 숫자를 만들지 않는다.** 소비자 반응은 반복 의견만 정리하고 집계하지 않는다. 추정·환산은 각주에 밝힌다.
- **비교는 대상을 분명히.** "기존 라인업보다 저렴" 같은 일반화 대신 "갤럭시 Z 폴드8($1,899)보다 $100 비쌈"처럼 쓴다.
- **브랜드 점유율은 제품 위에 붙이지 않는다.** 범례나 본문에만 쓴다.
- **이미지 권리.** 제조사 공식 보도 이미지와 출처 표기를 기본으로 하고, 사이트가 막으면 우회하지 않는다. AI 생성 이미지를 쓰면 노트에 밝힌다.
- 디자인·문체 규칙(테두리 없음, 별 표시, 한 문장 한 줄 등)은 `references/style-guide.md`에 있다. 사용자가 이전에 고친 표현이 이 규칙의 출처이므로 임의로 바꾸지 않는다.

## 참고 파일

| 파일 | 언제 읽나 |
|---|---|
| `references/research.md` | 리서치 시작 전, 언론 코딩 전 |
| `references/images.md` | 이미지 확보·가공할 때 |
| `references/data-schema.md` | JSON을 쓸 때 (블록별 필드) |
| `references/style-guide.md` | 문장 쓰기, 테마 정하기, 메일 초안 |
| `examples/iphone-duo.json` | 완성 예시 (스마트폰·폴더블). 구조를 그대로 따라 한다 |
| `examples/galaxy-tab-s12-ultra.json` | 완성 예시 (태블릿). 사양표 행·차트 축을 카테고리에 맞게 바꾼 예 |
