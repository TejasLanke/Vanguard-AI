"""Schema discovery, flattening, and in-memory caching."""

from dataclasses import dataclass, field
from time import monotonic
from typing import cast

from app.clients.elastic import ElasticClient
from app.schemas.schema import SchemaField, SchemaResponse


@dataclass
class SchemaCache:
    """Process-local schema cache owned by the application lifecycle."""

    ttl_seconds: float = 300.0
    _items: dict[str, tuple[float, list[SchemaField]]] = field(default_factory=dict)

    def get(self, index: str) -> list[SchemaField] | None:
        """Return a non-expired cached mapping, if present."""

        item = self._items.get(index)
        if item is None:
            return None
        created_at, fields = item
        if monotonic() - created_at > self.ttl_seconds:
            self._items.pop(index, None)
            return None
        return fields

    def set(self, index: str, fields: list[SchemaField]) -> None:
        """Store normalized fields for an index."""

        self._items[index] = (monotonic(), fields)

    def clear(self, index: str | None = None) -> None:
        """Clear one index or the complete cache."""

        if index is None:
            self._items.clear()
        else:
            self._items.pop(index, None)


class SchemaService:
    """Retrieves mappings from Elasticsearch and exposes flattened fields."""

    def __init__(self, client: ElasticClient, cache: SchemaCache) -> None:
        self.client = client
        self.cache = cache

    async def get_schema(self, index: str, refresh: bool = False) -> SchemaResponse:
        """Return cached or freshly fetched mapping fields."""

        if not refresh:
            cached_fields = self.cache.get(index)
            if cached_fields is not None:
                return SchemaResponse(
                    status="healthy",
                    connection="elastic",
                    index=index,
                    fields=cached_fields,
                    cached=True,
                )
        mappings = await self.client.get_mapping(index)
        fields = self._flatten_mappings(mappings)
        self.cache.set(index, fields)
        return SchemaResponse(
            status="healthy", connection="elastic", index=index, fields=fields, cached=False
        )

    @staticmethod
    def _flatten_mappings(payload: dict[str, object]) -> list[SchemaField]:
        """Flatten nested mapping properties without guessing field names."""

        flattened: list[SchemaField] = []

        def visit(properties: object, prefix: str = "") -> None:
            if not isinstance(properties, dict):
                return
            for name, raw_field in properties.items():
                if not isinstance(raw_field, dict):
                    continue
                path = f"{prefix}.{name}" if prefix else name
                field_type = str(raw_field.get("type", "object"))
                ecs_type = raw_field.get("meta", {})
                ecs_value = ecs_type.get("ecs_type") if isinstance(ecs_type, dict) else None
                flattened.append(
                    SchemaField(
                        path=path,
                        field_type=field_type,
                        ecs_type=cast(str | None, ecs_value),
                        aggregatable=field_type not in {"text", "object"},
                    )
                )
                visit(raw_field.get("properties"), path)

        for raw_index in payload.values():
            if not isinstance(raw_index, dict):
                continue
            mappings = raw_index.get("mappings")
            if isinstance(mappings, dict):
                visit(mappings.get("properties"))
        return flattened
