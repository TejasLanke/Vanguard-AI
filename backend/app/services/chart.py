"""Chart service seam."""


class ChartService:
    """Reserved for chart specifications and aggregation output."""

    async def create_chart(self, chart_type: str) -> dict[str, str]:
        """Return placeholder chart status."""

        return {"chart_type": chart_type, "status": "not_implemented"}
