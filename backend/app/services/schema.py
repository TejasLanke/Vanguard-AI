"""Schema discovery service seam."""

from app.schemas.schema import SchemaResponse


class SchemaService:
    """Coordinates future schema lookup clients."""

    async def get_schema(self) -> SchemaResponse:
        """Return an empty schema contract until a SIEM adapter is enabled."""

        return SchemaResponse(status="not_configured", connection="elastic", indices=[], fields={})
