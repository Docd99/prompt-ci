# V2EX Launch Post

## Title Candidates

- 做了个 Prompt 回归测试 CLI：像测试代码一样测试 Prompt
- Prompt 改一句话，老 case 可能全崩，所以我做了个 Prompt CI
- 一个轻量本地 CLI，用来做 Prompt / RAG / LLM 输出回归测试
- 开源了一个 Prompt CI 小工具，想找第一批真实用户
- 写 AI 应用时，我最怕 prompt 改完把旧输出搞坏了

## Recommended Post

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
