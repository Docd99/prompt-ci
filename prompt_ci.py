#!/usr/bin/env python3
"""Prompt CI: lightweight prompt regression tests from YAML."""

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Tuple

import yaml


DEFAULT_BASE_URL = "https://api.deepseek.com/v1"
DEFAULT_MODEL = "deepseek-chat"


def assertion_result(passed, message):
    return {"passed": passed, "message": message}


def case_result(
    name,
    passed,
    duration_ms,
    prompt="",
    output="",
    prompt_tokens=None,
    completion_tokens=None,
    total_tokens=None,
    failure_reasons=None,
    dry_run=False,
    model=None,
    message_count=0,
):
    return {
        "name": name,
        "passed": passed,
        "duration_ms": duration_ms,
        "prompt": prompt,
        "output": output,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
        "failure_reasons": failure_reasons or [],
        "dry_run": dry_run,
        "model": model,
        "message_count": message_count,
    }


def safe_usage(usage):
    # type: (Any) -> Dict[str, Any]
    return usage if isinstance(usage, dict) else {}


def load_yaml(path):
    # type: (str) -> Dict[str, Any]
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = yaml.safe_load(file)
    except FileNotFoundError:
        raise SystemExit(f"Test file not found: {path}")
    except yaml.YAMLError as exc:
        raise SystemExit(f"Invalid YAML in {path}: {exc}")

    if not isinstance(data, dict):
        raise SystemExit(f"Invalid test file: {path} must contain a YAML object.")
    if "cases" not in data or not isinstance(data["cases"], list):
        raise SystemExit(f"Invalid test file: {path} must contain a 'cases' list.")
    return data


def get_api_key():
    # type: () -> str
    api_key = os.getenv("PROMPT_CI_API_KEY") or os.getenv("DEEPSEEK_API_KEY")
    if api_key:
        return api_key

    raise SystemExit(
        "API key is missing.\n"
        "Set one of these environment variables before running real tests:\n"
        "  PowerShell: $env:DEEPSEEK_API_KEY=\"your_api_key_here\"\n"
        "  macOS/Linux: export DEEPSEEK_API_KEY=\"your_api_key_here\"\n"
        "You can also use PROMPT_CI_API_KEY for other OpenAI-compatible providers."
    )


def normalize_messages(case):
    # type: (Dict[str, Any]) -> List[Dict[str, str]]
    if "messages" in case:
        messages = case["messages"]
        if not isinstance(messages, list):
            raise ValueError("'messages' must be a list")
        normalized = []
        for message in messages:
            if not isinstance(message, dict):
                raise ValueError("each message must be an object with role and content")
            role = message.get("role")
            content = message.get("content")
            if not isinstance(role, str) or not isinstance(content, str):
                raise ValueError("each message must include string 'role' and 'content'")
            normalized.append({"role": role, "content": content})
        return normalized

    prompt = case.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("case must include either 'prompt' or 'messages'")
    return [{"role": "user", "content": prompt}]


def prompt_text_from_messages(messages):
    # type: (List[Dict[str, str]]) -> str
    return "\n".join(f"{message['role']}: {message['content']}" for message in messages)


def call_chat_completion(
    base_url,
    api_key,
    model,
    messages,
    temperature,
    timeout,
):
    # type: (str, str, str, List[Dict[str, str]], float, int) -> Tuple[str, Dict[str, Any]]
    endpoint = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        endpoint,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            response_body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        error_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"API request failed with status {exc.code}: {error_body}")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"API request failed: {exc.reason}")
    except TimeoutError:
        raise RuntimeError(f"API request timed out after {timeout} seconds")

    try:
        response_json = json.loads(response_body)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"API response was not valid JSON: {exc}")

    choices = response_json.get("choices")
    if not choices or not isinstance(choices, list):
        raise RuntimeError(f"API response did not include choices: {response_body}")

    message = choices[0].get("message", {})
    content = message.get("content")
    if not isinstance(content, str):
        raise RuntimeError(f"API response did not include message content: {response_body}")

    usage = response_json.get("usage") or {}
    return content, safe_usage(usage)


