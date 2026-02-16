from botbuilder.dialogs import (
    ComponentDialog, WaterfallDialog, WaterfallStepContext, 
    DialogTurnResult, ChoicePrompt, PromptOptions
)
from botbuilder.dialogs.choices import Choice
from botbuilder.core import MessageFactory
import os

class MainDialog(ComponentDialog):
    def __init__(self, user_state, conversation_state, ai_client, config):
        super(MainDialog, self).__init__(MainDialog.__name__)
        
        # ai_client is now the AsyncAzureOpenAI client passed from app.py
        self.ai_client = ai_client 
        self.config = config
        
        self.user_profile_accessor = user_state.create_property("UserProfile")
        self.convo_data_accessor = conversation_state.create_property("ConversationData")

        # 1. Register Dialogs and Prompts
        self.add_dialog(ChoicePrompt(ChoicePrompt.__name__))
        self.add_dialog(WaterfallDialog("mainFlow", [
            self.selection_step,
            self.routing_step,
            self.execute_ai_step
        ]))
        
        self.initial_dialog_id = "mainFlow"

    async def selection_step(self, step_context: WaterfallStepContext) -> DialogTurnResult:
        """Ask the user which research service they need."""
        return await step_context.prompt(ChoicePrompt.__name__, PromptOptions(
            prompt=MessageFactory.text("Welcome to the AI Research Lab! How can I assist you?"),
            choices=[
                Choice("Data Collection"), 
                Choice("Data Analysis"), 
                Choice("Report Generation")
            ]
        ))

    async def routing_step(self, step_context: WaterfallStepContext) -> DialogTurnResult:
        """Store the choice and move to AI execution."""
        choice = step_context.result.value
        step_context.values["selected_workflow"] = choice
        
        await step_context.context.send_activity(f"Initializing {choice} module...")
        return await step_context.next(None)

    # In MainDialog class inside execute_ai_step
    async def execute_ai_step(self, step_context: WaterfallStepContext) -> DialogTurnResult:
        workflow = step_context.values["selected_workflow"]
        prompts = {
            "Data Collection": "You are a research expert. Help the user identify peer-reviewed sources.",
            "Data Analysis": "You are a data scientist. Help the user find trends in their research data.",
            "Report Generation": "You are a technical writer. Help the user draft an executive summary."
        }

        try:
            # FIX: Directly use self.ai_client (which is an AsyncAzureOpenAI instance)
            # Use 'await' as this is an asynchronous client
            response = await self.ai_client.chat.completions.create(
                model=self.config.AI_MODEL_DEPLOYMENT_NAME,
                messages=[
                    {"role": "system", "content": prompts.get(workflow, "You are a helpful assistant.")},
                    {"role": "user", "content": "Explain your process for this task in two sentences."}
                ]
            )
            
            # Access the response content
            ai_text = response.choices[0].message.content
            await step_context.context.send_activity(f"**AI {workflow} Assistant:** {ai_text}")
        
        except Exception as e:
            # Report the error for debugging
            await step_context.context.send_activity(f"Error connecting to AI: {str(e)}")

        return await step_context.end_dialog()