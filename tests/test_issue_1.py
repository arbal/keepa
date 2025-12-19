import asyncio
import time
import pytest
from unittest.mock import MagicMock, patch
from keepa import AsyncKeepa

@pytest.mark.asyncio
async def test_async_retry_sleep_usage():
    """
    Test that AsyncKeepa._request uses asyncio.sleep, not time.sleep,
    when retrying on 429 errors.
    """
    api = await AsyncKeepa.create("fake_key")

    # Mock time.sleep to raise an exception if called
    with patch("time.sleep", side_effect=RuntimeError("Blocking time.sleep called in async code!")):

        # Mock asyncio.sleep to track calls
        with patch("asyncio.sleep", new_callable=MagicMock) as mock_async_sleep:
            mock_async_sleep.return_value = asyncio.Future()
            mock_async_sleep.return_value.set_result(None)

            # We need to mock aiohttp.ClientSession so we can control the response
            # First call returns 429, second call returns 200

            # Helper to create a mocked response
            def create_mock_response(status, data):
                mock_resp = MagicMock()
                mock_resp.status = status

                # Mock async context manager for response
                async def __aenter__(*args):
                    return mock_resp
                async def __aexit__(*args):
                    pass

                mock_resp.__aenter__ = __aenter__
                mock_resp.__aexit__ = __aexit__

                # Mock .json() method
                async def json():
                    return data
                mock_resp.json = json
                return mock_resp

            # Mock session context manager
            mock_session = MagicMock()

            # Mock session.get to return different responses
            # We need to support async with session.get(...)

            response_429 = create_mock_response(429, {
                "tokensLeft": 0,
                "refillIn": 100,
                "refillRate": 10,
                "timestamp": int(time.time() * 1000)
            })

            response_200 = create_mock_response(200, {
                "tokensLeft": 9,
                "refillIn": 0,
                "refillRate": 10,
                "timestamp": int(time.time() * 1000),
                "products": []
            })

            # We need the session.get to be a context manager that returns the response
            # Since _request creates a NEW session each time (for now), we mock ClientSession

            with patch("aiohttp.ClientSession") as mock_session_cls:
                # Configure the mock session instance
                mock_session_instance = mock_session_cls.return_value

                async def session_aenter(*args):
                    return mock_session_instance
                async def session_aexit(*args):
                    pass

                # Assign to the instance
                mock_session_instance.__aenter__ = session_aenter
                mock_session_instance.__aexit__ = session_aexit

                # Configure session.get side_effect to return 429 then 200
                mock_session_instance.get.side_effect = [response_429, response_200]

                # Call the method
                await api._request("product", {"asin": "test"})

            # Assertions
            # Verify asyncio.sleep was called
            assert mock_async_sleep.called, "asyncio.sleep should have been called"