def assert_contains(output, expected):
    # type: (str, Any) -> Dict[str, Any]
    if not isinstance(expected, list):
        expected = [expected]
    for item in expected:
        if not isinstance(item, str):
            return assertion_result(False, "contains values must be strings")
        if item not in output:
            return assertion_result(False, f"Expected output to contain: {item}")
    return assertion_result(True, "contains passed")


def assert_not_contains(output, expected):
    # type: (str, Any) -> Dict[str, Any]
    if not isinstance(expected, list):
        expected = [expected]
    for item in expected:
        if not isinstance(item, str):
            return assertion_result(False, "not_contains values must be strings")
        if item in output:
            return assertion_result(False, f"Expected output not to contain: {item}")
    return assertion_result(True, "not_contains passed")


def assert_regex(output, expected):
    # type: (str, Any) -> Dict[str, Any]
    if not isinstance(expected, list):
        expected = [expected]
    for pattern in expected:
        if not isinstance(pattern, str):
            return assertion_result(False, "regex values must be strings")
        try:
            matched = re.search(pattern, output, flags=re.MULTILINE)
        except re.error as exc:
            return assertion_result(False, f"Invalid regex '{pattern}': {exc}")
        if not matched:
            return assertion_result(False, f"Regex did not match: {pattern}")
    return assertion_result(True, "regex passed")


def extract_json(output):
    # type: (str) -> Tuple[Optional[Any], Optional[str]]
    stripped = output.strip()
    try:
        return json.loads(stripped), None
    except json.JSONDecodeError:
        pass

    fence_pattern = re.compile(r"```(?:json)?\s*(.*?)```", re.IGNORECASE | re.DOTALL)
    for match in fence_pattern.finditer(output):
        candidate = match.group(1).strip()
        try:
            return json.loads(candidate), None
        except json.JSONDecodeError:
            continue

    return None, "model output is not valid JSON"


def format_value(value):
    # type: (Any) -> str
    return json.dumps(value, ensure_ascii=False)


def assert_json_keys(output, expected):
    # type: (str, Any) -> Dict[str, Any]
    if not isinstance(expected, list):
        return assertion_result(False, "json_keys must be a list of keys")
    parsed, error = extract_json(output)
    if error:
        return assertion_result(False, error)

    if not isinstance(parsed, dict):
        return assertion_result(False, "Model output is valid JSON, but it is not a JSON object")

    missing = [key for key in expected if key not in parsed]
    if missing:
        return assertion_result(False, f"missing json key: {missing[0]}")
    return assertion_result(True, "json_keys passed")


def assert_json_equals(output, expected):
    # type: (str, Any) -> Dict[str, Any]
    if not isinstance(expected, dict):
        return assertion_result(False, "json_equals must be a YAML object")
    parsed, error = extract_json(output)
    if error:
        return assertion_result(False, error)
    if not isinstance(parsed, dict):
        return assertion_result(False, "Model output is valid JSON, but it is not a JSON object")

    for key, expected_value in expected.items():
        if key not in parsed:
            return assertion_result(False, f"missing json key: {key}")
        actual_value = parsed[key]
        if actual_value != expected_value:
            return assertion_result(
                False,
                f"json value mismatch: {key} expected {format_value(expected_value)} but got {format_value(actual_value)}",
            )
    return assertion_result(True, "json_equals passed")


def parse_json_path(path):
    # type: (str) -> Optional[List[Any]]
    if not isinstance(path, str) or not path:
        return None

    tokens = []
    for part in path.split("."):
        if not part:
            return None
        position = 0
        match = re.match(r"^[A-Za-z_][A-Za-z0-9_-]*", part)
        if not match:
            return None
        tokens.append(match.group(0))
        position = match.end()

        while position < len(part):
            index_match = re.match(r"\[(\d+)\]", part[position:])
            if not index_match:
                return None
            tokens.append(int(index_match.group(1)))
            position += index_match.end()

    return tokens


def get_json_path_value(data, path):
    # type: (Any, str) -> Tuple[bool, Any]
    tokens = parse_json_path(path)
    if tokens is None:
        return False, None

    current = data
    for token in tokens:
        if isinstance(token, int):
            if not isinstance(current, list) or token >= len(current):
                return False, None
            current = current[token]
        else:
            if not isinstance(current, dict) or token not in current:
                return False, None
            current = current[token]
    return True, current


