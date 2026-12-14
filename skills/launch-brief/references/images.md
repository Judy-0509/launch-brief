# 이미지 확보 · 가공

## 필요한 이미지

| 용도 | 이름 예 | 규격 | 비고 |
|---|---|---|---|
| 히어로 | `hero` | 800×450 | 밝은 배경 제품 컷 |
| 콜아웃 | `callout` | 800×450 | 펼친/접은 상태 등 설명할 부위가 보이는 컷 |
| 기능 카드 6개 | `f_*` | 3:2 (675×450) | 화면 속 기능이 보이는 공식 이미지 |
| 경쟁작 썸네일 | `t_*` | 높이 200px, 투명 배경 | 사양표·포지셔닝 차트 공용 |

이름은 JSON의 `img`/`image` 값과 같아야 한다. 확장자는 webp, png, jpg 순서로 찾는다. 빠진 이미지는 `build.py`가 목록으로 알려 주고, `--placeholder`를 주면 회색 자리표시로 채운다.

## 확보 방법

1. 제조사 뉴스룸·보도자료 이미지가 1순위, 신뢰할 수 있는 매체의 보도 이미지가 2순위.
2. 작업 환경에서 바로 내려받을 수 있으면 그대로 받는다.
3. 샌드박스 네트워크가 막혀 있고 브라우저 도구(내장 브라우저, Claude in Chrome 등)가 있으면, 이미지 URL을 브라우저로 열어 스크린샷으로 가져온다.
   - 창 크기를 목표 비율로 맞춘다(예: 1024×576).
   - 페이지에 CSS를 넣어 이미지만 꽉 차게 만든다:
     `html,body{margin:0;background:#fff!important;overflow:hidden}img{width:100vw!important;height:100vh!important;object-fit:contain!important;display:block;background:#fff}`
   - 스크린샷을 저장하고, 끝나면 창 크기를 원래대로 돌린다.
   - 여러 장은 브라우저 일괄 실행(browser_batch 등)으로 `이동 → CSS 주입 → 스크린샷`을 묶어 한 번에 받는다.
   - 창 비율과 원본 비율이 다르면 위아래(또는 좌우)에 흰 띠가 생긴다. 페이지 제목의 원본 크기(예: 1000×642)로 띠 위치를 계산해 잘라낸다.
   - 스크린샷은 보통 폭 800px 안팎으로 저장된다. 히어로처럼 크게 쓰는 이미지는 원본 비율에 맞춘 창으로 받는다.
4. 사용자가 허용한 범위에서만 내려받거나 화면을 조작한다. 접근이 차단된 사이트는 우회하지 않고 다른 출처를 찾거나 사용자에게 파일을 요청한다.
5. 이미지 출처를 `footer.methods` 또는 해당 블록 `note`에 적는다.

## 가공 (`scripts/img_tools.py`)

```python
import sys; sys.path.insert(0, "<SKILL>/scripts")
from img_tools import *
from PIL import Image

src = Image.open("raw/fold8.jpg").convert("RGB")
crop = src.crop((291, 112, 514, 338))          # 제품만 남기기
crop = unline(crop, vert_xmax=40)               # 사양 라벨 지시선 자동 제거
thumb(fade_bottom(knock(crop, 236, 14)), "img/<slug>/t_fold8.webp")
```

- `knock(im, lum_t, sat_t)`: 가장자리에서 이어진 밝고 무채색인 배경을 투명하게. 흰 제품이 같이 지워지면 `lum_t`를 올린다.
- `rrmask(im, box, r)`: 사진 배경일 때 제품 외곽(라운드 사각형)으로 잘라낸다.
- `fade_bottom(im, frac)`: 바닥 그림자·반사를 부드럽게 지운다.
- `unline(im, vert_xmax)`: 제조사 사양 이미지의 얇은 라벨선을 찾아 지운다.
- `inpaint_segments(im, [((x1,y1),(x2,y2)), ...])`: 자동으로 안 지워진 선을 좌표로 지운다. 확대 격자 이미지를 만들어 좌표를 읽는다.
- `fill_edge(im)`: 캡처 오른쪽 끝에 생기는 1~2px 회색 선 제거.
- `thumb(im, path, h=200)`: 투명 여백을 잘라 높이 200px로 저장.
- 전작처럼 외관이 같은 제품은 같은 썸네일을 써도 되지만, 차트 `note`에 그렇게 했다고 적는다.
- 제조사 보도 이미지 안에 둥근 회색 패널이 있으면(삼성 뉴스룸 등) 콜아웃은 패널 안쪽만 `crop`하고 `figure_bg`를 패널색과 맞춘다.

가공 후 썸네일들을 한 장에 확대해 붙여 놓고 직접 보며 확인한다(남은 선, 잘린 부분, 배경 얼룩).
