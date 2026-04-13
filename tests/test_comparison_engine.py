import pytest
from unittest import mock
import comparison_engine
import requests
from datetime import datetime

# Fixtures for test data
@pytest.fixture
def mock_metrics_data():
    return {
        "environment": "production",
        "build_id": "12345",
        "latencies": [100, 120, 110, 95, 105],
        "timestamp": datetime.now().isoformat()
    }

@pytest.fixture
def mock_compare_result():
    return {
        "difference_ms": 15,
        "improvement": True,
        "avg_latency_a": 106,
        "avg_latency_b": 121,
        "comparison_id": "cmp_001"
    }

@pytest.fixture
def mock_request_success():
    response = mock.Mock()
    response.status_code = 200
    response.json.return_value = {"status": "success", "data": []}
    return response

@pytest.fixture
def mock_request_error():
    response = mock.Mock()
    response.raise_for_status.side_effect = requests.exceptions.ConnectionError("Network failed")
    return response

@pytest.fixture(autouse=True)
def mock_requests_get():
    """Global mock for requests.get to isolate tests from external APIs."""
    with mock.patch('comparison_engine.requests.get') as mock_get:
        mock_get.return_value = mock.Mock()
        yield mock_get

class TestFetchMetrics:
    """Tests for the metrics fetching functionality."""

    def test_fetch_metrics_success(self, mock_metrics_data, mock_requests_get):
        """Verify successful fetch of latency metrics returns expected data."""
        mock_requests_get.return_value = mock.Mock()
        mock_requests_get.return_value.status_code = 200
        mock_requests_get.return_value.json.return_value = mock_metrics_data
        
        result = comparison_engine.fetch_metrics("prod", "12345")
        
        assert "latencies" in result
        assert len(result["latencies"]) == 5
        mock_requests_get.assert_called_once()

    def test_fetch_metrics_connection_error(self, mock_requests_get):
        """Verify error handling when external API is unreachable."""
        mock_requests_get.return_value = mock.Mock()
        mock_requests_get.return_value.raise_for_status.side_effect = requests.exceptions.ConnectionError
        
        with pytest.raises(requests.exceptions.ConnectionError):
            comparison_engine.fetch_metrics("prod", "12345")
        
        mock_requests_get.assert_called_once()

    def test_fetch_metrics_invalid_environment(self, mock_requests_get):
        """Verify error handling for unsupported environment parameter."""
        # Mocking the function logic directly or assuming validation inside
        # Assuming validation happens internally
        mock_requests_get.return_value = mock.Mock()
        mock_requests_get.return_value.status_code = 400
        mock_requests_get.return_value.raise_for_status.side_effect = requests.exceptions.HTTPError("400 Bad Request")

        with pytest.raises(requests.exceptions.HTTPError):
            comparison_engine.fetch_metrics("invalid_env", "12345")

        mock_requests_get.assert_called_once()

class TestCompareLatencies:
    """Tests for the core comparison logic."""

    def test_compare_latency_positive_difference(self):
        """Verify calculation of difference when latency A > latency B."""
        data_a = {"latencies": [200, 200, 200]}
        data_b = {"latencies": [100, 100, 100]}
        
        result = comparison_engine.compare_latencies(data_a, data_b)
        
        assert result["difference_ms"] == 100
        assert result["improvement"] is True

    def test_compare_latency_negative_difference(self):
        """Verify calculation of difference when latency A < latency B."""
        data_a = {"latencies": [100, 100, 100]}
        data_b = {"latencies": [200, 200, 200]}
        
        result = comparison_engine.compare_latencies(data_a, data_b)
        
        assert result["difference_ms"] == 100
        assert result["improvement"] is False

    def test_compare_latency_same_values(self):
        """Verify calculation handles identical latency values gracefully."""
        data_a = {"latencies": [100, 100, 100]}
        data_b = {"latencies": [100, 100, 100]}
        
        result = comparison_engine.compare_latencies(data_a, data_b)
        
        assert result["difference_ms"] == 0
        assert result["improvement"] is None

class TestReportGeneration:
    """Tests for report generation and file output."""

    @mock.patch('comparison_engine.open')
    def test_generate_report_successful_write(self, mock_open, mock_compare_result):
        """Verify report generation writes valid JSON to the specified path."""
        with mock.patch('comparison_engine.json.dump') as mock_dump:
            comparison_engine