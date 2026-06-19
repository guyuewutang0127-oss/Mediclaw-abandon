#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MediClaw 单章命令行 MVP：compile（Main → Summary）与 ask（Summary → 问答）。

终端示例：
  cd MediClaw
  set PROJECT_ROOT=%CD%
  python scripts/run_chapter.py ask --summary examples/01_导论_复习资料_优化版.md --question "什么是阴阳学说？"
  python scripts/run_chapter.py compile --main "../医学书/内科学（第10版）/拆分文件/21. 内科学（第10版）_part1.md" --out data/summary/内科学/part1.md
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import textwrap
from pathlib import Path

import requests

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from paths import ensure_data_dirs, get_project_root, resolve_path  # noqa: E402

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:8b")
COMPILE_MAX_CHARS = int(os.getenv("MEDICLAW_COMPILE_MAX_CHARS", "12000"))
ASK_MAX_CHARS = int(os.getenv("MEDICLAW_ASK_MAX_CHARS", "8000"))


def load_prompt(name: str) -> str:
    path = resolve_path("prompts", name)
    if not path.is_file():
        raise FileNotFoundError(f"找不到 Prompt: {path}")
    return path.read_text(encoding="utf-8")


def read_text_file(path: Path, max_chars: int | None = None) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"找不到文件: {path}")
    text = path.read_text(encoding="utf-8", errors="replace")
    if max_chars and len(text) > max_chars:
        text = text[:max_chars] + "\n\n...(内容已截断，仅供 MVP 演示)..."
    return text


def call_ollama(prompt: str, system: str = "", timeout: int = 180) -> str:
    url = f"{OLLAMA_HOST.rstrip('/')}/api/generate"
    full_prompt = f"{system}\n\n{prompt}".strip() if system else prompt
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": full_prompt,
        "stream": False,
        "options": {"temperature": 0.3, "num_predict": 2048},
    }
    try:
        resp = requests.post(url, json=payload, timeout=timeout)
        resp.raise_for_status()
        return resp.json().get("response", "").strip()
    except requests.ConnectionError as exc:
        raise RuntimeError(
            f"无法连接 Ollama ({OLLAMA_HOST})，请确认服务已启动且已拉取模型 {OLLAMA_MODEL}"
        ) from exc


def call_openai_compatible(prompt: str, system: str, api_key: str, base_url: str, model: str) -> str:
    url = f"{base_url.rstrip('/')}/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    payload = {"model": model, "messages": messages, "temperature": 0.3}
    resp = requests.post(url, headers=headers, json=payload, timeout=180)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"].strip()


def llm_complete(user_prompt: str, system_prompt: str, prefer_kimi: bool = False) -> str:
    api_key = os.getenv("KIMI_API_KEY") or os.getenv("OPENAI_API_KEY", "")
    base_url = os.getenv("OPENAI_API_BASE", "https://api.moonshot.cn/v1")
    model = os.getenv("KIMI_MODEL", "moonshot-v1-8k")

    if prefer_kimi and api_key:
        return call_openai_compatible(user_prompt, system_prompt, api_key, base_url, model)
    return call_ollama(user_prompt, system=system_prompt)


def cmd_compile(args: argparse.Namespace) -> int:
    ensure_data_dirs()
    main_path = Path(args.main).expanduser()
    if not main_path.is_absolute():
        main_path = (get_project_root() / main_path).resolve()

    out_path = Path(args.out).expanduser()
    if not out_path.is_absolute():
        out_path = (get_project_root() / out_path).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    main_text = read_text_file(main_path, COMPILE_MAX_CHARS)
    system = load_prompt("summary_generator.md")
    chapter = args.chapter or main_path.stem
    user = textwrap.dedent(
        f"""
        请将以下教材内容整理为 5-7 页 Markdown 复习 Summary，严格遵循 Prompt 中的输出格式与溯源标记。

        [章节标识]
        {chapter}

        [教材内容]
        {main_text}
        """
    ).strip()

    print(f"[compile] 读取 Main: {main_path}")
    print(f"[compile] 调用模型生成 Summary → {out_path}")
    result = llm_complete(user, system, prefer_kimi=True)
    header = f"<!-- MediClaw auto-generated from {main_path.name} -->\n\n"
    out_path.write_text(header + result, encoding="utf-8")
    print(f"[OK] 已写入 {out_path} ({len(result)} 字符)")
    return 0


def cmd_ask(args: argparse.Namespace) -> int:
    summary_path = Path(args.summary).expanduser()
    if not summary_path.is_absolute():
        summary_path = (get_project_root() / summary_path).resolve()

    summary_text = read_text_file(summary_path, ASK_MAX_CHARS)
    system = load_prompt("query_responder.md")
    user = textwrap.dedent(
        f"""
        [知识库内容]
        {summary_text}

        [跨科关联]
        （MVP 未加载 Link 表）

        [用户问题]
        {args.question}
        """
    ).strip()

    print(f"[ask] Summary: {summary_path}")
    print(f"[ask] 问题: {args.question}\n")
    answer = llm_complete(user, system, prefer_kimi=False)
    print("=" * 60)
    print(answer)
    print("=" * 60)
    if args.out:
        out_path = Path(args.out)
        if not out_path.is_absolute():
            out_path = (get_project_root() / out_path).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(answer, encoding="utf-8")
        print(f"[OK] 回答已保存: {out_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="MediClaw 单章 CLI MVP")
    sub = parser.add_subparsers(dest="command", required=True)

    p_compile = sub.add_parser("compile", help="Main → Summary")
    p_compile.add_argument("--main", required=True, help="Main 层 Markdown/PDF 拆分文件路径")
    p_compile.add_argument("--out", required=True, help="输出 Summary 路径")
    p_compile.add_argument("--chapter", default="", help="章节标识（可选）")
    p_compile.set_defaults(func=cmd_compile)

    p_ask = sub.add_parser("ask", help="Summary + 问题 → 回答")
    p_ask.add_argument("--summary", required=True, help="Summary Markdown 路径")
    p_ask.add_argument("--question", required=True, help="用户问题")
    p_ask.add_argument("--out", default="", help="可选：保存回答到文件")
    p_ask.set_defaults(func=cmd_ask)

    return parser


def main() -> int:
    os.environ.setdefault("PROJECT_ROOT", str(get_project_root()))
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except (FileNotFoundError, RuntimeError) as exc:
        print(f"[ERR] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