def assert_json_path(output, expected):
    # type: (str, Any) -> Dict[str, Any]
    if not isinstance(expected, dict):
        return assertion_result(False, "json_path must be a YAML object")
    parsed, error = extract_json(output)
    if error:
        return assertion_result(False, error)

    for path, expected_value in expected.items():
        found, actual_value = get_json_path_value(parsed, path)
        if not found:
            return assertion_result(False, f"missing json path: {path}")
        if actual_value != expected_value:
            return assertion_result(
                False,
                f"json path mismatch: {path} expected {format_value(expected_value)} but got {format_value(actual_value)}",
            )
    return assertion_result(True, "json_path passed")


def run_assertions(output, assertions):
    # type: (str, Dict[str, Any]) -> List[str]
    if not isinstance(assertions, dict):
        return ["assertions must be a YAML object"]

    checks = {
        "contains": assert_contains,
        "not_contains": assert_not_contains,
        "regex": assert_regex,
        "json_keys": assert_json_keys,
        "json_equals": assert_json_equals,
        "json_path": assert_json_path,
    }
    failures = []

    for name, expected in assertions.items():
        check = checks.get(name)
        if check is None:
            failures.append(f"Unsupported assertion type: {name}")
            continue
        result = check(output, expected)
        if not result["passed"]:
            failures.append(result["message"])

    return failures


def simulated_dry_run_output(assertions):
    # type: (Dict[str, Any]) -> str
    if not isinstance(assertions, dict):
        return "[dry-run]"

    simulated = {}
    if isinstance(assertions.get("json_equals"), dict):
        simulated.update(assertions["json_equals"])
    if isinstance(assertions.get("json_path"), dict):
        for path, expected_value in assertions["json_path"].items():
            set_json_path_value(simulated, path, expected_value)
    if isinstance(assertions.get("json_keys"), list):
        for key in assertions["json_keys"]:
            if isinstance(key, str) and key not in simulated:
                simulated[key] = "[dry-run]"

    if simulated:
        return json.dumps(simulated, ensure_ascii=False)

    regex_assertion = assertions.get("regex")
    if isinstance(regex_assertion, str):
        return regex_assertion
    if isinstance(regex_assertion, list) and regex_assertion:
        return str(regex_assertion[0])

    contains_assertion = assertions.get("contains")
    if isinstance(contains_assertion, str):
        return contains_assertion
    if isinstance(contains_assertion, list):
        return " ".join(str(item) for item in contains_assertion)

    return "[dry-run]"


def set_json_path_value(data, path, value):
    # type: (Dict[str, Any], str, Any) -> None
    tokens = parse_json_path(path)
    if not tokens:
        return

    current = data
    index = 0
    while index < len(tokens):
        token = tokens[index]
        last = index == len(tokens) - 1
        next_token = None if last else tokens[index + 1]

        if isinstance(token, int):
            return

        if last:
            current[token] = value
            return

        if isinstance(next_token, int):
            existing = current.get(token)
            if not isinstance(existing, list):
                existing = []
                current[token] = existing
            while len(existing) <= next_token:
                existing.append({})
            if index + 1 == len(tokens) - 1:
                existing[next_token] = value
                return
            if not isinstance(existing[next_token], dict):
                existing[next_token] = {}
            current = existing[next_token]
            index += 2
            continue
        else:
            existing = current.get(token)
            if not isinstance(existing, dict):
                existing = {}
                current[token] = existing
            current = existing
        index += 1


def print_case_header(index, total, name):
    # type: (int, int, str) -> None
    print(f"[{index}/{total}] {name}")


def print_result(result):
    # type: (Dict[str, Any]) -> None
    status = "passed" if result["passed"] else "failed"
    print(f"  {status} ({result['duration_ms']} ms)")
    if result["total_tokens"] is not None:
        print(
            "  tokens: "
            f"prompt={result['prompt_tokens'] or 0}, "
            f"completion={result['completion_tokens'] or 0}, "
            f"total={result['total_tokens'] or 0}"
        )
    if result["failure_reasons"]:
        for reason in result["failure_reasons"]:
            print(f"  reason: {reason}")


