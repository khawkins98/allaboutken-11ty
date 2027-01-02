from ai.run import parse_copilot_output

SAMPLE = """ ! Third-party MCP servers are disabled by your organization's Copilot policy, and so is the
   built-in GitHub MCP server.

**38%** of agents worked in teams of 100 or more in October 2026.

Evidence: Figure 3 on PDF **page 5** shows **38%**.



Changes    +0 -0
AI Credits 0.21 (8s)
Tokens     ↑ 41.3k • ↓ 153 (97 reasoning)
Resume     copilot --resume=cab93b4d
"""


def test_parse_tokens():
    r = parse_copilot_output(SAMPLE, exit_code=0)
    assert (r["input_tokens"], r["output_tokens"], r["status"]) == (41300, 153, "OK")


def test_parse_answer_drops_chrome():
    answer = parse_copilot_output(SAMPLE, exit_code=0)["answer"]
    assert answer.startswith("**38%** of agents")
    assert "MCP" not in answer and "Tokens" not in answer and "Resume" not in answer


def test_parse_cached_tokens():
    r = parse_copilot_output("OK\nTokens     ↑ 19.0k (9.7k cached) • ↓ 61\n", exit_code=0)
    assert (r["input_tokens"], r["output_tokens"]) == (19000, 61)


def test_parse_small_token_counts():
    r = parse_copilot_output("OK\nTokens     ↑ 812 • ↓ 5\n", exit_code=0)
    assert (r["input_tokens"], r["output_tokens"]) == (812, 5)


def test_parse_execution_failed_is_error():
    r = parse_copilot_output('Execution failed: Model "x" is not available.\n', exit_code=1)
    assert r["status"] == "ERROR"


def test_nonzero_exit_is_error():
    assert parse_copilot_output("Tokens     ↑ 1.0k • ↓ 5\n", exit_code=124)["status"] == "ERROR"
