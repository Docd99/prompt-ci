# Prompt CI

[English](./README.md)

像测试代码一样测试 Prompt。

Prompt CI 是一个本地优先的轻量 CLI，用来做 Prompt、RAG 和 LLM 输出回归测试。

当你修改 Prompt、切换模型、更新 RAG 文档或调整 Agent 流程后，Prompt CI 会重新运行测试用例，帮助你在上线前发现 LLM 输出退化问题。

## 为什么需要 Prompt CI？

只看一个样例时，Prompt 调试很容易。
真正麻烦的是：Prompt 改了一句话，当前 case 变好了，但以前能过的老 case 悄悄坏了。

Prompt CI 帮你反复运行同一组用例，让你判断一次 AI 变更到底是变好了、变差了，还是只是变得不一样。

- 用 YAML 编写 Prompt 和 RAG 回归测试。
- 用简单断言在上线前发现输出问题。
- 保持本地优先，适合开发机和 CI。

如果你已经会在上线前测试代码，Prompt CI 就是给 Prompt 行为补上的那一块回归测试。

## 项目介绍

Prompt CI 读取 YAML 测试用例，调用 OpenAI-compatible Chat Completions API，并用简单断言检查模型输出。它面向本地开发和 CI/CD，不是一个托管平台。

Prompt CI 不包含 Web UI、SaaS 后端、数据库或用户系统。

## 快速开始

安装依赖、配置 API Key，然后几分钟内跑通第一个测试文件。

安装依赖：

```bash
pip install -r requirements.txt
```

配置 API Key：

```bash
export DEEPSEEK_API_KEY="your_api_key_here"
export PROMPT_CI_BASE_URL="https://api.deepseek.com/v1"
export PROMPT_CI_MODEL="deepseek-chat"
```

PowerShell：

```powershell
$env:DEEPSEEK_API_KEY="your_api_key_here"
$env:PROMPT_CI_BASE_URL="https://api.deepseek.com/v1"
$env:PROMPT_CI_MODEL="deepseek-chat"
```

运行测试：

```bash
python prompt_ci.py run tests.yaml
```

不调用 API，只预览测试用例：

```bash
python prompt_ci.py run tests.yaml --dry-run
```

## YAML 示例

```yaml
model: deepseek-chat
base_url: https://api.deepseek.com/v1

cases:
  - name: Customer service refund policy
    messages:
      - role: system
        content: You are a helpful customer service assistant. Follow the policy exactly.
      - role: user
        content: A customer asks if they can return an unopened item after 20 days.
    assertions:
      contains:
        - 30 days
        - refund
      not_contains:
        - instant refund

  - name: JSON extraction includes required keys
    prompt: |
      Extract this as compact JSON only:
      Jane Doe, jane@example.com, SKU-7781
    assertions:
      json_keys:
        - name
        - email
        - sku

  - name: Nested JSON values match
    prompt: |
      Return JSON only:
      {"customer": {"name": "Jane"}, "items": [{"sku": "SKU-7781"}]}
    expect:
      json_path:
        customer.name: Jane
        items[0].sku: SKU-7781
```

每个 case 可以使用 `prompt`，也可以使用 OpenAI 风格的 `messages`。

## 支持的断言类型

`contains`

当模型输出包含所有期望字符串时通过。

`not_contains`

当模型输出不包含任何禁止字符串时通过。

`regex`

当所有正则表达式都能匹配模型输出时通过。如果匹配失败，Prompt CI 会打印具体未匹配的正则。

`json_keys`

当模型输出是合法 JSON，并且包含所有要求的顶层 key 时通过。`json_keys` 现在支持纯 JSON，也支持 Markdown fenced code block 中的 JSON。

`json_equals`

当模型输出是 JSON，并且指定的顶层字段值等于预期值时通过。

```yaml
expect:
  json_equals:
    product: "无人机"
    quantity: 10
```

`json_path`

当简单 JSON 路径对应的值等于预期值时通过。支持顶层字段、嵌套字段和数组索引。

