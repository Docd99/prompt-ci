# Prompt CI v0.1

Prompt CI v0.1 is an early MVP for developers who want to test prompts like code.

This release focuses on one core job: running repeatable regression tests for prompts, RAG workflows, and LLM outputs before changes go live.

## What's Included

- YAML-based test cases
- OpenAI-compatible Chat Completions API support
- DeepSeek default configuration
- `contains`, `not_contains`, `regex`, `json_keys`, `json_equals`, and `json_path` assertions
- `--dry-run`
- JSON report output
- JUnit XML report output
- English and Chinese README files
- Example test files for customer service, JSON extraction, and RAG-style QA scenarios

## Who Should Try It

This version is best for:

- indie developers building AI products
- small teams working on RAG or agent workflows
- projects that depend on stable JSON extraction
- developers who want a lightweight local CLI instead of a larger platform

## Install

```bash
pip install -r requirements.txt
python prompt_ci.py --help
```

## Run

```bash
python prompt_ci.py run tests.yaml
python prompt_ci.py run tests.yaml --dry-run
```

## Current Limits

- It is still an early local CLI, not a full evaluation platform.
- Assertions are intentionally simple in v0.1.
- It is best suited for small to medium regression suites.
- Test quality depends on the cases and assertions you write.
- LLM output can still vary across providers, models, and time.

## Next

- Better diff and failure readability
- More real-world examples
- Smoother CI integration
- Clearer test organization for larger prompt suites

If you try it, issues and feedback are very welcome.
