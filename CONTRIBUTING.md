# 스킬 추가 방법

## 1. 스킬 폴더 만들기

`templates/skill-template`을 `skills/<스킬-이름>/`으로 복사합니다.

```bash
cp -R templates/skill-template skills/my-skill-name
```

폴더 이름과 SKILL.md의 `name`은 같아야 합니다. 이름에는 소문자, 숫자, 하이픈만 씁니다.

## 2. SKILL.md 작성하기

SKILL.md 맨 앞의 frontmatter에는 다음 값이 필요합니다.

| 필드 | 필수 | 내용 |
|---|---|---|
| `name` | 예 | 폴더 이름과 같은 스킬 이름 |
| `description` | 예 | 하는 일과 쓰는 상황 (1024자 이하) |
| `metadata.category` | 예 | `categories.json`에 있는 id 하나 |
| `metadata.owner` | 예 | 담당자 GitHub 아이디 |
| `metadata.status` | 예 | `experimental` 또는 `curated` |
| `metadata.version` | 아니오 | 예를 들어 `"0.1.0"` |
| `compatibility` | 아니오 | 필요한 패키지나 환경 |

새 스킬은 `experimental`로 올립니다. 다른 연구실 구성원이 써 보고 리뷰한 뒤 `curated`로 바꿉니다.

스킬 파일에 개인 절대 경로, API 키, 비공개 데이터를 넣지 않습니다.

## 3. 사용 예시 적기

스킬 폴더의 `examples.yaml`에 실제로 입력하는 요청 문장을 2~3개 적습니다. 카탈로그 페이지는 이 예시를 카드 안에 보여 주고, 사람들은 문장을 복사해 바로 써 볼 수 있습니다.

```yaml
- title: 대표 사용 상황
  prompt: |
    $my-skill-name 실제로 입력하는 요청 문장
  result: 스킬이 돌려주는 결과 한 문장 (선택)
```

예시는 선택 사항입니다. 하지만 예시가 있어야 다른 사람이 스킬을 언제 쓰는지 쉽게 이해합니다.

## 4. 카탈로그 갱신하기

```bash
pip install pyyaml
python scripts/build_catalog.py
```

이 스크립트는 모든 스킬의 형식을 검사합니다. 그다음 README 표, `site/catalog.json`, `site/catalog.js`, `.claude-plugin/marketplace.json`을 다시 만듭니다. PR을 올리면 GitHub Actions가 같은 검사를 다시 실행합니다.

## 5. PR 올리기

브랜치를 만들어 PR을 올립니다. 리뷰어 한 명 이상이 승인하면 main에 합칩니다.

## 카테고리 추가

새 카테고리가 필요하면 `categories.json`에 항목을 추가하는 PR을 따로 올립니다.
