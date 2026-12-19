#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用多模态大模型读取/识别图片。支持 DeepSeek 与 Google Gemini 两个 provider。

DeepSeek  (OpenAI 兼容接口，模型 deepseek-v4-flash-vision-exp)
Gemini    (Google AI Studio REST API，默认模型 gemini-3.6-flash)

用法:
    python read_image.py <image_path> [提示词] [--provider deepseek|gemini] [--model ...]

凭证（优先级：--api-key > 环境变量 > 项目 .env 文件）:
    DeepSeek:  DEEPSEEK_API_KEY
    Gemini:    GEMINI_API_KEY

示例:
    # 用 DeepSeek 读图
    python read_image.py ./demo.png "这张图里有什么？"

    # 用 Gemini 读图（默认模型 gemini-3.6-flash）
    python read_image.py ./demo.png "这张图里有什么？" --provider gemini

    # 指定 Gemini 具体模型
    python read_image.py ./demo.png "分析一下" --provider gemini --model gemini-3.6-flash

依赖:
    pip install requests   (仅此一个，无需 SDK)
"""

import argparse
import base64
import mimetypes
import os
import re
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    sys.exit("缺少依赖 requests，请先运行: pip install requests")


# ---------------------------------------------------------------------------
# 配置
# ---------------------------------------------------------------------------
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_DEFAULT_MODEL = "deepseek-v4-flash-vision-exp"

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
GEMINI_DEFAULT_MODEL = "gemini-3.6-flash"

PROJECT_DIR = Path(__file__).resolve().parent


def load_env_file():
    """加载项目根目录的 .env（若存在）。不会覆盖已经存在的环境变量。"""
    env_path = PROJECT_DIR / ".env"
    if not env_path.is_file():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def get_key(name: str, cli_value: str | None = None) -> str:
    load_env_file()
    key = cli_value or os.environ.get(name)
    if not key:
        raise RuntimeError(
            f"缺少 {name}：请在项目 .env、环境变量中设置，或用 --api-key 传入。"
        )
    return key.strip()


def image_to_data_url(path: str) -> str:
    """把本地图片转成 base64 data URL。"""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"图片文件不存在: {path}")

    mime, _ = mimetypes.guess_type(str(p))
    if mime is None or not mime.startswith("image/"):
        mime = "image/png"  # 兜底

    with open(p, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"


# ---------------------------------------------------------------------------
# DeepSeek（OpenAI 兼容）
# ---------------------------------------------------------------------------
def read_deepseek(
    image_path: str,
    prompt: str,
    api_key: str | None = None,
    model: str = DEEPSEEK_DEFAULT_MODEL,
    temperature: float = 0.3,
    max_tokens: int = 1024,
) -> str:
    key = get_key("DEEPSEEK_API_KEY", api_key)
    data_url = image_to_data_url(image_path)

    url = f"{DEEPSEEK_BASE_URL}/chat/completions"
    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            }
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False,
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=180)
    if resp.status_code != 200:
        raise RuntimeError(f"DeepSeek API 请求失败 (HTTP {resp.status_code}): {resp.text}")

    data = resp.json()
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise RuntimeError(f"DeepSeek 响应格式异常: {data}")


# ---------------------------------------------------------------------------
# Gemini（Google AI Studio REST，无需 SDK）
# ---------------------------------------------------------------------------
def read_gemini(
    image_path: str,
    prompt: str,
    api_key: str | None = None,
    model: str = GEMINI_DEFAULT_MODEL,
    temperature: float = 0.3,
    max_tokens: int = 1024,
) -> str:
    key = get_key("GEMINI_API_KEY", api_key)
    data_url = image_to_data_url(image_path)

    # 把 data URL 拆成 mime + base64 给 Gemini 用
    mime, _, b64 = data_url.partition(";base64,")
    mime = mime.replace("data:", "")

    url = f"{GEMINI_BASE_URL}/models/{model}:generateContent?key={key}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "model": f"models/{model}",
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": mime, "data": b64}},
                ],
            }
        ],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
        },
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=180)
    if resp.status_code != 200:
        raise RuntimeError(f"Gemini API 请求失败 (HTTP {resp.status_code}): {resp.text}")

    data = resp.json()
    try:
        parts = data["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts)
    except (KeyError, IndexError, TypeError):
        raise RuntimeError(f"Gemini 响应格式异常: {data}")


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(
        description="使用多模态大模型读取/识别图片（DeepSeek / Gemini）"
    )
    parser.add_argument("image", help="本地图片路径")
    parser.add_argument("prompt", nargs="?", default="请描述这张图片。",
                        help="提示词（默认：请描述这张图片。）")
    parser.add_argument("--provider", choices=["deepseek", "gemini"], default="deepseek",
                        help="选择模型提供商（默认 deepseek）")
    parser.add_argument("--api-key", default=None, help="API Key（覆盖 .env/环境变量）")
    parser.add_argument("--model", default=None,
                        help="模型名（按 provider 有默认值）")
    parser.add_argument("--temperature", type=float, default=0.3)
    parser.add_argument("--max-tokens", type=int, default=1024)

    args = parser.parse_args()

    model = args.model
    try:
        if args.provider == "gemini":
            model = model or GEMINI_DEFAULT_MODEL
            answer = read_gemini(
                image_path=args.image,
                prompt=args.prompt,
                api_key=args.api_key,
                model=model,
                temperature=args.temperature,
                max_tokens=args.max_tokens,
            )
        else:
            model = model or DEEPSEEK_DEFAULT_MODEL
            answer = read_deepseek(
                image_path=args.image,
                prompt=args.prompt,
                api_key=args.api_key,
                model=model,
                temperature=args.temperature,
                max_tokens=args.max_tokens,
            )
        print(f"# [{args.provider}] {model}")
        print("=" * 60)
        print(answer)
    except Exception as e:
        print(f"[错误] {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
