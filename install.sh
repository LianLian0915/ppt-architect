#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="ppt-architect"
AGY_SKILLS_BASE="${AGY_SKILLS_DIR:-$HOME/.gemini/config/skills}"
CODEX_SKILLS_BASE="${CODEX_HOME:-$HOME/.codex}/skills"

usage() {
  cat <<EOF
用法: ./install.sh [选项]

选项:
  --agy         全局安装到 Google Antigravity ($AGY_SKILLS_BASE/$SKILL_NAME)
  --codex       全局安装到 OpenAI Codex CLI ($CODEX_SKILLS_BASE/$SKILL_NAME)
  --project     安装到当前工作目录 (.agent/skills/$SKILL_NAME 与 .codex/skills/$SKILL_NAME)
  --all         同时全局安装到 Antigravity 与 Codex（默认）
  -h, --help    显示帮助信息

环境变量覆盖:
  AGY_SKILLS_DIR   自定义 Antigravity 全局技能目录（默认: ~/.gemini/config/skills）
  CODEX_HOME       自定义 Codex 主目录（默认: ~/.codex）
EOF
}

install_to() {
  local target_dir="$1"
  mkdir -p "$target_dir/references" "$target_dir/assets" "$target_dir/scripts"
  cp "$SCRIPT_DIR/SKILL.md" "$target_dir/SKILL.md"
  cp "$SCRIPT_DIR/README.md" "$target_dir/README.md"
  cp "$SCRIPT_DIR/TODOList.md" "$SCRIPT_DIR/DESIGN.md" "$SCRIPT_DIR/requirements.txt" "$target_dir/"
  local folder
  for folder in references assets schemas preferences; do
    mkdir -p "$target_dir/$folder"
    cp -R "$SCRIPT_DIR/$folder/." "$target_dir/$folder/"
  done
  mkdir -p "$target_dir/tests"
  cp "$SCRIPT_DIR/tests/"*.json "$target_dir/tests/"
  cp "$SCRIPT_DIR/scripts/"*.py "$target_dir/scripts/"
  chmod +x "$target_dir/scripts/"*.py
  echo "[OK] 已安装 $SKILL_NAME (0.17.0) 到: $target_dir"
}

MODE="${1:---all}"

case "$MODE" in
  --agy)
    install_to "$AGY_SKILLS_BASE/$SKILL_NAME"
    ;;
  --codex)
    install_to "$CODEX_SKILLS_BASE/$SKILL_NAME"
    ;;
  --project)
    install_to "$(pwd)/.agent/skills/$SKILL_NAME"
    install_to "$(pwd)/.codex/skills/$SKILL_NAME"
    ;;
  --all)
    install_to "$AGY_SKILLS_BASE/$SKILL_NAME"
    install_to "$CODEX_SKILLS_BASE/$SKILL_NAME"
    ;;
  -h|--help)
    usage
    exit 0
    ;;
  *)
    echo "未知参数: $MODE"
    usage
    exit 1
    ;;
esac

echo "安装完成！重启或新建会话即可使用 $SKILL_NAME 技能。"