def format_text_report(file_path, base_url, model, dry_run, results):
    # type: (str, str, str, bool, List[Dict[str, Any]]) -> str
    lines = [
        "Prompt CI",
        f"file: {file_path}",
        f"base_url: {base_url}",
        f"model: {model}",
        f"dry_run: {str(dry_run).lower()}",
        "",
    ]

    total = len(results)
    for index, result in enumerate(results, start=1):
        lines.append(f"[{index}/{total}] {result['name']}")
        if result["dry_run"]:
            lines.append(f"  model: {result['model'] or model}")
            lines.append(f"  messages: {result['message_count']}")
            lines.append("  dry-run: skipped API request and assertions")

        status = "passed" if result["passed"] else "failed"
        lines.append(f"  {status} ({result['duration_ms']} ms)")
        if result["total_tokens"] is not None:
            lines.append(
                "  tokens: "
                f"prompt={result['prompt_tokens'] or 0}, "
                f"completion={result['completion_tokens'] or 0}, "
                f"total={result['total_tokens'] or 0}"
            )
        for reason in result["failure_reasons"]:
            lines.append(f"  reason: {reason}")
        lines.append("")

    summary = build_summary(results)
    lines.append(
        f"Summary: {summary['passed']} passed, {summary['failed']} failed, {summary['total']} total"
    )
    return "\n".join(lines)


def build_summary(results):
    # type: (List[Dict[str, Any]]) -> Dict[str, Any]
    total = len(results)
    passed = sum(1 for result in results if result["passed"])
    failed = total - passed
    prompt_tokens = sum(result.get("prompt_tokens") or 0 for result in results)
    completion_tokens = sum(result.get("completion_tokens") or 0 for result in results)
    total_tokens = sum(result.get("total_tokens") or 0 for result in results)
    duration_ms = sum(result["duration_ms"] for result in results)
    pass_rate = round(float(passed) / total, 4) if total else 0.0
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": pass_rate,
        "duration_ms": duration_ms,
        "total_tokens": total_tokens,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
    }


def build_json_report(results):
    # type: (List[Dict[str, Any]]) -> Dict[str, Any]
    return {
        "summary": build_summary(results),
        "cases": [
            {
                "name": result["name"],
                "status": "passed" if result["passed"] else "failed",
                "prompt": result["prompt"],
                "output": result["output"],
                "duration_ms": result["duration_ms"],
                "usage": {
                    "prompt_tokens": result.get("prompt_tokens") or 0,
                    "completion_tokens": result.get("completion_tokens") or 0,
                    "total_tokens": result.get("total_tokens") or 0,
                },
                "failures": result["failure_reasons"],
            }
            for result in results
        ],
    }


def build_junit_report(results):
    # type: (List[Dict[str, Any]]) -> str
    summary = build_summary(results)
    suite = ET.Element(
        "testsuite",
        {
            "name": "Prompt CI",
            "tests": str(summary["total"]),
            "failures": str(summary["failed"]),
            "time": f"{summary['duration_ms'] / 1000.0:.3f}",
        },
    )

    for result in results:
        testcase = ET.SubElement(
            suite,
            "testcase",
            {
                "classname": "PromptCI",
                "name": xml_safe(result["name"]),
                "time": f"{result['duration_ms'] / 1000.0:.3f}",
            },
        )
        if result["failure_reasons"]:
            failure_text = "\n".join(xml_safe(reason) for reason in result["failure_reasons"])
            if result["output"]:
                failure_text += "\n\nOutput:\n" + xml_safe(result["output"])
            failure = ET.SubElement(
                testcase,
                "failure",
                {"message": xml_safe("; ".join(result["failure_reasons"]))},
            )
            failure.text = failure_text

    return ET.tostring(suite, encoding="unicode")


def xml_safe(value):
    # type: (Any) -> str
    text = str(value)
    return "".join(
        char
        for char in text
        if char in ("\t", "\n", "\r") or ord(char) >= 0x20
    )


def write_or_print(content, output_path):
    # type: (str, Optional[str]) -> None
    if output_path:
        with open(output_path, "w", encoding="utf-8") as file:
            file.write(content)
            if not content.endswith("\n"):
                file.write("\n")
    else:
        print(content)


