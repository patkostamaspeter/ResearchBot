import pytest
from unittest.mock import MagicMock, AsyncMock  # <--- ADD THIS LINE
from botbuilder.testing import DialogTestClient
from botbuilder.core import MemoryStorage, ConversationState, UserState
from dialogs.main_dialog import MainDialog

@pytest.mark.asyncio
async def test_workflow_selection():
    # 1. Setup State and Mocks
    storage = MemoryStorage()
    convo_state = ConversationState(storage)
    user_state = UserState(storage)
    
    # Mock the AI Client so the integration test doesn't fail on API keys
    mock_ai = MagicMock() 
    mock_config = MagicMock(AI_MODEL_DEPLOYMENT_NAME="gpt-4o")
    
    # 2. Initialize Dialog and Test Client
    dialog = MainDialog(user_state, convo_state, mock_ai, mock_config)
    client = DialogTestClient("test", dialog)

    # 3. Simulate the conversation
    reply = await client.send_activity("Hi")
    assert "How can I assist you?" in reply.text # Checks if ChoicePrompt appeared
    
    reply = await client.send_activity("Data Analysis")
    assert "Initializing Data Analysis" in reply.text # Checks routing logic