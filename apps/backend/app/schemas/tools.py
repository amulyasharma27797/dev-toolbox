from typing import Any, Literal

from pydantic import BaseModel, Field


class JsonToolRequest(BaseModel):
    input: str = Field(min_length=1)
    operation: Literal["format", "minify", "validate"]


class JwtDecodeRequest(BaseModel):
    token: str = Field(min_length=1)


class Base64ToolRequest(BaseModel):
    input: str = Field(min_length=1)
    operation: Literal["encode", "decode"]


class RegexToolRequest(BaseModel):
    pattern: str = Field(min_length=1)
    test_string: str = ""
    flags: str | None = Field(default=None, max_length=10)


class UuidToolRequest(BaseModel):
    count: int = Field(default=1, ge=1, le=100)


class ToolSuccessEnvelope(BaseModel):
    success: Literal[True] = True
    data: dict[str, Any]
    error: None = None
    meta: None = None
