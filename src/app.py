import sys
import os
import traceback
import logging
logging.basicConfig(level=logging.INFO, filename='bot.log', format='%(asctime)s - %(levelname)s - %(message)s')
from datetime import datetime
from aiohttp import web
from aiohttp.web import Request, Response, json_response

# 1. Bot Framework and Azure AI Imports
#from azure.ai.projects.aio import AIProjectClient
#from azure.identity.aio import DefaultAzureCredential
from openai import AsyncAzureOpenAI

from botbuilder.core import (
    MemoryStorage,
    ConversationState,
    UserState,
    TurnContext,
)
from botbuilder.core.integration import aiohttp_error_middleware
from botbuilder.integration.aiohttp import (
    CloudAdapter, 
    ConfigurationBotFrameworkAuthentication
)
from botbuilder.schema import Activity, ActivityTypes

# 2. Local Project Imports
from config import DefaultConfig
from bot import ResearchBot
from dialogs.main_dialog import MainDialog

# Load configuration
CONFIG = DefaultConfig()

# 3. Initialize Adapter and Auth
AUTH_CONFIG = ConfigurationBotFrameworkAuthentication(CONFIG)
ADAPTER = CloudAdapter(AUTH_CONFIG)

# 4. Initialize AI Project Client (The Brain)
# Updated section in app.py
# async def create_project_client():
#     credential = DefaultAzureCredential()
#     
    # NEW: Initialize using the project endpoint URL directly
#     client = AIProjectClient(
#         endpoint=CONFIG.PROJECT_ENDPOINT,
#         credential=credential
#     )
#     return client

# 4. Initialize direct Azure OpenAI Client
async def create_openai_client():
    return AsyncAzureOpenAI(
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        api_key=os.getenv("AZURE_OPENAI_KEY"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION")
    )

# Error Handler
async def on_error(context: TurnContext, error: Exception):
    logging.info(f"\n [on_turn_error] unhandled error: {error}")
    traceback.print_exc()
    await context.send_activity("The bot encountered an error or bug.")
    if context.activity.channel_id == "emulator":
        trace_activity = Activity(
            label="TurnError",
            name="on_turn_error Trace",
            timestamp=datetime.utcnow(),
            type=ActivityTypes.trace,
            value=f"{error}",
            value_type="https://www.botframework.com/schemas/error",
        )
        await context.send_activity(trace_activity)
    await CONVERSATION_STATE.delete(context)

ADAPTER.on_turn_error = on_error

# 5. State Management Setup
STORAGE = MemoryStorage()
USER_STATE = UserState(STORAGE)
CONVERSATION_STATE = ConversationState(STORAGE)

# 6. Messaging Endpoint
# Updated messaging endpoint in app.py
async def messages(req: Request) -> Response:
    # 1. Basic check for JSON content
    if "application/json" in req.content_type:
        body = await req.json()
    else:
        return Response(status=415)

    # 2. Re-create the activity object
    activity = Activity().deserialize(body)
    auth_header = req.headers.get("Authorization", "")

    # RETRIEVE the bot from the application state
    # This was the missing line causing the NameError
    bot = req.app["bot"]

    # 3. FIX: Use the adapter's integrated process method
    # Instead of manual process_activity, this handles the internal Auth results
    try:
        # Pass req.app["bot"] directly to ensure state is maintained
        response = await ADAPTER.process(req, bot)
        
        if response:
            return json_response(data=response.body, status=response.status)
        return Response(status=201)
        
    except Exception as e:
        logging.info(f"Error during activity processing: {e}")
        traceback.print_exc()
        return Response(status=500)

# 7. App Initialization and Cleanup
# async def on_startup(app):
#     # 1. Initialize the AI Project Client
#     app["project_client"] = await create_project_client()
    
    # 2. FIX: Pass the project_client and CONFIG to MainDialog
    # This resolves: TypeError: MainDialog.__init__() missing 2 required positional arguments
#     dialog = MainDialog(
#         USER_STATE, 
#         CONVERSATION_STATE, 
#         app["project_client"], 
#         CONFIG
#     )

# 7. In on_startup
async def on_startup(app):
    # Initialize the direct AI client
    app["ai_client"] = await create_openai_client()
    
    # Inject it into your bot and dialog
    dialog = MainDialog(USER_STATE, CONVERSATION_STATE, app["ai_client"], CONFIG)
    app["bot"] = ResearchBot(CONVERSATION_STATE, USER_STATE, dialog, CONFIG, app["ai_client"])
    logging.info("✓ Successfully initialized Azure OpenAI Client")

    # 3. Pass the same objects to the ResearchBot
#    app["bot"] = ResearchBot(
#        CONVERSATION_STATE, 
#        USER_STATE, 
#        dialog, 
#        CONFIG, 
#        app["project_client"]
#    )
    
#    print("✓ Successfully initialized AIProjectClient, MainDialog, and ResearchBot")

async def on_cleanup(app):
    # Properly close the project client and credential
    await app["project_client"].close()

# 8. Start Server
APP = web.Application(middlewares=[aiohttp_error_middleware])
APP.router.add_post("/api/messages", messages)
APP.on_startup.append(on_startup)
APP.on_cleanup.append(on_cleanup)

if __name__ == "__main__":
    try:
        logging.info(f"Server listening at http://localhost:{CONFIG.PORT}/api/messages")
        web.run_app(APP, host="localhost", port=CONFIG.PORT)
    except Exception as error:
        raise error
