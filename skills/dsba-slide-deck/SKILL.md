---
name: dsba-slide-deck
description: 연구·과제 발표자료(PPT)를 DSBA 템플릿 디자인 언어와 "결론이 먼저 보이는" 문장 규칙으로 만들거나 고칠 때 사용. 프로젝트·주제와 무관하게 적용 — 진행 보고, 월간/외부 회의, 교수님 보고, 실험 결과 보고, 여러 발표자 자료 통합, 슬라이드 축약·재구성·appendix 이동, 리드·bullet 다듬기, 디자인 통일, 쪽번호·참조 갱신, PDF 변환. "발표자료", "슬라이드", "PPT", "통합본", "보고 자료", "디자인 통일" 요청에 적용.
metadata:
  category: presentation
  owner: crimama
  status: curated
  version: "0.1.0"
---

# 연구 발표자료 (DSBA 템플릿 디자인 언어)

어떤 프로젝트의 발표자료에도 쓰는 범용 스킬이다. 작업 전에 문서를 읽는다. 그림을 넣는 장이면 네 번째 문서도 읽는다.
- `reference/design_spec.md` — 틀·색·글꼴·표·하단 영역·구분 페이지의 수치, 쓰지 않는 장식
- `reference/writing_guide.md` — 제목·서브타이틀·bullet 문장 규칙, 장 유형별 패턴(문제 해결·성능·방법), 덱 구성
- `reference/workflow.md` — 버전 관리(vN·Backup), 안전한 편집 절차, 여러 발표자 자료 통합, 실제로 겪은 함정
- `reference/figures.md` — 그림+해설 배치, 그림 다시 그리기(래스터 글자·저해상도), 그림 제작 규칙, 출처

특정 과제에 정해진 형식이 있으면 `reference/profiles/`에서 고른다(예: `etri_monthly.md` = ETRI 월간·최종 보고).
새 과제에서 형식이 굳어지면 같은 폴더에 프로필(구조·파트 이름·표 형식·근거 위치·확인 대상)을 추가한다.

**기준 덱**: `Project_ETRI_TAD_2026/knowledge_graph/Docs/1125/2026-11-25_ETRI_월간_최종보고_검토반영_v40.pptx`(37쪽).
사용자가 한 장씩 고쳐 확정한 형식이 기본 틀이다. 이전 형식(❖ 리드 + 16pt detail)은 `lead_style='lead'`로 남아 있다.

## 핵심 원칙

1. **새 디자인을 만들지 않는다.** 템플릿 틀(섹션 라벨·제목·`※` 서브타이틀·• bullet·하단 소제목+남색 밑줄·각주·쪽번호)과
   템플릿 표 스타일만 쓴다. 카드·pill·chevron·숫자 타일·색 띠 상자·원형 번호 같은 장식은 "AI스럽다"로 거부된 패턴이다.
2. **결론이 먼저 보이게.** 제목 = 이 장의 주제·영역, 서브타이틀 = `※ 결론 문장`, bullet 2–3줄 = 그 근거.
   API·기능 개선 장은 제목에 영역(입력 변환·학습·추론·배포·승인), 서브타이틀에 구체적 작업을 쓴다.
3. **하단 영역은 구획이 보이게.** 소제목(17pt Bold 남색)+남색 밑줄로 시작한다.
   그림 장은 그림 위에만 소제목, 오른쪽은 소제목 없이 그림 해설 bullet. 그림 없는 비교는 두 칸, 칸마다 소제목+bullet.
   문제를 고친 장은 `문제 | 원인 | 해결 | 효과` 표. "라벨 한 줄 + 설명 한 줄" 묶음을 쌓지 않는다.
4. **수치 나열이 아니라 해석, 억지 라벨 금지.** bullet은 굵은 핵심어가 든 짧은 명사형 문장(`**오탐 구간**은 …`).
   모든 줄을 `라벨: 내용`으로 만들지 않는다. 슬라이드 문장은 "합니다"체를 쓰지 않는다.
5. **쉬운 말, 정의는 캡션에.** 내부 용어 대신 보이는 현상으로 쓴다(`GIL 경쟁` → `작업자를 늘려도 그대로`,
   `비중첩 경보 구간` → `오탐 구간`). 지표 정의(`정답 구간: …`)는 MetricNote 첫 줄, 출처는 둘째 줄.