```yaml
expect:
  json_path:
    product: "无人机"
    customer.name: "张三"
    items[0].name: "无人机"
```

对于 JSON 断言，Prompt CI 会先尝试解析完整模型输出。如果失败，再从 Markdown fenced code block 中提取 JSON，包括标记为 `json` 的代码块和普通代码块。如果仍然失败，会报告 `model output is not valid JSON`。

## report 输出说明

Prompt CI 支持三种报告格式：

- `text`：默认的人类可读终端输出。
- `json`：适合脚本和自定义 CI 步骤读取的结构化 JSON。
- `junit`：适合 GitHub Actions 等 CI 系统读取的标准 JUnit XML。

生成 JSON 报告：

```bash
python prompt_ci.py run tests.yaml --report json --output report.json
```

生成 JUnit XML 报告：

```bash
python prompt_ci.py run tests.yaml --report junit --output junit.xml
```

如果不传 `--output`，报告会直接输出到终端。`--dry-run` 也支持所有报告格式。

## JSON 报告示例

```json
{
  "summary": {
    "total": 3,
    "passed": 3,
    "failed": 0,
    "pass_rate": 1.0,
    "duration_ms": 12,
    "total_tokens": 0,
    "prompt_tokens": 0,
    "completion_tokens": 0
  },
  "cases": [
    {
      "name": "Customer service refund policy",
      "status": "passed",
      "prompt": "user: example prompt",
      "output": "[dry-run]",
      "duration_ms": 1,
      "usage": {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0
      },
      "failures": []
    }
  ]
}
```

## JUnit 报告示例

```xml
<testsuite name="Prompt CI" tests="3" failures="1" time="1.234">
  <testcase classname="PromptCI" name="refund_over_30_days" time="0.500" />
  <testcase classname="PromptCI" name="extract_order_info" time="0.600">
    <failure message="JSON output is missing keys: delivery_time">JSON output is missing keys: delivery_time</failure>
  </testcase>
</testsuite>
```

## 配置

Prompt CI 按以下优先级读取配置：

- CLI 参数：`--base-url`、`--model`、`--timeout`
- YAML 字段：`base_url`、`model`、`timeout`
- 环境变量：`PROMPT_CI_BASE_URL`、`PROMPT_CI_MODEL`
- 默认值：DeepSeek 兼容配置

API Key 从以下环境变量读取：

- `DEEPSEEK_API_KEY`
- `PROMPT_CI_API_KEY`

可以参考 `.env.example`。不要提交真实 API Key。

## examples 说明

运行任意 example：

```bash
python prompt_ci.py run examples/customer_service.yaml --dry-run
python prompt_ci.py run examples/json_extract.yaml --dry-run
python prompt_ci.py run examples/rag_qa.yaml --dry-run
```

内置示例：

- `examples/customer_service.yaml`：使用 `contains` 和 `not_contains` 检查客服政策回答。
- `examples/json_extract.yaml`：使用 `json_keys`、Markdown code block JSON、`json_equals` 和 `json_path` 检查结构化 JSON 抽取。
- `examples/rag_qa.yaml`：基于给定上下文的 RAG 问答检查。

## GitHub Actions

```yaml
name: Prompt CI

on:
  pull_request:
  push:

jobs:
  prompt-ci:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run Prompt CI
        env:
          DEEPSEEK_API_KEY: ${{ secrets.DEEPSEEK_API_KEY }}
        run: |
          python prompt_ci.py run tests.yaml --report junit --output junit.xml

      - name: Upload JUnit report
        uses: actions/upload-artifact@v4
        with:
          name: prompt-ci-junit-report
          path: junit.xml
```

## Roadmap

- 在保持语法简单的前提下支持更多 JSON path 操作。
- 可选支持剥离常见模型前置说明后再解析 JSON。
- 可选报告元信息，例如 provider、model、commit SHA。
- Prompt 快照和 baseline 对比。
- 面向本地文档的 RAG fixture 支持。

## License

MIT
