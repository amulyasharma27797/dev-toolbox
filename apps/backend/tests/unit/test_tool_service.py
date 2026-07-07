import json

import pytest

from app.services.tool_service import ToolError, ToolService


def test_json_format() -> None:
    result = ToolService.json_tool('{"a":1}', "format")
    assert '"a": 1' in result.output


def test_json_minify() -> None:
    result = ToolService.json_tool('{"a": 1}', "minify")
    assert result.output == '{"a":1}'


def test_json_validate_valid() -> None:
    result = ToolService.json_tool("[]", "validate")
    assert result.output == {"valid": True}


def test_json_invalid_raises() -> None:
    with pytest.raises(ToolError) as exc:
        ToolService.json_tool("{bad", "format")
    assert exc.value.code == "invalid_json"


def test_jwt_decode_valid() -> None:
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.signature"
    result = ToolService.jwt_decode(token)
    assert result.output["header"]["alg"] == "HS256"
    assert result.output["payload"]["sub"] == "1234567890"


def test_jwt_decode_malformed() -> None:
    with pytest.raises(ToolError):
        ToolService.jwt_decode("not-a-jwt")


def test_base64_round_trip() -> None:
    encoded = ToolService.base64_tool("hello", "encode")
    decoded = ToolService.base64_tool(encoded.output, "decode")
    assert decoded.output == "hello"


def test_base64_invalid_decode() -> None:
    with pytest.raises(ToolError):
        ToolService.base64_tool("%%%", "decode")


def test_regex_match_and_groups() -> None:
    result = ToolService.regex_test(r"(\w+)@(\w+)", "a@b", "i")
    assert result.output["match_count"] == 1
    assert result.output["matches"][0]["groups"] == ["a", "b"]


def test_regex_invalid_pattern() -> None:
    with pytest.raises(ToolError):
        ToolService.regex_test("[", "test")


def test_uuid_generate_bounds() -> None:
    result = ToolService.uuid_generate(3)
    uuids = result.output["uuids"]
    assert len(uuids) == 3
    assert all(isinstance(value, str) for value in uuids)


def test_uuid_metadata() -> None:
    result = ToolService.uuid_generate(2)
    assert result.metadata == {"count": 2}
    assert len(json.dumps(result.output)) > 0
