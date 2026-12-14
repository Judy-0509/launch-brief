# data/<slug>.json 필드

완성 예시는 `examples/iphone-duo.json`. HTML 태그(`<br>`, `<b>`, `<strong>`)는 표시가 있는 필드에서만 쓴다(★ = HTML 허용).

## 최상위

| 필드 | 설명 |
|---|---|
| `slug` | 영문 소문자-하이픈. 출력 파일명 `out/<slug>.html` |
| `img_dir` | 작업 폴더 기준 이미지 폴더, 보통 `img/<slug>` |
| `meta.title` | 브라우저 탭 제목 |
| `meta.org` | 작성 조직명(선택). 페이지 하단에 "작성 OO" |
| `meta.file_name` | 첨부용 파일명(선택, 확장자 제외). 예 `GalaxyS27_출시분석_20270201` |
| `meta.nav_title`, `meta.nav_sub` | 상단 바 제목/부제 |
| `meta.rail_foot` ★ | 왼쪽 목차 아래 기준일 등 |
| `theme` | 아래 표 |
| `hero`, `summary`, `sections`, `footer` | 아래 |

## theme

| 필드 | 용도 |
|---|---|
| `accent` / `accent_dark` | 본문 강조색(라이트/다크). 긍정 배지·국내 막대 기본값 |
| `series_en` (`series_en_dark`) | 해외 막대·해외 목소리 색. 기본 `#00a3a3` |
| `series_kr`, `good` (+ `_dark`) | 생략하면 accent |
| `hero_bg` | 히어로 배경(CSS background 값, 그라디언트 가능) |
| `hero_ink`, `hero_muted` | 히어로 글자색. `hero_bg`의 모든 색 대비 4.5:1 이상(빌드가 경고) |
| `hero_title`, `hero_tag` | 제품명·카피 글자 그라디언트(CSS gradient) |
| `hero_card`, `hero_chip`, `hero_line`, `hero_accent` | 히어로 이미지 카드 배경, 칩 배경, 사양 구분선, 칩 강조 |
| `figure_bg` | 콜아웃 그림 배경. 콜아웃 원본 이미지 배경색과 맞춘다 |
| `callout_dot` | 콜아웃 번호 점 색 |

## hero

`eyebrow`★, `title`, `tagline`★, `sub`★, `chips`★(배열), `image`(+`image_alt`) 또는 `cards`(제품 2개 비교 카드: `img, alt, brand, sub, rows[[k,v]]`), `strip`(`[[값, 라벨], …]` 4~5개), `note`.

## summary

`title`★(두 줄 결론), `items`(섹션 수와 같은 개수): `t`★, `x`★, `go`(링크 문구). 카드 n번은 섹션 n번으로 이동한다.

## sections[]

`id`(영문), `rail`(목차 이름), `title`★, `lead`★(선택), `blocks`[].

모든 블록 공통(선택): `title`★(소제목), `sub`★, `lead`★(문단 배열, 한 문장마다 `<br>`), `note`★(블록 아래 각주). `type`이 없으면 lead만 출력한다.

### callout
제품 사진 한 장에 번호 점과 지시선으로 설명.
- `image`, `view` [W,H] (SVG 좌표계, 1200×470 권장), `at` [x,y,w,h] (그림을 놓을 위치), `crop` [x,y,w,h] (원본에서 쓸 영역, 선택. 여백을 잘라야 글자가 커진다)
- `points[]`: `n`(번호), `a` [x,y] (원본 이미지 좌표), `side` left|right, `tx`(텍스트 x. left면 오른쪽 정렬 끝), `ty`(선택, 주면 꺾인 선), `title`, `lines`(3줄 내외, `**굵게**`)
- `list`: `label`, `items` (그림 아래 한 줄 목록)
- 좌표 찾기: 원본에 50px 격자를 그린 이미지를 보고 읽는다. 텍스트 한 줄은 19px 기준 14자 안팎.

### features
`items[]` 6개: `img`, `badge`★, `name`, `cap`(한 줄, 넘치면 말줄임), `bubbles`(선택: `cls` me|ai|her, `pos` tl|tr|bl|br|tl2|tr2, `label`, `text`).

### spec
- `groups[]`: `label`, `span`(열 수), `cls` core|ref
- `models[]`: `name`★, `img`(썸네일), `cls` ss(분석 대상)|core|ref, `gap`(그룹 경계에 세로선)
- `rows[]`: `label`, `cells`★(모델 순서), `star`(★ 붙일 열 인덱스 배열)

### voices
`items[]` 4개: `cls` kr|en (상단 선 색), `who`, `when`, `say`(줄 단위 배열, 따옴표 없이), `x`★, `tags`(해시태그, `#` 없이), `more`(선택, "외 n건").

### topics
`zones[]` 3개: `key` good|mixed|bad, `label`, `items[]`: `icon`, `name`, `q`★, `tags`.
아이콘: glasses, tag, chat, sparkle, battery, phone, camera, link, weight, fold, split, chip, finger, crack, box, apps, shield, eye, speed.

### press
`flags`, `articles` {`kr`: [[매체, "YN…", g|n|b]], `en`: [...]}, `groups[]`: `name`, `summary`★, `rows[]`: `flag`, `label`, `sent` g|n|b|m, `cap`★. 건수·비율·정렬은 빌드가 계산. 규칙은 `research.md`.

### positioning
가격 × 무게(또는 다른 두 수치) 산점도.
- `legend` (문장 배열), `x` {`label`, `min`, `max`, `step`, `fmt` (기본 `"${:,}"`)}, `y` {`label`, `min`, `max`, `step`, `unit` (기본 `g`)}
- `points[]`: `name`, `img`(썸네일), `x`, `y`, `ss`(분석 대상 강조), `d`(툴팁)
- `link` {`from`, `to`, `label`}: 두 점을 점선으로 잇고 차이를 표시 (points 인덱스)
- 이미지가 점 위 70px로 올라가므로 가까운 두 점은 y 범위를 넓혀 겹침을 피한다.

## footer
`sources`: 줄 배열, 각 줄은 `[[제목, URL], …]` (URL 모르면 `""`). `methods`★: 문장 배열.
