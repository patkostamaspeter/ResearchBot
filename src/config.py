import os
from dotenv import load_dotenv

load_dotenv()

class DefaultConfig:
    PORT = 3978
    APP_ID = os.environ.get("MicrosoftAppId", "")
    APP_PASSWORD = os.environ.get("MicrosoftAppPassword", "")
    APP_TYPE = os.environ.get("MicrosoftAppType", "MultiTenant")
    
    # Project Discovery
    PROJECT_ENDPOINT = os.environ.get("AZURE_EXISTING_AIPROJECT_ENDPOINT", "")
    PROJECT_RESOURCE_ID = os.environ.get("AZURE_EXISTING_AIPROJECT_RESOURCE_ID", "")
    
    # AI Inference
    AI_MODEL_DEPLOYMENT_NAME = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4o")
    OPENAI_API_VERSION = os.environ.get("OPENAI_API_VERSION", "2024-08-01-preview")