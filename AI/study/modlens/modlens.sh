#!/usr/bin/env bash
# ModLens 便捷启动：自动从项目 .env 加载 GEMINI_API_KEY，再透传参数
set -euo pipefail

# 定位到脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${SCRIPT_DIR}/../.env"

# 宿主 ~/.npm 可能混有 root 文件导致 EPERM，这里落到可写的本地缓存
CACHE_DIR="${SCRIPT_DIR}/../.npm-cache"
mkdir -p "$CACHE_DIR"

# 加载 .env 中的 GEMINI_API_KEY（若尚未在环境中设置）
if [[ -z "${GEMINI_API_KEY:-}" && -f "$ENV_FILE" ]]; then
  while IFS='=' read -r k v; do
    [[ "$k" == "GEMINI_API_KEY" ]] && GEMINI_API_KEY="${v//\"/}"
  done < "$ENV_FILE"
  export GEMINI_API_KEY
fi

if [[ -z "${GEMINI_API_KEY:-}" ]]; then
  echo "[modlens] 未找到 GEMINI_API_KEY，请在 .env 或环境变量中设置" >&2
  exit 1
fi

exec npx --yes --cache "$CACHE_DIR" --package @liustack/modlens@3.25.3 modlens "$@"
