# DSBA Skill Hub

DSBA 연구실에서 함께 쓰는 에이전트 스킬 저장소입니다. Codex, Claude Code처럼 [Agent Skills](https://agentskills.io/specification) 형식을 읽는 에이전트에서 쓸 수 있습니다.

스킬 하나는 `skills/` 아래 폴더 하나입니다. 폴더에는 필수 파일 `SKILL.md`와 필요한 `scripts/`, `references/`, `assets/`가 들어 있습니다.

## 설치

저장소를 받은 뒤 설치 스크립트로 원하는 스킬을 에이전트 스킬 폴더에 연결합니다. 기본 방식은 심볼릭 링크입니다. 그래서 `git pull`을 하면 설치한 스킬도 함께 갱신됩니다.

```bash
git clone https://github.com/DSBA-Lab/skill_hub.git
cd skill_hub

scripts/install.sh korean-clear-writing dsba-slide-deck     # Codex (~/.codex/skills)
scripts/install.sh --agent claude --all                     # Claude Code (~/.claude/skills)
scripts/install.sh --agent agents --copy paper-main-figure  # ~/.agents/skills 에 복사
```

Claude Code에서는 플러그인 마켓플레이스로도 설치할 수 있습니다. 플러그인은 카테고리마다 하나씩 있습니다.

```text
/plugin marketplace add DSBA-Lab/skill_hub
/plugin install dsba-presentation@dsba-skill-hub
```

## 스킬 목록

상태가 `curated`인 스킬은 연구실 리뷰를 거쳤습니다. `experimental`인 스킬은 아직 시험 중입니다. 아래 표는 `scripts/build_catalog.py`가 자동으로 만듭니다. 직접 고치지 마세요.

카탈로그 페이지(https://dsba-lab.github.io/skill_hub/)에서는 검색, 카테고리 필터, 스킬별 사용 예시를 볼 수 있습니다.

<!-- CATALOG:START -->

### 연구 조사 (research)

| 스킬 | 설명 | 예시 | 상태 | 담당 |
|---|---|---|---|---|
| [ai-journal-reviewer](skills/ai-journal-reviewer/SKILL.md) | Review a supplied AI manuscript for peer-review feedback, evidence quality, or submission integrity. | [3개](skills/ai-journal-reviewer/examples.yaml) | experimental | @crimama |
| [project-paper-research](skills/project-paper-research/SKILL.md) | Find and synthesize academic papers for a project's research question or method decision. | [2개](skills/project-paper-research/examples.yaml) | experimental | @crimama |

### 실험 (experiment)

| 스킬 | 설명 | 예시 | 상태 | 담당 |
|---|---|---|---|---|
| [fmad-experiment-protocol](skills/fmad-experiment-protocol/SKILL.md) | Implement or evaluate an FMAD method with a controlled, reproducible comparison. | [2개](skills/fmad-experiment-protocol/examples.yaml) | experimental | @crimama |

### 글쓰기 (writing)

| 스킬 | 설명 | 예시 | 상태 | 담당 |
|---|---|---|---|---|
| [korean-clear-writing](skills/korean-clear-writing/SKILL.md) | 한국어 설명, 답변, 보고서 또는 기존 문장을 ASD-STE100의 명료성 원칙에 따라 작성하거나 다듬는다. 쉽고 직관적인 한국어, 짧고 분명한 문장, 일관된 용어를 요청할 때 사용한다. 정비 매뉴얼 형식이나 공식 STE 준수 검증을 요구하는 스... | [2개](skills/korean-clear-writing/examples.yaml) | curated | @crimama |

### 발표와 그림 (presentation)

| 스킬 | 설명 | 예시 | 상태 | 담당 |
|---|---|---|---|---|
| [dsba-slide-deck](skills/dsba-slide-deck/SKILL.md) | 연구·과제 발표자료(PPT)를 DSBA 템플릿 디자인 언어와 "결론이 먼저 보이는" 문장 규칙으로 만들거나 고칠 때 사용. 프로젝트·주제와 무관하게 적용 — 진행 보고, 월간/외부 회의, 교수님 보고, 실험 결과 보고, 여러 발표자 자료 통합, ... | [3개](skills/dsba-slide-deck/examples.yaml) | curated | @crimama |
| [paper-main-figure](skills/paper-main-figure/SKILL.md) | 논문의 방법론을 읽고 핵심 기여와 데이터 흐름을 설명하는 메인 Figure의 이미지 생성 프롬프트를 작성한다. Method 절, 방법 요약 또는 파일 경로와 함께 호출하며, 레퍼런스 스타일과 나중에 넣을 정확한 수식, 수치, 실험 자산을 반영한다. | [2개](skills/paper-main-figure/examples.yaml) | experimental | @crimama |

<!-- CATALOG:END -->

## 스킬 추가

[CONTRIBUTING.md](CONTRIBUTING.md)를 참고해 주세요.

## 저장소 구조

```text
skills/<name>/SKILL.md        스킬 본문과 메타데이터
skills/<name>/examples.yaml   카탈로그에 보일 사용 예시 (선택)
categories.json               카테고리 목록
scripts/build_catalog.py      형식 검사와 카탈로그 생성
scripts/install.sh            스킬 설치
site/                         카탈로그 웹 페이지 (GitHub Pages)
.claude-plugin/               Claude Code 플러그인 마켓플레이스 (자동 생성)
templates/skill-template/     새 스킬 템플릿
```
