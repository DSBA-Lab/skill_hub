window.SKILL_CATALOG = {
  "repo": "DSBA-Lab/skill_hub",
  "categories": [
    {
      "id": "research",
      "name": "연구 조사",
      "description": "논문 검색, 문헌 정리, 원고 리뷰"
    },
    {
      "id": "experiment",
      "name": "실험",
      "description": "실험 설계, 실행, 평가"
    },
    {
      "id": "writing",
      "name": "글쓰기",
      "description": "논문 원고, 보고서, 한국어 문장"
    },
    {
      "id": "presentation",
      "name": "발표와 그림",
      "description": "발표자료, 논문 Figure"
    },
    {
      "id": "dev",
      "name": "개발",
      "description": "코드 작성, 리뷰, 서버와 도구"
    },
    {
      "id": "lab-ops",
      "name": "연구실 운영",
      "description": "세미나, 행정, 연구실 규칙"
    }
  ],
  "skills": [
    {
      "name": "ai-journal-reviewer",
      "description": "Review a supplied AI manuscript for peer-review feedback, evidence quality, or submission integrity.",
      "category": "research",
      "status": "experimental",
      "owner": "crimama",
      "version": "0.1.0",
      "compatibility": "",
      "path": "skills/ai-journal-reviewer",
      "files": [
        "SKILL.md",
        "agents/openai.yaml",
        "examples.yaml",
        "references/review-checklist.md",
        "scripts/screen_pdf_integrity.py"
      ],
      "examples": [
        {
          "title": "저널 리뷰 작성",
          "prompt": "$ai-journal-reviewer manuscript.pdf를 저널 리뷰 형식으로 검토해 줘.",
          "result": "요약, 강점, 심각한 순서의 주요 문제, 사소한 의견, 저자에게 할 질문을 쪽, 표, 그림 위치와 함께 줍니다."
        },
        {
          "title": "숨은 지시문 확인",
          "prompt": "$ai-journal-reviewer 이 PDF에 AI 리뷰어를 겨냥한 숨은 지시문(prompt injection)이 있는지 확인해 줘.",
          "result": "포함된 검사 스크립트로 PDF를 살펴보고, 증거 없음, 의심되나 불확실, 조작 증거 중 하나로 판정합니다."
        },
        {
          "title": "빠르게 읽기",
          "prompt": "$ai-journal-reviewer paper.pdf를 빠르게 읽고 핵심 기여와 가장 큰 약점만 알려 줘.",
          "result": "한 문단 요약, 주장한 기여, 가장 강한 근거, 주요 약점을 짧게 줍니다."
        }
      ]
    },
    {
      "name": "dsba-slide-deck",
      "description": "연구·과제 발표자료(PPT)를 DSBA 템플릿 디자인 언어와 \"결론이 먼저 보이는\" 문장 규칙으로 만들거나 고칠 때 사용. 프로젝트·주제와 무관하게 적용 — 진행 보고, 월간/외부 회의, 교수님 보고, 실험 결과 보고, 여러 발표자 자료 통합, 슬라이드 축약·재구성·appendix 이동, 리드·bullet 다듬기, 디자인 통일, 쪽번호·참조 갱신, PDF 변환. \"발표자료\", \"슬라이드\", \"PPT\", \"통합본\", \"보고 자료\", \"디자인 통일\" 요청에 적용.",
      "category": "presentation",
      "status": "curated",
      "owner": "crimama",
      "version": "0.1.0",
      "compatibility": "",
      "path": "skills/dsba-slide-deck",
      "files": [
        "SKILL.md",
        "assets/dsba_logo.png",
        "assets/template.pptx",
        "examples.yaml",
        "reference/design_spec.md",
        "reference/figures.md",
        "reference/profiles/etri_monthly.md",
        "reference/workflow.md",
        "reference/writing_guide.md",
        "render/99-nanum-alias.conf",
        "render/Dockerfile",
        "render/contact_sheet.py",
        "render/render.sh",
        "scripts/check_deck.py",
        "scripts/deck_ops.py",
        "scripts/deck_style.py",
        "scripts/figure_style.py",
        "scripts/normalize.py"
      ],
      "examples": [
        {
          "title": "실험 결과로 보고 자료 만들기",
          "prompt": "$dsba-slide-deck results.md에 정리한 이번 주 실험 결과로 교수님 보고용 발표자료 5장을 만들어 줘.\n장마다 결론 문장이 먼저 보이게 해 줘.",
          "result": "DSBA 템플릿으로 새 PPTX를 만들고, 렌더한 화면으로 글자 넘침과 배치를 확인합니다."
        },
        {
          "title": "여러 발표자 자료 통합",
          "prompt": "$dsba-slide-deck a.pptx, b.pptx, c.pptx를 하나로 합쳐 줘.\n디자인, 글꼴, 쪽번호를 DSBA 템플릿에 맞춰 통일해 줘.",
          "result": "슬라이드를 한 파일로 모으고 글꼴, 표 스타일, 쪽번호, 쪽 참조를 맞춥니다. 이전 파일은 Backup 폴더로 옮깁니다."
        },
        {
          "title": "수정 없이 검토만 받기",
          "prompt": "$dsba-slide-deck report_v3.pptx를 검토만 해 줘. 파일은 고치지 말고,\n서브타이틀이 결론 문장인지와 근거 없는 숫자가 있는지 봐 줘.",
          "result": "장별 문제와 고칠 문구만 제안합니다. 파일은 바꾸지 않습니다."
        }
      ]
    },
    {
      "name": "fmad-experiment-protocol",
      "description": "Implement or evaluate an FMAD method with a controlled, reproducible comparison.",
      "category": "experiment",
      "status": "experimental",
      "owner": "crimama",
      "version": "0.1.0",
      "compatibility": "",
      "path": "skills/fmad-experiment-protocol",
      "files": [
        "SKILL.md",
        "agents/openai.yaml",
        "examples.yaml",
        "references/final-evaluation.md"
      ],
      "examples": [
        {
          "title": "기준 방법과 같은 조건으로 비교",
          "prompt": "$fmad-experiment-protocol 제안 방법을 기준 방법과 같은 데이터, 전처리, 지표로 비교해 줘. 시드는 3개로 해 줘.",
          "result": "가설, 비교 대상, 지표, 데이터 분할, 예산, 멈출 조건을 먼저 정한 뒤 같은 조건에서 실험하고 결과를 보고합니다."
        },
        {
          "title": "Ablation 공정성 점검",
          "prompt": "$fmad-experiment-protocol 이 ablation 결과가 공정한 비교인지 점검해 줘.\n백본이나 학습하는 파라미터가 바뀐 부분이 있는지 봐 줘.",
          "result": "조건이 어긋난 곳과 정답 정보가 학습이나 방법 선택에 새어 들어간 곳이 있는지 찾아 알려 줍니다."
        }
      ]
    },
    {
      "name": "korean-clear-writing",
      "description": "한국어 설명, 답변, 보고서 또는 기존 문장을 ASD-STE100의 명료성 원칙에 따라 작성하거나 다듬는다. 쉽고 직관적인 한국어, 짧고 분명한 문장, 일관된 용어를 요청할 때 사용한다. 정비 매뉴얼 형식이나 공식 STE 준수 검증을 요구하는 스킬은 아니다.",
      "category": "writing",
      "status": "curated",
      "owner": "crimama",
      "version": "0.1.0",
      "compatibility": "",
      "path": "skills/korean-clear-writing",
      "files": [
        "SKILL.md",
        "agents/openai.yaml",
        "examples.yaml"
      ],
      "examples": [
        {
          "title": "실험 결과 문단 다듬기",
          "prompt": "$korean-clear-writing 이 문장을 쉽게 고쳐 줘. 수치와 조건은 그대로 둬.\n\"앙상블 구성의 적용에 따라 운영 단계에서 복수 모델 추론이 요구됩니다.\"",
          "result": "예: \"이 앙상블은 추론할 때 모델 3개를 실행합니다. 세 모델의 이상 점수를 평균합니다.\""
        },
        {
          "title": "보고 메일 정리",
          "prompt": "$korean-clear-writing 교수님께 보낼 진행 보고 메일을 짧고 분명한 문장으로 고쳐 줘.",
          "result": "결론을 먼저 쓰고, 한 문장에 한 내용만 두며, 같은 개념에는 같은 용어를 씁니다."
        }
      ]
    },
    {
      "name": "paper-main-figure",
      "description": "논문의 방법론을 읽고 핵심 기여와 데이터 흐름을 설명하는 메인 Figure의 이미지 생성 프롬프트를 작성한다. Method 절, 방법 요약 또는 파일 경로와 함께 호출하며, 레퍼런스 스타일과 나중에 넣을 정확한 수식, 수치, 실험 자산을 반영한다.",
      "category": "presentation",
      "status": "experimental",
      "owner": "crimama",
      "version": "0.1.0",
      "compatibility": "",
      "path": "skills/paper-main-figure",
      "files": [
        "SKILL.md",
        "agents/openai.yaml",
        "examples.yaml",
        "references/prompt-example.md"
      ],
      "examples": [
        {
          "title": "Method 절로 메인 Figure 프롬프트 쓰기",
          "prompt": "$paper-main-figure paper/method.tex의 Method 절을 읽고 메인 Figure 프롬프트를 써 줘.\n두 단 폭이고, 전체 배치는 ref_layout.png를 참고해 줘.",
          "result": "이미지 생성기에 붙여 넣을 영어 프롬프트 하나와, 나중에 직접 넣을 수식과 수치 목록을 줍니다."
        },
        {
          "title": "방법 요약만 있을 때",
          "prompt": "$paper-main-figure 아래 방법 요약으로 Figure 프롬프트를 만들어 줘.\n수식과 실험 수치는 나중에 넣을 자리만 비워 둬.\n(방법 요약 붙여 넣기)",
          "result": "입력부터 출력까지의 흐름과 핵심 차이를 그림 배치로 옮기고, 비워 둘 자리의 위치와 크기를 지정합니다."
        }
      ]
    },
    {
      "name": "project-paper-research",
      "description": "Find and synthesize academic papers for a project's research question or method decision.",
      "category": "research",
      "status": "experimental",
      "owner": "crimama",
      "version": "0.1.0",
      "compatibility": "",
      "path": "skills/project-paper-research",
      "files": [
        "SKILL.md",
        "agents/openai.yaml",
        "examples.yaml"
      ],
      "examples": [
        {
          "title": "주제별 논문 비교표",
          "prompt": "$project-paper-research 궤적 이상 탐지에서 POI 정보를 쓰는 최근 논문을 찾아 비교표로 정리해 줘.",
          "result": "논문마다 제목, 연도, 학회 또는 프리프린트 여부, 링크, 우리 과제와의 관련성을 표로 정리합니다."
        },
        {
          "title": "방법 결정을 위한 근거 찾기",
          "prompt": "$project-paper-research 우리 방법에서 메모리 뱅크 대신 프로토타입을 쓰려고 해.\n이 선택을 뒷받침하거나 반대하는 논문이 있는지 찾아 줘.",
          "result": "논문의 실제 실험 조건과 근거를 비교하고, 우리 과제로 옮길 때의 한계를 따로 적습니다."
        }
      ]
    }
  ]
};
