import pytest
import time
from unittest.mock import patch, MagicMock
import latency_tracker

@pytest.fixture
def tracker():
    """Fixture providing a fresh instance of LatencyTracker."""
    return latency_tracker.LatencyTracker()

@pytest.fixture
def mock_time():
    """Fixture to mock time.time() for deterministic test results."""
    with patch('latency_tracker.time.time') as mock:
        mock.return_value = 1700000000.0
        yield mock

@pytest.fixture
def mocked_time_values(mock_time):
    """Fixture to simulate increasing timestamps for multiple records."""
    count = [0]
    def side_effect():
        count[0] += 1
        return 1700000000.0 + (count[0] * 10)
    mock_time.side_effect = side_effect
    yield mock_time

class TestLatencyTrackerInitialization:
    def test_tracker_initializes_empty(self, tracker):
        """Verify the tracker starts with an empty records list."""
        assert tracker.get_records() == []

    def test_tracker_attributes_exist(self, tracker):
        """Verify required internal attributes are initialized."""
        assert hasattr(tracker, 'records')
        assert isinstance(tracker.records, list)

    def test_tracker_dataclass_format_available(self, tracker):
        """Verify the module dataclass is correctly defined."""
        assert hasattr(latency_tracker, 'LatencyRecord')

class TestTrackerRecordMethod:
    def test_record_success_adds_entry(self, tracker, mock_time):
        """Happy path: Verify valid data is recorded correctly."""
        tracker.record(endpoint="/api/status", latency_ms=150, status_code=200)
        records = tracker.get_records()
        assert len(records) == 1
        assert records[0].endpoint == "/api/status"

    def test_record_rejects_negative_latency(self, tracker):
        """Error path: Verify negative latency raises ValueError."""
        with pytest.raises(ValueError):
            tracker.record(endpoint="/api/status", latency_ms=-50, status_code=200)

    def test_record_accepts_zero_latency(self, tracker, mock_time):
        """Edge path: Verify zero duration is accepted."""
        tracker.record(endpoint="/api/status", latency_ms=0, status_code=200)
        records = tracker.get_records()
        assert len(records) == 1
        assert records[0].latency_ms == 0.0

class TestTrackerGetRecordsMethod:
    def test_get_records_empty_after_init(self, tracker):
        """Verify empty list is returned before any records are added."""
        result = tracker.get_records()
        assert isinstance(result, list)
        assert len(result) == 0

    def test_get_records_preserves_order(self, tracker, mocked_time_values):
        """Verify order of records is preserved as they were added."""
        tracker.record(endpoint="/api/a", latency_ms=10, status_code=200)
        tracker.record(endpoint="/api/b", latency_ms=20, status_code=200)
        records = tracker.get_records()
        assert records[0].endpoint == "/api/a"
        assert records[1].endpoint == "/api/b"

    def test_get_records_returns_independent_list(self, tracker, mocked_time_values):
        """Verify returned list is a