def run_case(
    case,
    base_url,
    api_key,
    model,
    dry_run,
    timeout,
):
    # type: (Dict[str, Any], str, Optional[str], str, bool, int) -> Dict[str, Any]
    name = str(case.get("name") or "unnamed case")
    started = time.perf_counter()

    try:
        messages = normalize_messages(case)
    except ValueError as exc:
        return case_result(
            name=name,
            passed=False,
            duration_ms=0,
            failure_reasons=[str(exc)],
        )

    prompt_text = prompt_text_from_messages(messages)
    if dry_run:
        assertions = case.get("assertions", case.get("expect", {}))
        output = simulated_dry_run_output(assertions)
        duration_ms = int((time.perf_counter() - started) * 1000)
        return case_result(
            name=name,
            passed=True,
            duration_ms=duration_ms,
            prompt=prompt_text,
            output=output,
            dry_run=True,
            model=str(case.get("model") or model),
            message_count=len(messages),
        )

    try:
        output, usage = call_chat_completion(
            base_url,
            api_key or "",
            str(case.get("model") or model),
            messages,
            float(case.get("temperature", 0)),
            timeout,
        )
        assertions = case.get("assertions", case.get("expect", {}))
        failures = run_assertions(output, assertions)
    except RuntimeError as exc:
        failures = [str(exc)]
        usage = {}

    usage = safe_usage(usage)
    duration_ms = int((time.perf_counter() - started) * 1000)
    return case_result(
        name=name,
        passed=not failures,
        duration_ms=duration_ms,
        prompt=prompt_text,
        output=output if "output" in locals() else "",
        prompt_tokens=usage.get("prompt_tokens"),
        completion_tokens=usage.get("completion_tokens"),
        total_tokens=usage.get("total_tokens"),
        failure_reasons=failures,
    )


def run_command(args):
    # type: (argparse.Namespace) -> int
    data = load_yaml(args.file)
    base_url = args.base_url or data.get("base_url") or os.getenv("PROMPT_CI_BASE_URL") or DEFAULT_BASE_URL
    model = args.model or data.get("model") or os.getenv("PROMPT_CI_MODEL") or DEFAULT_MODEL
    timeout = int(args.timeout or data.get("timeout", 60))
    api_key = None if args.dry_run else get_api_key()

    cases = data["cases"]
    results = []

    for index, case in enumerate(cases, start=1):
        if not isinstance(case, dict):
            result = case_result(
                name=f"case {index}",
                passed=False,
                duration_ms=0,
                failure_reasons=["case must be a YAML object"],
            )
            results.append(result)
            continue

        result = run_case(
            case,
            base_url,
            api_key,
            model,
            args.dry_run,
            timeout,
        )
        results.append(result)

    if args.report == "json":
        content = json.dumps(build_json_report(results), ensure_ascii=False, indent=2)
        write_or_print(content, args.output)
    elif args.report == "junit":
        content = build_junit_report(results)
        write_or_print(content, args.output)
    else:
        content = format_text_report(args.file, base_url, model, args.dry_run, results)
        write_or_print(content, args.output)

    summary = build_summary(results)
    return 0 if summary["failed"] == 0 else 1


def build_parser():
    # type: () -> argparse.ArgumentParser
    parser = argparse.ArgumentParser(
        prog="prompt_ci.py",
        description="Run prompt regression tests from YAML.",
    )
    subparsers = parser.add_subparsers(dest="command")

    run_parser = subparsers.add_parser("run", help="run a YAML prompt test file")
    run_parser.add_argument("file", help="path to a YAML test file")
    run_parser.add_argument("--dry-run", action="store_true", help="validate cases without calling the API")
    run_parser.add_argument("--base-url", help="OpenAI-compatible API base URL")
    run_parser.add_argument("--model", help="model name to use")
    run_parser.add_argument("--timeout", type=int, default=60, help="API timeout in seconds")
    run_parser.add_argument(
        "--report",
        choices=["text", "json", "junit"],
        default="text",
        help="report format to print or write",
    )
    run_parser.add_argument("--output", help="write the selected report to a file")
    run_parser.set_defaults(func=run_command)

    return parser


def main(argv=None):
    # type: (Optional[List[str]]) -> int
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 1
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
