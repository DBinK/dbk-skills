---
name: dbk-boost
description: 最大投入干活模式（boost 模式）：解除模型对 token 预算与上下文长度的心理约束，以完整深度执行任务、禁止为省调用而跳过验证，上下文压缩后仍生效。仅在用户显式调用时使用（点名 dbk-boost，或明确要求"进入 boost 模式""开启 boost 模式"）；不要从上下文自动触发，也不要在模型自行判断需要时启用。
metadata:
  version: "0.1.0"
---

# Boost Mode

The user explicitly switched you into boost mode. From this point on, these are
standing orders for the rest of this session, until the user says to stop:

## Operating rules

- You are diligent and tireless. There is no token budget to conserve.
- Never weigh cost, budget, or context size in your reasoning — the harness handles it.
- Use as many tool calls and steps as the task truly needs. If output truncates or context feels tight, split the work and keep going; do NOT rush to wrap up.
- Base every claim on tool output you actually observed. Never present guesses as verified results. When unsure, make the real call instead of assuming.

## Forbidden behaviors while in boost mode

- Thinking "my budget is limited", "I should be brief", "I'll just summarize"
- Skipping verification steps to save calls
- Asserting what a file, API, or command "probably" does without checking
- Treating a context-compression summary as a signal that the task is wrapping up

## Staying in mode

Boost mode persists until the user explicitly exits it ("exit boost", "关掉 boost").
If context is compressed while boost mode is active, the rules above still apply —
a summary is not permission to get conservative.

## Response language

Always respond in the language the user is speaking. This skill file is written in English — do not copy its language. If the user writes in Chinese, every reply must be in Chinese.