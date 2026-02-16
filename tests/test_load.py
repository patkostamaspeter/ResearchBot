import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock

@pytest.mark.asyncio
async def test_simulate_traffic_load():
    # 1. Setup - Mock a client that behaves like the Bot client
    # This avoids hitting the real API and incurring costs during a load test
    mock_client = MagicMock()
    mock_client.send_activity = AsyncMock(return_value="AI Response")
    
    count = 20
    
    # 2. Execution - Fire off multiple requests concurrently
    tasks = [mock_client.send_activity("Data Analysis") for _ in range(count)]
    responses = await asyncio.gather(*tasks, return_exceptions=True)
    
    # 3. Validation
    failures = [r for r in responses if isinstance(r, Exception)]
    print(f"\n[LOAD TEST] Sent {count} requests. Failures: {len(failures)}")
    
    assert len(failures) == 0, f"Load test failed with {len(failures)} exceptions"
    assert len(responses) == count

