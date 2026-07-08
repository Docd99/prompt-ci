# Prompt CI

[中文文档](./README.zh-CN.md)

Test prompts like code.

Prompt CI is a lightweight local CLI for regression testing prompts, RAG pipelines, and LLM outputs.

When you change a prompt, switch models, update RAG documents, or modify an agent workflow, Prompt CI runs test cases to catch broken LLM outputs before they reach production.

## Why Prompt CI?

Prompt debugging is easy when you only look at one example.
The problem starts when you change one line in a prompt and old cases silently break.

Prompt CI helps you rerun the same cases again and again, so you can check whether an AI change made behavior better, worse, or just different.

- Run prompt and RAG regression tests from YAML.
- Catch output issues before deployment with simple assertions.
- Stay local-first and CI-friendly with a small Python CLI.

If you already test code before shipping, Prompt CI is the missing piece for testing prompt behavior before release.

## What It Does

Prompt CI reads YAML test cases, calls an OpenAI-compatible Chat Completions API, and checks the response with simple assertions. It is designed for local development and CI/CD, not for running a hosted platform.

Prompt CI does not include a Web UI, SaaS backend, database, or user system.

## Quick Start

Install it, set an API key, and run your first test file in a few minutes.

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your API key:

```bash
export DEEPSEEK_API_KEY="your_api_key_here"
export PROMPT_CI_BASE_URL="https://api.deepseek.com/v1"
export PROMPT_CI_MODEL="deepseek-chat"
```

PowerShell:

```powershell
$env:DEEPSEEK_API_KEY="your_api_key_here"
$env:PROMPT_CI_BASE_URL="https://api.deepseek.com/v1"
$env:PROMPT_CI_MODEL="deepseek-chat"
```

Run tests:

```bash
python prompt_ci.py run tests.yaml
```

Preview cases without calling the API:

```bash
python prompt_ci.py run tests.yaml --dry-run
```

## YAML Example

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

Each case can use either `prompt` or OpenAI-style `messages`.

## Supported Assertions

`contains`

Passes when every expected string appears in the model output.

`not_contains`

Passes when none of the forbidden strings appear in the model output.

`regex`

Passes when every regular expression matches the model output. If a regex fails, Prompt CI prints the exact pattern that did not match.

`json_keys`

Passes when the model output is valid JSON and contains every required top-level key. `json_keys` now supports pure JSON and JSON inside Markdown fenced code blocks.

`json_equals`

Passes when the model output is JSON and the specified top-level fields equal the expected values.

```yaml
expect:
  json_equals:
    product: "drone"
    quantity: 10
```

`json_path`

Passes when simple JSON paths match expected values. It supports top-level fields, nested fields, and array indexes.

```yaml
expect:
  json_path:
    product: "drone"
    customer.name: "Jane"
    items[0].name: "drone"
```

For JSON assertions, Prompt CI first tries to parse the full model output. If that fails, it extracts JSON from Markdown fenced code blocks, including fences labeled `json` and unlabeled fences. If parsing still fails, it reports `model output is not valid JSON`.

## Reports

Prompt CI supports three report formats:

- `text`: human-readable terminal output, used by default.
- `json`: machine-readable JSON for scripts and custom CI steps.
- `junit`: standard JUnit XML for CI systems such as GitHub Actions.

Write a JSON report:

```bash
python prompt_ci.py run tests.yaml --report json --output report.json
```

Write a JUnit XML report:

```bash
python prompt_ci.py run tests.yaml --report junit --output junit.xml
```

If `--output` is omitted, the selected report is printed to the terminal. `--dry-run` also supports all report formats.

## JSON Report Example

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

## JUnit Report Example

```xml
<testsuite name="Prompt CI" tests="3" failures="1" time="1.234">
  <testcase classname="PromptCI" name="refund_over_30_days" time="0.500" />
  <testcase classname="PromptCI" name="extract_order_info" time="0.600">
    <failure message="JSON output is missing keys: delivery_time">JSON output is missing keys: delivery_time</failure>
  </testcase>
</testsuite>
```

## Configuration

Prompt CI reads configuration in this order:

- CLI flags: `--base-url`, `--model`, `--timeout`
- YAML fields: `base_url`, `model`, `timeout`
- Environment variables: `PROMPT_CI_BASE_URL`, `PROMPT_CI_MODEL`
- Defaults: DeepSeek-compatible settings

API keys are read from:

- `DEEPSEEK_API_KEY`
- `PROMPT_CI_API_KEY`

Use `.env.example` as a template. Do not commit real API keys.

## Examples

Run any example with:

```bash
python prompt_ci.py run examples/customer_service.yaml --dry-run
python prompt_ci.py run examples/json_extract.yaml --dry-run
python prompt_ci.py run examples/rag_qa.yaml --dry-run
```

Included examples:

- `examples/customer_service.yaml`: customer service policy checks with `contains` and `not_contains`.
- `examples/json_extract.yaml`: structured JSON extraction with `json_keys`, Markdown code block JSON, `json_equals`, and `json_path`.
- `examples/rag_qa.yaml`: RAG-style QA checks against provided context.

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

- More JSON path operators while keeping the syntax simple.
- Optional support for stripping common model preambles before JSON.
- Optional report metadata such as provider, model, and commit SHA.
- Prompt snapshots and baseline comparison.
- Better RAG fixtures for local documents.

## License

MIT
