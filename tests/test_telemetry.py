from datetime import datetime, timezone
from core import telemetry

def test_messages():
    n = telemetry.nodes()[0]
    m = telemetry.message(n, datetime.now(timezone.utc))
    assert telemetry.error(m) is None
    assert telemetry.error(m | {"vwc": [2, 2, 2]})
    assert telemetry.error({})
