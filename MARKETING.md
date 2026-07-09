# Prompt CI Launch Kit

This file collects the launch positioning, community copy, and cold-start plan for Prompt CI.

## Recommended Positioning

Primary English positioning:

> Test prompts like code. Prompt CI is a lightweight local CLI for regression testing prompts, RAG pipelines, and LLM outputs.

Primary Chinese positioning:

> 像测试代码一样测试 Prompt。Prompt CI 是一个本地优先的轻量 CLI，用来做 Prompt、RAG 和 LLM 输出回归测试。

Alternative one-liners:

- Test prompts like code with a lightweight local CLI for prompt, RAG, and LLM output regression testing.
- Prompt CI helps you catch broken LLM outputs before prompt, model, or RAG changes go live.
- A local-first CLI for regression testing prompts, RAG workflows, and structured LLM outputs.
- When prompts change, Prompt CI reruns test cases so you can catch output regressions before production.
- Prompt CI turns prompt changes into repeatable regression tests.

Avoid:

- revolutionary language
- enterprise platform claims
- SaaS or LLMOps positioning
- claims about many users or production maturity
- broad model quality evaluation promises

## README First Screen Guidance

The first screen should answer four questions in about 10 seconds:

- What problem does it solve?
- Why would a developer need it?
- How quickly can it run?
- How is it different from manual prompt debugging?

Recommended first-screen copy is already reflected in `README.md` and `README.zh-CN.md`.

CLI GIF recommendation:

- Yes, add a short CLI GIF near the top after the intro.
- Keep it 8 to 15 seconds.
- Show one command and one clear failure.
- The goal is to make "regression test", not "prompt demo", immediately obvious.

Suggested GIF flow:

```bash
python prompt_ci.py run examples/customer_service.yaml
```

Show output where two cases pass and one case fails, with a failure reason such as:

```text
not_contains failed: output contains forbidden text "instant refund"
3 cases, 2 passed, 1 failed
```

## V2EX Launch Post

Title candidates:

- 做了个 Prompt 回归测试 CLI：像测试代码一样测试 Prompt
- Prompt 改一句话，老 case 可能全崩，所以我做了个 Prompt CI
- 一个轻量本地 CLI，用来做 Prompt / RAG / LLM 输出回归测试
- 开源了一个 Prompt CI 小工具，想找第一批真实用户
- 写 AI 应用时，我最怕 prompt 改完把旧输出搞坏了

Recommended post:

```text
最近做 AI 应用时，一个问题反复出现：

Prompt 改了一句话，看当前这个例子好像更好了，
但以前能过的 case，可能已经悄悄坏掉了。

比如：
- JSON 抽取少了字段
- 客服回复开始说错不该说的话
- RAG 回答不再覆盖关键点
- 换了模型之后，输出风格和结构变了

但很多时候我们还是靠手动试几个例子，感觉“差不多可以了”就上线。
这个过程其实挺像没有测试的代码开发。

所以我做了一个很小的工具：Prompt CI。

它是一个本地 Python CLI，目标很简单：
像测试代码一样测试 Prompt。

你可以把测试 case 写在 YAML 里，然后在改 Prompt、换模型、更新知识库、调整 Agent 流程之后，重新跑一遍，看看输出有没有退化。

当前这个版本还是很早期的 MVP，已经支持：
- YAML 测试文件
- OpenAI-compatible API
- contains / not_contains / regex
- json_keys / json_equals / json_path
- dry-run
- JSON 报告 / JUnit XML 报告

我现在不是想包装成什么平台，也不是做 SaaS，
就是想先把“本地可跑、足够轻、对开发者有用”这件事做好。

如果你在做这些场景，可能会有点用：
- Prompt 工程
- RAG 问答
- AI 客服
- JSON 抽取
- Agent 工作流

如果你愿意试一下，特别欢迎：
- 提 issue
- 提一个你真实遇到的 case
- 直接说哪里不好用
- 顺手点个 star 让我知道这个方向值不值得继续做

GitHub：
https://github.com/Docd99/prompt-ci
```

## Platform Copy

