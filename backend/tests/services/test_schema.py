"""Schema flattening tests using a fake client, never a live SIEM."""

import pytest

from app.services.schema import SchemaCache, SchemaService


class FakeElasticClient:
    endpoint = "https://elastic.test:9200"

    async def get_mapping(self, index: str) -> dict[str, object]:
        return {index: {"mappings": {"properties": {"host": {"properties": {"name": {"type": "keyword"}}}, "event": {"properties": {"kind": {"type": "keyword"}}}}}}}


@pytest.mark.asyncio
async def test_schema_service_flattens_nested_mapping_and_caches() -> None:
    service = SchemaService(FakeElasticClient(), SchemaCache())  # type: ignore[arg-type]
    first = await service.get_schema("security-events-*")
    second = await service.get_schema("security-events-*")
    assert {field.path for field in first.fields} == {"host", "host.name", "event", "event.kind"}
    assert first.cached is False
    assert second.cached is True
