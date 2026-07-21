"""Elasticsearch integration response contracts."""

from pydantic import BaseModel


class ElasticHealthResponse(BaseModel):
    status: str
    cluster_name: str | None = None
    number_of_nodes: int | None = None
    timed_out: bool | None = None
    endpoint: str


class ElasticClusterResponse(BaseModel):
    cluster_name: str | None = None
    cluster_uuid: str | None = None
    version: str | None = None
    tagline: str | None = None


class ElasticIndex(BaseModel):
    index: str
    health: str | None = None
    status: str | None = None
    docs_count: str | None = None
    store_size: str | None = None


class ElasticIndicesResponse(BaseModel):
    indices: list[ElasticIndex]


class ConnectionTestResponse(BaseModel):
    status: str
    message: str
    endpoint: str
