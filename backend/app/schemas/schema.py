"""Schema discovery contracts."""

from pydantic import BaseModel


class SchemaResponse(BaseModel):
    status: str
    connection: str
    index: str
    fields: list["SchemaField"]
    cached: bool = False


class SchemaField(BaseModel):
    path: str
    field_type: str
    ecs_type: str | None = None
    searchable: bool = True
    aggregatable: bool = False
