import asyncio
import pytest
from unittest.mock import MagicMock, patch, PropertyMock
from keepa import AsyncKeepa
import aiohttp

@pytest.mark.asyncio
async def test_session_reuse():
    """
    Test that AsyncKeepa reuses aiohttp.ClientSession across multiple requests.
    """
    api = await AsyncKeepa.create("fake_key")

    # We want to count how many times ClientSession is initialized.
    # We patch aiohttp.ClientSession and see how many times it is called.

    with patch("aiohttp.ClientSession") as mock_session_cls:
        # Mock the session instance and its context manager behavior
        mock_session_instance = mock_session_cls.return_value

        # When we access api.session, it checks if self._session is None.
        # It is None, so it calls aiohttp.ClientSession().
        # This returns mock_session_instance.
        # api._session becomes mock_session_instance.

        # Then _request calls self.session.get().

        # Mock the response from session.get
        mock_response = MagicMock()
        mock_response.status = 200

        async def resp_aenter(*args):
            return mock_response
        async def resp_aexit(*args):
            pass

        mock_response.__aenter__ = resp_aenter
        mock_response.__aexit__ = resp_aexit

        async def json():
            return {
                "tokensLeft": 10,
                "refillIn": 0,
                "refillRate": 10,
                "timestamp": 123456789,
                "products": []
            }
        mock_response.json = json

        # Configure session.get to return our mock response
        mock_session_instance.get.return_value = mock_response

        # IMPORTANT: AsyncKeepa.session property checks for .closed
        # We must ensure our mock session has .closed = False
        type(mock_session_instance).closed = PropertyMock(return_value=False)

        # Make two requests
        await api._request("product", {"asin": "test1"})
        await api._request("product", {"asin": "test2"})

        # Assertions
        assert mock_session_cls.call_count == 1, f"Expected 1 session creation, got {mock_session_cls.call_count}"

@pytest.mark.asyncio
async def test_explicit_close():
    """Test that we can explicitly close the session."""
    api = await AsyncKeepa.create("fake_key")

    with patch("aiohttp.ClientSession") as mock_session_cls:
        mock_session_instance = mock_session_cls.return_value
        mock_session_instance.close.return_value = asyncio.Future()
        mock_session_instance.close.return_value.set_result(None)
        type(mock_session_instance).closed = PropertyMock(return_value=False)

        # Trigger session creation
        _ = api.session
        assert mock_session_cls.call_count == 1

        await api.close()

        # Verify close was called on the session
        assert mock_session_instance.close.called

        # Verify internal reference is cleared
        assert api._session is None

@pytest.mark.asyncio
async def test_context_manager():
    """Test using AsyncKeepa as a context manager."""

    with patch("aiohttp.ClientSession") as mock_session_cls:
        mock_session_instance = mock_session_cls.return_value
        mock_session_instance.close.return_value = asyncio.Future()
        mock_session_instance.close.return_value.set_result(None)
        type(mock_session_instance).closed = PropertyMock(return_value=False)

        async with await AsyncKeepa.create("fake_key") as api:
            # Trigger session creation
            _ = api.session
            assert mock_session_cls.call_count == 1

        # Verify close was called on exit
        assert mock_session_instance.close.called
