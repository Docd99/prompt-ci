# AGENTS.md

This file defines development rules for agents working on Prompt CI.

## Project Positioning

Prompt CI is a lightweight local CLI tool for Prompt, RAG, and LLM output regression testing.

The goal is to help developers test prompts like code. When a prompt changes, a model is switched, RAG documents are updated, or an agent workflow is modified, Prompt CI should help catch broken LLM outputs before they reach production.

Prompt CI is not:

- A Web UI
- A SaaS product
- A database-backed platform
- A user system
- A complex LLMOps platform

Keep the project small, local-first, and easy to understand.

## Current v0.1 Goal

The v0.1 release should be a public GitHub-ready Python CLI that a new developer can run in about 5 minutes.

v0.1 must support:

- Reading YAML test files
- Calling an OpenAI-compatible Chat Completions API
- DeepSeek as the default provider configuration
- API keys from environment variables
- Custom `base_url`
- `contains` assertions
- `not_contains` assertions
- `regex` assertions
- `json_keys` assertions
- Per-case pass/fail output
- Clear failure reasons
- Duration output
- Token usage output when the API returns usage data
- `--dry-run`
- Useful examples
- A product-quality README

## Technical Stack Limits

Use only:

- Python standard library
- PyYAML

Do not add:

- Web frameworks
- Database libraries
- ORMs
- SaaS/auth/user-management dependencies
- Heavy CLI frameworks unless there is a very strong reason
- Unnecessary test or build systems for v0.1

The main implementation should remain simple and readable. A single-file CLI is acceptable for v0.1.

## Code Style

- Prefer clear, direct Python over abstractions.
- Keep functions small and named by behavior.
- Use explicit error messages that help users fix configuration or YAML issues.
- Keep command output readable in terminals and CI logs.
- Preserve compatibility with common Python versions where reasonable.
- Avoid clever metaprogramming.
- Avoid global mutable state except simple constants.
- Keep comments sparse and useful.

Important error behavior:

- If the API key is missing, explain exactly which environment variable to set.
- If an API request fails, print the HTTP status code and response body when available.
- If model output is not valid JSON for `json_keys`, say that clearly.
- If a regex assertion fails, print the exact regex pattern that did not match.

## Avoid Over-Engineering

Do not expand the project into a platform.

Before adding any new abstraction, ask whether it helps v0.1 users run prompt regression tests locally. If not, do not add it.

Avoid:

- Plugin systems
- Background services
- Config registries
- Database schemas
- Web dashboards
- Multi-tenant concepts
- Complex provider layers
- Premature package restructuring
- Large dependency chains

Small, obvious code is preferred.

## Required Checks After Every Change

After modifying code, YAML examples, or README instructions, run:

```bash
python -m py_compile prompt_ci.py
python prompt_ci.py run tests.yaml --dry-run
python prompt_ci.py run examples/customer_service.yaml --dry-run
python prompt_ci.py run examples/json_extract.yaml --dry-run
python prompt_ci.py run examples/rag_qa.yaml --dry-run
```

If a real API key is available, also run:

```bash
python prompt_ci.py run tests.yaml
```

If no real API key is available, do not force a real API request. Confirm that the missing-key error is clear.

## README Requirements

`README.md` must stay product-quality and beginner-friendly.

The first screen must clearly communicate:

```text
Prompt CI helps you test prompts like code.

When you change a prompt, switch models, update RAG documents, or modify an agent workflow, Prompt CI runs regression tests to catch broken LLM outputs before they reach production.
```

README must include:

- One-sentence project introduction
- Why Prompt CI exists
- Quick start
- Dependency installation
- API key configuration
- Running tests
- YAML example
- Supported assertion types
- Examples explanation
- GitHub Actions example
- Roadmap
- License

README should help a new user run the project in about 5 minutes.

## Examples Requirements

Examples must remain small, realistic, and runnable with `--dry-run`.

Keep examples covering:

- Customer service policy checks using `contains` and `not_contains`
- JSON extraction using `json_keys`
- RAG-style QA checks
- Regex output validation in `tests.yaml`

Examples should not require private data, paid-only features beyond the configured API provider, or hidden local files.

## API Key Safety

Never commit real API keys.

Rules:

- `.env.example` may contain placeholder values only.
- Use `your_api_key_here` for examples.
- Do not paste real keys into README, examples, tests, comments, or logs.
- Do not add `.env` to version control.
- Keep `.env` ignored in `.gitignore`.

If a real key appears in project files, remove it immediately and tell the user.
