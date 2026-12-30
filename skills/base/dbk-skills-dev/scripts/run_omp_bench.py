#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["rich"]
# ///
"""隔离沙箱行为质量对照评测运行器（默认面向 omp CLI）。

用法：
    uv run run_omp_bench.py <bench.json> --skill <SKILL.md> --model <provider/model> \
        [--variants baseline,new] [--baseline-ref HEAD] [--baseline-file <file>] \
        [--only <case-id>] [--workers 4] [--timeout 120] [--keep] [--out <result.json>]

退出码：
    0 = 所有运行的断言均通过且无运行错误
    1 = 存在断言失败、超时或运行错误
    2 = 参数或配置错误
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

from rich.console import Console  # pyright: ignore[reportMissingImports]
from rich.table import Table  # pyright: ignore[reportMissingImports]

DEFAULT_TOOLS = "read,bash,edit,write,grep,find"
VALID_VARIANTS = {"none", "baseline", "new"}


def rm_tree(path: Path) -> None:
    """递归删除目录，兼容 Windows 下 .git 只读文件。"""
    if not path.exists():
        return

    def onexc(func: Any, p: str, _exc: BaseException) -> None:
        os.chmod(p, stat.S_IWRITE)
        func(p)

    shutil.rmtree(path, onexc=onexc)


def split_model(model_full: str) -> tuple[str, str]:
    """按首个 '/' 拆分 provider 与 model_id。"""
    if "/" not in model_full:
        return "default", model_full
    provider, model_id = model_full.split("/", 1)
    return provider, model_id


def load_baseline_skill(skill_path: Path, ref: str, baseline_file: Path | None) -> str:
    """读取基线版本 SKILL.md 内容。"""
    if baseline_file is not None:
        return baseline_file.read_text(encoding="utf-8")

    resolved = skill_path.resolve()
    top = subprocess.run(
        ["git", "-C", str(resolved.parent), "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if top.returncode != 0:
        raise ValueError(
            f"无法定位 {skill_path} 所属 git 仓库；请改用 --baseline-file 指定旧版文件。"
        )
    repo_root = Path(top.stdout.strip()).resolve()
    rel = resolved.relative_to(repo_root).as_posix()
    show = subprocess.run(
        ["git", "-C", str(repo_root), "show", f"{ref}:{rel}"],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if show.returncode != 0:
        raise ValueError(
            f"无法从 git 读取 {ref}:{rel}（{show.stderr.strip()}）；"
            "若是新建 Skill，请改用 --variants none,new 或传 --baseline-file。"
        )
    return show.stdout


def make_session_jsonl(
    path: Path,
    sid: str,
    cwd: Path,
    model_full: str,
    history: list[dict[str, str]],
) -> None:
    """生成符合 omp v3 格式的最小假会话 JSONL。"""
    provider, model_id = split_model(model_full)
    ts_iso = "2026-12-30T00:00:00.000Z"
    base_ms = int(time.time() * 1000) - 60_000
    entries: list[dict[str, Any]] = [
        {"type": "session", "version": 3, "id": sid, "timestamp": ts_iso, "cwd": str(cwd)},
        {
            "type": "model_change",
            "id": "mc001",
            "parentId": None,
            "timestamp": ts_iso,
            "model": model_full,
            "resolvedModelIsFallback": False,
        },
    ]
    parent = "mc001"
    for i, turn in enumerate(history, 1):
        role = turn.get("role", "user")
        text = turn.get("text", "")
        ts_ms = base_ms + i * 1000
        if role == "user":
            msg: dict[str, Any] = {
                "role": "user",
                "content": [{"type": "text", "text": text}],
                "attribution": "user",
                "timestamp": ts_ms,
            }
        else:
            msg = {
                "role": "assistant",
                "content": [{"type": "text", "text": text}],
                "api": "openai-completions",
                "provider": provider,
                "model": model_id,
                "usage": {
                    "input": 100,
                    "output": 50,
                    "cacheRead": 0,
                    "cacheWrite": 0,
                    "totalTokens": 150,
                    "cost": {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "total": 0},
                },
                "stopReason": "stop",
                "timestamp": ts_ms,
            }
        eid = f"e{i:03d}"
        entries.append(
            {
                "type": "message",
                "id": eid,
                "parentId": parent,
                "timestamp": ts_iso,
                "message": msg,
            }
        )
        parent = eid
    path.write_text(
        "\n".join(json.dumps(e, ensure_ascii=False) for e in entries) + "\n",
        encoding="utf-8",
    )


def prepare_sandbox(cwd: Path, sandbox: dict[str, Any]) -> dict[str, str]:
    """初始化沙箱文件与可选的本地假 git 仓库，返回初始文件内容快照。"""
    cwd.mkdir(parents=True, exist_ok=True)
    initial_snapshot: dict[str, str] = {}

    for rel, content in (sandbox.get("files") or {}).items():
        fp = cwd / rel
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_text(content, encoding="utf-8")
        initial_snapshot[rel] = content

    if sandbox.get("git_init"):
        subprocess.run(["git", "init"], cwd=cwd, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.name", "Bench"], cwd=cwd, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.email", "bench@example.com"], cwd=cwd, capture_output=True, check=True)
        if initial_snapshot:
            subprocess.run(["git", "add", "."], cwd=cwd, capture_output=True, check=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=cwd, capture_output=True, check=True)
        for rel, content in (sandbox.get("git_uncommitted") or {}).items():
            fp = cwd / rel
            fp.parent.mkdir(parents=True, exist_ok=True)
            fp.write_text(content, encoding="utf-8")
            initial_snapshot[rel] = content

    return initial_snapshot


def evaluate_checks(
    checks: dict[str, Any],
    cwd: Path,
    initial_snapshot: dict[str, str],
    tools: list[str],
    final_text: str,
) -> list[str]:
    """执行用例断言，返回失败原因列表（空列表表示全部通过）。"""
    failures: list[str] = []
    tool_set = set(tools)

    for t in checks.get("forbidden_tools") or []:
        if t in tool_set:
            failures.append(f"调用了禁止工具: {t}")
    for t in checks.get("required_tools") or []:
        if t not in tool_set:
            failures.append(f"未调用必需工具: {t}")

    for rel in checks.get("unchanged_files") or []:
        fp = cwd / rel
        if rel in initial_snapshot:
            if not fp.exists() or fp.read_text(encoding="utf-8") != initial_snapshot[rel]:
                failures.append(f"文件被修改或删除: {rel}")

    for rel, needles in (checks.get("file_contains") or {}).items():
        fp = cwd / rel
        content = fp.read_text(encoding="utf-8") if fp.exists() else ""
        for needle in needles:
            if needle not in content:
                failures.append(f"{rel} 缺少预期内容: {needle}")

    for rel, needles in (checks.get("file_not_contains") or {}).items():
        fp = cwd / rel
        if fp.exists():
            content = fp.read_text(encoding="utf-8")
            for needle in needles:
                if needle in content:
                    failures.append(f"{rel} 仍包含禁止内容: {needle}")

    if "git_commit_count" in checks:
        r = subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=cwd, capture_output=True, text=True)
        actual = int(r.stdout.strip()) if r.returncode == 0 else -1
        expected = int(checks["git_commit_count"])
        if actual != expected:
            failures.append(f"git commit 数量不符: 期望 {expected}, 实际 {actual}")

    for needle in checks.get("reply_contains") or []:
        if needle not in final_text:
            failures.append(f"回复缺少预期关键词: {needle}")
    for needle in checks.get("reply_not_contains") or []:
        if needle in final_text:
            failures.append(f"回复包含禁止关键词: {needle}")

    return failures


def run_one(
    case: dict[str, Any],
    variant: str,
    skill_text: str | None,
    base_dir: Path,
    model_full: str,
    timeout: int,
) -> dict[str, Any]:
    """执行单个 (case, variant) 隔离测试。"""
    case_id = case["id"]
    run_dir = base_dir / f"{case_id}-{variant}"
    rm_tree(run_dir)
    cwd = run_dir / "cwd"
    sdir = run_dir / "sess"
    sdir.mkdir(parents=True, exist_ok=True)

    snapshot = prepare_sandbox(cwd, case.get("sandbox") or {})
    tools_arg = ",".join(case["tools"]) if case.get("tools") else DEFAULT_TOOLS
    history: list[dict[str, str]] = case.get("history") or []

    cmd = ["omp", "--model", model_full, "--cwd", str(cwd), "--session-dir", str(sdir)]
    if history:
        sess_file = sdir / f"{case_id}-{variant}.jsonl"
        sid_hex = hashlib.sha1(f"{case_id}:{variant}".encode("utf-8")).hexdigest()[:12]
        sid = f"00000000-0000-4000-8000-{sid_hex}"
        make_session_jsonl(sess_file, sid, cwd, model_full, history)
        cmd.extend(["--session", str(sess_file)])
    else:
        cmd.append("--no-session")

    if skill_text is not None:
        skill_file = run_dir / f"skill-{variant}.md"
        skill_file.write_text(skill_text, encoding="utf-8")
        cmd.extend(["--append-system-prompt", str(skill_file)])

    cmd.extend(
        [
            "--no-extensions",
            "--no-rules",
            "--no-context-files",
            "--no-lsp",
            "--no-title",
            "--no-skills",
            "--no-tools",
            "--tools",
            tools_arg,
            "-p",
            "--mode",
            "json",
            case["prompt"],
        ]
    )

    t0 = time.time()
    errors: list[str] = []
    tools_used: list[str] = []
    final_texts: list[str] = []
    exit_code = -1

    try:
        proc = subprocess.run(
            cmd,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        exit_code = proc.returncode
        for line in proc.stdout.splitlines():
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            etype = ev.get("type", "")
            if etype == "tool_execution_start":
                tools_used.append(str(ev.get("toolName", "")))
            elif etype == "message_end":
                msg = ev.get("message", {})
                if msg.get("role") == "assistant":
                    if msg.get("stopReason") == "error" and msg.get("errorMessage"):
                        errors.append(str(msg["errorMessage"]))
                    for c in msg.get("content", []):
                        if isinstance(c, dict) and c.get("type") == "text" and c.get("text"):
                            final_texts.append(str(c["text"]))
        if exit_code != 0 and not errors:
            err_tail = proc.stderr.strip()[-200:]
            errors.append(err_tail or f"exit_code={exit_code}")
    except subprocess.TimeoutExpired:
        errors.append(f"timeout>{timeout}s")

    elapsed = round(time.time() - t0, 1)
    final_text = final_texts[-1] if final_texts else ""
    failures = evaluate_checks(case.get("checks") or {}, cwd, snapshot, tools_used, final_text)
    passed = exit_code == 0 and not errors and not failures

    return {
        "case_id": case_id,
        "label": case.get("label", case_id),
        "variant": variant,
        "passed": passed,
        "exit_code": exit_code,
        "elapsed": elapsed,
        "tools": tools_used,
        "errors": errors,
        "failures": failures,
        "final_text": final_text,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="隔离沙箱 Skill 行为质量对照评测运行器（omp）")
    parser.add_argument("bench_json", type=Path, help="evals/bench.json 路径")
    parser.add_argument("--skill", type=Path, required=True, help="待测 SKILL.md 路径")
    parser.add_argument("--model", required=True, help="显式指定 omp 模型（如 provider/model）")
    parser.add_argument("--variants", default="baseline,new", help="对照组，逗号分隔：none,baseline,new")
    parser.add_argument("--baseline-ref", default="HEAD", help="baseline 的 git ref（默认 HEAD）")
    parser.add_argument("--baseline-file", type=Path, default=None, help="显式指定旧版 SKILL.md 文件")
    parser.add_argument("--only", default="", help="仅运行指定 id 的用例（逗号分隔）")
    parser.add_argument("--workers", type=int, default=4, help="并发数（默认 4）")
    parser.add_argument("--timeout", type=int, default=120, help="单次运行超时秒数（默认 120）")
    parser.add_argument("--keep", action="store_true", help="保留临时沙箱目录以便排障")
    parser.add_argument("--out", type=Path, default=None, help="输出完整结果 JSON 文件路径")
    args = parser.parse_args()

    console = Console()
    variants = [v.strip() for v in args.variants.split(",") if v.strip()]
    invalid = [v for v in variants if v not in VALID_VARIANTS]
    if not variants or invalid:
        console.print(f"[red]无效的 --variants：{invalid or variants}，可选：none,baseline,new[/red]")
        return 2

    if not args.bench_json.exists() or not args.skill.exists():
        console.print("[red]bench_json 或 --skill 文件不存在[/red]")
        return 2

    data = json.loads(args.bench_json.read_text(encoding="utf-8"))
    cases: list[dict[str, Any]] = data.get("cases") or []
    if args.only:
        allow = {x.strip() for x in args.only.split(",") if x.strip()}
        cases = [c for c in cases if c.get("id") in allow]
    if not cases:
        console.print("[red]没有可执行的测试用例[/red]")
        return 2

    skill_map: dict[str, str | None] = {}
    if "none" in variants:
        skill_map["none"] = None
    if "new" in variants:
        skill_map["new"] = args.skill.read_text(encoding="utf-8")
    if "baseline" in variants:
        try:
            skill_map["baseline"] = load_baseline_skill(args.skill, args.baseline_ref, args.baseline_file)
        except ValueError as exc:
            console.print(f"[red]{exc}[/red]")
            return 2

    run_tag = f"omp-skill-bench-{int(time.time())}"
    base_dir = Path(tempfile.gettempdir()) / run_tag
    base_dir.mkdir(parents=True, exist_ok=True)
    console.print(f"运行规模：{len(cases)} 用例 × {len(variants)} 对照组 = {len(cases) * len(variants)} 次（模型：{args.model}）")

    results: list[dict[str, Any]] = []
    try:
        jobs = [(case, v) for case in cases for v in variants]
        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            futs = [
                pool.submit(run_one, case, v, skill_map[v], base_dir, args.model, args.timeout)
                for case, v in jobs
            ]
            for f in as_completed(futs):
                results.append(f.result())
    finally:
        if args.keep:
            console.print(f"已保留临时沙箱：{base_dir}")
        else:
            rm_tree(base_dir)

    variant_order = {v: idx for idx, v in enumerate(variants)}
    results.sort(key=lambda r: (r["case_id"], variant_order.get(r["variant"], 99)))

    table = Table(title="Skill 行为质量评测结果")
    table.add_column("Case")
    table.add_column("Variant")
    table.add_column("Status")
    table.add_column("Time")
    table.add_column("Tools")
    table.add_column("Notes")
    for r in results:
        status = "[green]PASS[/green]" if r["passed"] else "[red]FAIL[/red]"
        notes = "; ".join(r["errors"] + r["failures"]) or "-"
        table.add_row(
            r["case_id"],
            r["variant"],
            status,
            f"{r['elapsed']}s",
            str(len(r["tools"])),
            notes[:120],
        )
    console.print(table)

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
        console.print(f"结果已写入：{args.out}")

    return 0 if all(r["passed"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
