#!/usr/bin/env bash
# 이 저장소의 스킬을 에이전트 스킬 폴더에 연결한다.
# 기본은 심볼릭 링크라서 git pull 하면 설치한 스킬도 함께 갱신된다.
#
#   scripts/install.sh [--agent codex|claude|agents] [--dest DIR] [--copy] <skill>... | --all
set -euo pipefail

hub_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
agent="codex"
install_mode="link"
custom_dest=""
selected_skills=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --agent) agent="$2"; shift 2 ;;
    --dest) custom_dest="$2"; shift 2 ;;
    --copy) install_mode="copy"; shift ;;
    --all) for d in "$hub_root"/skills/*/; do selected_skills+=("$(basename "$d")"); done; shift ;;
    -h|--help) sed -n 2,6p "$0"; exit 0 ;;
    *) selected_skills+=("$1"); shift ;;
  esac
done

case "$agent" in
  codex) target_dir="$HOME/.codex/skills" ;;
  claude) target_dir="$HOME/.claude/skills" ;;
  agents) target_dir="$HOME/.agents/skills" ;;
  *) echo "알 수 없는 --agent 값: $agent (codex, claude, agents 중 선택)" >&2; exit 1 ;;
esac
if [[ -n "$custom_dest" ]]; then
  target_dir="$custom_dest"
fi

if [[ ${#selected_skills[@]} -eq 0 ]]; then
  echo "설치할 스킬 이름이나 --all 을 지정해 주세요. 사용 가능한 스킬:" >&2
  ls "$hub_root/skills" >&2
  exit 1
fi

mkdir -p "$target_dir"
for skill_name in "${selected_skills[@]}"; do
  source_dir="$hub_root/skills/$skill_name"
  dest_dir="$target_dir/$skill_name"
  if [[ ! -f "$source_dir/SKILL.md" ]]; then
    echo "건너뜀: $skill_name 스킬이 없습니다" >&2
    continue
  fi
  if [[ -e "$dest_dir" || -L "$dest_dir" ]]; then
    if [[ -L "$dest_dir" && "$(readlink -f "$dest_dir")" == "$(readlink -f "$source_dir")" ]]; then
      echo "이미 연결됨: $skill_name"
      continue
    fi
    echo "건너뜀: $dest_dir 가 이미 있습니다. 직접 지운 뒤 다시 실행해 주세요" >&2
    continue
  fi
  if [[ "$install_mode" == "copy" ]]; then
    cp -R "$source_dir" "$dest_dir"
  else
    ln -s "$source_dir" "$dest_dir"
  fi
  echo "설치함: $skill_name -> $dest_dir"
done
