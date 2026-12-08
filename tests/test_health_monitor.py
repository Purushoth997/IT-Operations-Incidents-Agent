
from app.tools.health_monitor import check_service_health


def test_payment_api_health():
    result = check_service_health("payment-api")

    assert result["found"] is True
    assert result["health"]["status"] == "degraded"
    assert len(result["findings"]) >= 2

    print("Payment API health test passed")
    print("Findings:", result["findings"])


def test_database_health():
    result = check_service_health("database-service")

    assert result["found"] is True
    assert result["health"]["connection_pool_usage_percent"] == 100
    assert any(
        "connection pool" in finding.lower()
        for finding in result["findings"]
    )

    print("\nDatabase health test passed")
    print("Findings:", result["findings"])


if __name__ == "__main__":
    test_payment_api_health()
    test_database_health()