6. **근거 없는 숫자를 만들지 않고, 최신 측정을 쓴다.** 원 자료(보고서·코드·공개 위키·발표자 노트)에서만 인용하고
   위치를 노트에 단다. 같은 지표의 새 버전 측정이 있으면 바꾸고 버전·조건을 적는다. 근거를 못 찾은 항목은 표에 넣지 않고 노트에 둔다.
7. **사용자 파일을 보호한다.** 매번 새 파일 `…_vN.pptx`로 저장하고 이전 버전은 `Backup/`으로 옮긴다.
   시작 전에 최신 vN이 마지막으로 만든 파일과 같은지(`cmp`) 확인하고, 다르면 사용자 편집본을 기준으로 이어서 고친다.
8. **요청 범위를 지킨다.** 질문("이건 무슨 뜻이야?")에는 설명과 문구 제안만 하고 고치지 않는다.
   "바로 작업은 하지 마", "검토만"이면 진단만 제시한다. 수정 요청이면 고친 뒤 렌더로 확인한다.
9. **그림은 원 자료에서 가져온다.** 래스터 그림 안 글자(범례·주석)는 고칠 수 없으므로 같은 수치·색·구도로 다시 그린다.
   흐린 그림은 원본 폴더의 고해상도 파일을 먼저 찾고, 없으면 같은 구도로 2배 해상도로 다시 그린다.

## 빠른 사용

`SK` = 이 SKILL.md가 있는 폴더. Claude Code는 `~/.claude/skills/dsba-slide-deck`, Codex는 `~/.codex/skills/dsba-slide-deck`
(같은 폴더를 가리키는 링크). 스크립트는 자기 위치 기준으로 템플릿·로고를 찾으므로 어느 쪽 경로로 불러도 된다.

```python
import os, sys; SK = os.path.expanduser('~/.claude/skills/dsba-slide-deck')   # Codex: ~/.codex/skills/dsba-slide-deck
sys.path.insert(0, os.path.join(SK, 'scripts'))
from deck_style import new_deck, frame_slide, table, area_heading, area_bullets, figure_area, two_columns, \
    section_divider, figure, bullets, figure_slide, figure_side, figure_pair, figure_box
from figure_style import slide_figure, save_png, label_colors, PALETTE          # 그림 제작 (matplotlib)
from deck_ops import backup, install, set_lines, shape, copy_slide, clone_slide, clone_shape, move_slide, reorder, \
    renumber_pages, remap_page_refs, set_sections, sections_of, push_body_below, fix_table_ids, \
    add_table_row, add_table_column
from normalize import normalize_slide, normalize_fonts                         # 외부 슬라이드 통일
```

- 새 덱: `prs = new_deck()` (DSBA 템플릿) 또는 `new_deck('기존팀덱.pptx')` (그 덱의 마스터 재사용).
- 본문 장: `s, top = frame_slide(prs, section='02. …', title='영역', lead='결론 문장', detail=['**핵심어** …', …], note=['정의', '출처'], page=n)`
  → `top`(3.15)에서 하단 영역을 만든다.
  - 그림+해설: `figure_area(s, png, '그림 소제목', ['**A** …', '**B** …'])`
  - 두 칸 비교: `two_columns(s, ('10월: …', [...]), ('11월: …', [...]))`
  - 표: `table(s, .78, top, cols, ['문제','원인','해결','효과'], rows, size=14)` (줄바꿈 없는 최대 크기, ≤14pt)
  - 직접 배치: `y = area_heading(s, '소제목', x, top, w)` → `area_bullets(s, lines, x, y, w)`
- 구분 페이지: `section_divider(prs, [('01','개요','3쪽'), …], current='03', page=n)` (목차 + 현재 섹션 강조)
- 검사: `python $SK/scripts/check_deck.py out.pptx --refs` (BLOCK이 있으면 저장 금지)
- 렌더: `$SK/render/render.sh out.pptx <dir> 60 [first] [last]` → 바뀐 장의 PNG를 직접 연다(이미지 보기 도구).
  작은 글씨·흐림은 `pdftoppm -r 150`으로 해당 쪽만 확대해 본다.
- PDF: render.sh가 만든 `deck.pdf`를 덱 이름(`…_vN.pdf`)으로 복사.

## 완료 보고

사용자의 언어로 짧게: 무엇을 어느 쪽에서 어떻게 바꿨는지(필요하면 전후 표), 바뀐 참조·쪽번호, 저장한 vN과 Backup 이동,
검사·렌더 결과, 근거를 못 찾았거나 확인이 필요한 항목, 사용자 편집 중 확인이 필요한 부분(예: 지워진 숫자).
