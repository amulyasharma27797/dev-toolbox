import base64
import json
import re
import uuid
from dataclasses import dataclass
from typing import Any

PREVIEW_MAX_BYTES = 2048

TOOL_JSON_FORMATTER = "json_formatter"
TOOL_JWT_DECODER = "jwt_decoder"
TOOL_BASE64 = "base64"
TOOL_REGEX_TESTER = "regex_tester"
TOOL_UUID_GENERATOR = "uuid_generator"


class ToolError(Exception):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(message)


@dataclass
class ToolResult:
    output: Any
    operation: str
    metadata: dict[str, Any] | None = None

    def output_text(self) -> str:
        if isinstance(self.output, str):
            return self.output
        return json.dumps(self.output, indent=2)


def truncate_preview(value: str) -> str:
    encoded = value.encode("utf-8")
    if len(encoded) <= PREVIEW_MAX_BYTES:
        return value
    return encoded[:PREVIEW_MAX_BYTES].decode("utf-8", errors="ignore")


def _decode_b64url_segment(segment: str) -> dict[str, Any]:
    padding = "=" * (-len(segment) % 4)
    try:
        decoded = base64.urlsafe_b64decode(segment + padding)
        parsed = json.loads(decoded)
    except (ValueError, json.JSONDecodeError) as exc:
        raise ToolError("invalid_jwt_segment", "Failed to decode JWT segment") from exc
    if not isinstance(parsed, dict):
        raise ToolError("invalid_jwt_segment", "JWT segment must be a JSON object")
    return parsed


def _parse_regex_flags(flags: str | None) -> int:
    if not flags:
        return 0
    flag_map = {
        "i": re.IGNORECASE,
        "m": re.MULTILINE,
        "s": re.DOTALL,
    }
    combined = 0
    for char in flags:
        if char not in flag_map:
            raise ToolError("invalid_regex_flags", f"Unsupported regex flag: {char}")
        combined |= flag_map[char]
    return combined


class ToolService:
    @staticmethod
    def json_tool(input_text: str, operation: str) -> ToolResult:
        try:
            parsed = json.loads(input_text)
        except json.JSONDecodeError as exc:
            raise ToolError("invalid_json", f"Invalid JSON: {exc.msg}") from exc

        if operation == "validate":
            return ToolResult(output={"valid": True}, operation=operation)

        if operation == "format":
            return ToolResult(
                output=json.dumps(parsed, indent=2, ensure_ascii=False),
                operation=operation,
            )

        if operation == "minify":
            return ToolResult(
                output=json.dumps(parsed, separators=(",", ":"), ensure_ascii=False),
                operation=operation,
            )

        raise ToolError("invalid_operation", f"Unsupported JSON operation: {operation}")

    @staticmethod
    def jwt_decode(token: str) -> ToolResult:
        parts = token.strip().split(".")
        if len(parts) != 3:
            raise ToolError("invalid_jwt", "JWT must contain header, payload, and signature")

        header = _decode_b64url_segment(parts[0])
        payload = _decode_b64url_segment(parts[1])
        return ToolResult(
            output={"header": header, "payload": payload},
            operation="decode",
            metadata={"signature_present": bool(parts[2])},
        )

    @staticmethod
    def base64_tool(input_text: str, operation: str) -> ToolResult:
        if operation == "encode":
            encoded = base64.b64encode(input_text.encode("utf-8")).decode("ascii")
            return ToolResult(output=encoded, operation=operation)

        if operation == "decode":
            try:
                decoded = base64.b64decode(input_text, validate=True).decode("utf-8")
            except (ValueError, UnicodeDecodeError) as exc:
                raise ToolError("invalid_base64", "Invalid Base64 input") from exc
            return ToolResult(output=decoded, operation=operation)

        raise ToolError("invalid_operation", f"Unsupported Base64 operation: {operation}")

    @staticmethod
    def regex_test(pattern: str, test_string: str, flags: str | None = None) -> ToolResult:
        try:
            compiled = re.compile(pattern, _parse_regex_flags(flags))
        except re.error as exc:
            raise ToolError("invalid_regex", f"Invalid regex pattern: {exc}") from exc

        matches = []
        for match in compiled.finditer(test_string):
            matches.append(
                {
                    "match": match.group(0),
                    "start": match.start(),
                    "end": match.end(),
                    "groups": list(match.groups()),
                }
            )

        return ToolResult(
            output={
                "matches": matches,
                "match_count": len(matches),
            },
            operation="test",
            metadata={"flags": flags or ""},
        )

    @staticmethod
    def uuid_generate(count: int) -> ToolResult:
        values = [str(uuid.uuid4()) for _ in range(count)]
        return ToolResult(
            output={"uuids": values},
            operation="generate",
            metadata={"count": count},
        )