GitHub About:

```text
Test prompts like code. A lightweight local CLI for prompt, RAG, and LLM output regression testing.
```

V2EX summary:

```text
做了个本地 CLI，用 YAML 跑 Prompt / RAG / LLM 输出回归测试。现在还是早期 MVP，想找第一批真实开发者试用和提反馈。
```

X / Twitter:

```text
I built Prompt CI, a small local CLI for regression testing prompts, RAG pipelines, and LLM outputs.

The problem it solves is simple: you change one line in a prompt, and old cases silently break.

Early MVP, looking for real users and feedback.

https://github.com/Docd99/prompt-ci
```

Juejin:

```text
最近做 AI 应用时，我越来越觉得 Prompt 也该像代码一样有回归测试。于是做了个本地 CLI：Prompt CI。

它不是平台，就是一个轻量工具，帮你在改 Prompt、换模型、更新 RAG 之后，重跑旧 case，提前发现输出退化。

早期 MVP，欢迎拍砖：https://github.com/Docd99/prompt-ci
```

Reddit / Hacker News:

```text
Built a small local CLI for prompt regression testing.

I kept running into the same problem: a prompt tweak or model switch would improve one example and quietly break older cases.

Prompt CI lets me define YAML test cases and rerun them before shipping. It's an early MVP and I'd really like feedback from people building RAG, extraction, or agent workflows.

https://github.com/Docd99/prompt-ci
```

Seed user DM:

```text
Hi, I saw you're building with RAG / agents / structured LLM outputs.

I made a small open-source local CLI called Prompt CI for regression testing prompt changes. Very early MVP, not a platform. The goal is just to rerun old cases before shipping and catch output regressions.

If you're open to trying it, I'd really value blunt feedback.

https://github.com/Docd99/prompt-ci
```

## 14-Day Cold Start Plan

Day 1:
Polish the GitHub README first screen so a developer can understand the project in 10 seconds.

Day 2:
Record a short CLI GIF that shows a regression failure and a pass/fail summary.

Day 3:
Review examples and make sure the filenames map to real use cases: customer service, JSON extraction, RAG QA.

Day 4:
Publish GitHub Release v0.1 with clear MVP positioning and current limits.

Day 5:
Post on V2EX. The goal is not broad traffic; the goal is finding three real users with painful prompt regression cases.

Day 6:
Reply to every V2EX comment. Ask how people currently test prompt changes and what output failures they have seen.

Day 7:
Post the English short version on X / Twitter with the GIF.

Day 8:
Post to Reddit only where the rules fit. Good candidates are `r/LocalLLaMA`, `r/PromptEngineering`, and `r/Python`.

Day 9:
Try Hacker News with a plain title and short description. Keep expectations modest.

Day 10:
Publish a Juejin post as a development note, not an ad. Focus on the problem: prompt tweaks breaking old cases.

Day 11:
Send 10 to 20 seed-user DMs to builders working on RAG, AI support, extraction, or agents.

Day 12:
Tag all feedback into scenarios: JSON extraction, customer service policy, RAG coverage, format stability, agent output.

Day 13:
Fix the top one or two issues from real feedback, then publish a short update.

Day 14:
Review whether the project is worth continuing based on real usage signals.

Continuation criteria:

- 5 to 10 real developers try it.
- 3 or more concrete issues or feature requests appear.
- 3 to 5 repeated use cases emerge.
- At least one person wants to run it in CI or a release workflow.

## Comment Reply Principles

- Admit it is an early MVP.
- Ask for real failure cases.
- Do not over-defend the scope.
- Do not debate whether this is a full eval platform.
- Keep steering back to local prompt regression testing.
- Convert vague praise into concrete feedback by asking what they would test with it.

## Biggest Launch Risk

The biggest risk is not lack of exposure. It is that people see the repo but do not understand in 10 seconds how this differs from manual prompt debugging.

The most important fixes:

- Show a failing CLI run near the top.
- Keep examples tied to obvious real scenarios.
- Repeat the core contrast: manual debugging checks one example; Prompt CI reruns old cases to catch regressions.
