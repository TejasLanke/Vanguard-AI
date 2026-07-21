"""Wazuh Elasticsearch/OpenSearch-compatible REST client."""

from app.clients.elastic import ElasticClient


class WazuhClient(ElasticClient):
    """Use Wazuh's exposed Elasticsearch/OpenSearch endpoint for SIEM reads."""

    def __init__(
        self,
        url: str | None,
        username: str | None,
        password: str | None,
        timeout: float,
        verify_ssl: bool,
    ) -> None:
        super().__init__(url, username, password, None, timeout, verify_ssl)

    async def wazuh_api_status(self) -> str:
        """Reserve the Wazuh native API seam without implementing alert management."""

        return "not_implemented"
