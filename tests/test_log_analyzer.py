
from app.tools.log_analyzer import analyze_logs


def test_payment_api_logs():
    result = analyze_logs("payment-api")

    assert result["total_logs"] == 8
    assert result["error_count"] == 2
    assert result["warning_count"] == 3

    print("Payment API log analysis passed")
    print("Total logs:", result["total_logs"])
    print("Errors:", result["error_count"])
    print("Warnings:", result["warning_count"])


def test_database_service_logs():
    result = analyze_logs("database-service")

    assert result["total_logs"] == 6
    assert result["error_count"] == 2
    assert result["warning_count"] == 2

    print("\nDatabase service log analysis passed")
    print("Total logs:", result["total_logs"])
    print("Errors:", result["error_count"])
    print("Warnings:", result["warning_count"])


if __name__ == "__main__":
    test_payment_api_logs()
    test_database_service_logs()
