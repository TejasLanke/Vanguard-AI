"""Schema discovery contracts."""

from pydantic import BaseModel


class SchemaResponse(BaseModel):
    status: str
    connection: str
    indices: list[str]
    fields: dict[str, object]
