# launch-brief

신제품 발표 하나를 **애플 제품 페이지 스타일의 한 장짜리 HTML 출시 분석**으로 만들어 주는 Claude 스킬입니다.
스마트폰, 태블릿, 웨어러블, 노트북 등 어떤 신제품이든 Claude에게 "OO 출시 분석 만들어줘"라고 하면 리서치부터 페이지 완성까지 같은 형식으로 진행합니다.

A Claude Agent Skill that turns a product launch into a single, self-contained, Apple-style scrolling HTML brief (product → reactions → competition). Korean-first.

![preview](docs/preview.png)
<sub>미리보기는 이미지 자리표시 상태입니다. 실제 결과물에는 제조사 공식 이미지가 들어갑니다.</sub>

## 완성 예시

이 스킬로 만든 결과물입니다. 내려받아 브라우저로 열면 됩니다.

- [아이폰 듀오 출시 분석](https://github.com/Judy-0509/launch-brief/releases/latest/download/sample-iphone-duo.html) (스마트폰 · 폴더블)
- [갤럭시 탭 S12 울트라 출시 분석](https://github.com/Judy-0509/launch-brief/releases/latest/download/sample-galaxy-tab-s12-ultra.html) (태블릿)

<sub>예시 속 제품 이미지는 애플·삼성 뉴스룸의 보도용 이미지이며 저작권은 각 제조사에 있습니다. 분석 내용은 2026년 12월 14일 기준입니다.</sub>

## 무엇이 만들어지나

| 영역 | 내용 |
|---|---|
| 히어로 | 제품명, 카피, 가격·출시일, 대표 이미지, 핵심 사양 5개. 색은 발표 초대장에서 가져옴 |
| Executive Summary | 결론 한 문장 + 섹션 요약 카드 3개 |
| 01 제품 | 제품 사진 위 지시선 설명(콜아웃), 기능 카드 6개 |
| 02 반응 | 초기 리뷰어·소비자·국내 언론·해외 언론의 핵심 반응, 호평/엇갈림/우려 보드, **발표 첫날 기사 30건(국내 15·해외 15) 주제별 분석** |
| 03 경쟁 구도 | 판매·시장 데이터, 사양 비교표(★ 우위), 가격×무게 포지셔닝 차트 |

결과물은 폰트와 이미지를 모두 품은 **HTML 파일 하나**라서 메일 첨부, 사내 공유, 웹 게시가 모두 됩니다. 라이트/다크 모드와 모바일 화면을 지원합니다.

## 필요한 환경

- **Claude 앱(claude.ai·데스크톱)**: 설정에서 *코드 실행 및 파일 생성*과 *웹 검색*이 켜져 있어야 합니다.
- 또는 **Claude Code**: Python 3.10+ (스킬이 필요한 패키지를 설치합니다).
- 선택: 브라우저 도구(내장 브라우저, Claude in Chrome). 샌드박스에서 이미지 사이트 접근이 막힐 때 공식 이미지를 가져오는 데 씁니다.

## 설치

### A. Claude 앱 (claude.ai, 데스크톱)

1. [Releases](../../releases)에서 `launch-brief.zip`을 받습니다. (직접 만들려면 `python tools/package_skill.py` → `dist/launch-brief.zip`)
2. Claude에서 **Customize → Skills → 업로드**로 ZIP을 올리고 켭니다.
3. Team/Enterprise 조직이라면 관리자가 같은 ZIP을 조직 스킬로 올려 전원에게 배포할 수 있습니다.

### B. Claude Code (플러그인 마켓플레이스)

```bash
claude plugin marketplace add Judy-0509/launch-brief
claude plugin install launch-brief@launch-brief
```

세션 안에서는 `/launch-brief:launch-brief`로 직접 부를 수도 있습니다.

### C. Claude Code (스킬 폴더 복사)

```bash
git clone https://github.com/Judy-0509/launch-brief
cp -r launch-brief/skills/launch-brief ~/.claude/skills/
```

## 사용 예시

```
갤럭시 Z 플립8 출시 분석 만들어줘. 주 경쟁작은 레이저 울트라, 작성은 MI팀으로.
```
```
어제 발표된 애플워치 시리즈 12 반응 정리해서 HTML로 만들어줘. 메일 초안도.
```
```
우리 회사 신제품 X1 노트북 발표 분석. 경쟁작은 맥북 에어 M5, 갤럭시 북6 프로.
```

Claude는 범위(대상, 주 경쟁작, 기준일)를 한 번 확인한 뒤 리서치 → 언론 30건 코딩 → 이미지 → 빌드 → 스크린샷 검수 순서로 진행하고, 완성된 HTML 파일을 돌려줍니다.

## 구조

```
.claude-plugin/          Claude Code 플러그인·마켓플레이스 매니페스트
skills/launch-brief/     ← 스킬 본체 (이 폴더를 ZIP으로 올리면 claude.ai 스킬)
  SKILL.md               작업 순서와 원칙
  references/            리서치·언론 코딩, 이미지, JSON 필드, 문체·디자인 규칙
  assets/template.html   레이아웃·CSS·JS
  assets/fonts/          Pretendard (OFL)
  scripts/build.py       JSON + 이미지 → 단일 HTML
  scripts/shot.py        검수용 스크린샷 (Playwright)
  scripts/img_tools.py   배경 제거, 라벨선 제거, 썸네일
  examples/                 완성 예시 데이터 (아이폰 듀오, 갤럭시 탭 S12 울트라)
samples/                 완성 예시 HTML (Releases에 함께 첨부)
tools/package_skill.py   dist/launch-brief.zip 생성
```

## 직접 빌드해 보기

```bash
pip install jinja2 pillow fonttools brotli opencv-python-headless playwright
mkdir -p work/data && cd work
cp ../skills/launch-brief/examples/iphone-duo.json data/
python ../skills/launch-brief/scripts/build.py data/iphone-duo.json --placeholder
open out/iphone-duo.html
```

이미지는 저장소에 포함하지 않았습니다(제조사 저작물). `img/iphone-duo/`에 같은 이름의 이미지를 넣으면 자리표시 대신 실제 이미지로 빌드됩니다.

## 내 팀에 맞게 바꾸기

| 바꾸고 싶은 것 | 고칠 곳 |
|---|---|
| 문체, 용어, 색 의미, 메일 형식 | `references/style-guide.md` |
| 리서치 출처, 언론 코딩 기준 | `references/research.md` |
| 섹션·블록 구성 | 각 제품 JSON (`references/data-schema.md`) |
| 레이아웃·디자인 자체 | `assets/template.html` |

고친 뒤 `python tools/package_skill.py`로 ZIP을 다시 만들어 업로드하면 됩니다. 저장소에서는 `.claude-plugin/plugin.json`의 `version`을 올려 main에 푸시하면 GitHub Actions가 `v<버전>` Release를 만들고 ZIP을 붙입니다.

## 주의

- 스킬은 근거 없는 수치를 만들지 않도록 되어 있지만, 결과물의 사실관계는 공유 전에 직접 확인하세요.
- 제조사 이미지는 보도용 이미지와 출처 표기를 기준으로 쓰도록 안내합니다. 사내 외 공개 범위는 각자 판단하세요.

## 라이선스

코드와 문서: MIT. 폰트 Pretendard: SIL Open Font License 1.1 (`skills/launch-brief/assets/fonts/OFL.txt`).
