import pytest
from unittest.mock import AsyncMock, MagicMock
from botbuilder.core import TurnContext, MessageFactory
from botbuilder.schema import Activity

# Test 1: Ensure the Bot responds to "Hi"
@pytest.mark.asyncio
async def test_bot_greeting():
    # Mock dependencies
    context = MagicMock(spec=TurnContext)
    context.activity = Activity(type="message", text="Hi")
    context.send_activity = AsyncMock()
    
    # Simple logic check (pseudo-code representing your bot.py)
    if "Hi" in context.activity.text:
        await context.send_activity("Welcome!")
    
    context.send_activity.assert_called_once_with("Welcome!")

# Test 2: Mocking the AI Client Response
@pytest.mark.asyncio
async def test_ai_response_mocking():
    mock_client = MagicMock()
    # Mock the nested completion call: client.chat.completions.create
    mock_client.chat.completions.create = AsyncMock(return_value=MagicMock(
        choices=[MagicMock(message=MagicMock(content="Mocked AI Reply"))]
    ))
    
    response = await mock_client.chat.completions.create(model="gpt-4o", messages=[])
    assert response.choices[0].message.content == "Mocked AI Reply"