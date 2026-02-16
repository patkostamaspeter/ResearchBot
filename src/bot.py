from botbuilder.core import ActivityHandler, ConversationState, UserState, TurnContext
from botbuilder.dialogs import Dialog, DialogExtensions

class ResearchBot(ActivityHandler):
    def __init__(
        self, 
        conversation_state: ConversationState, 
        user_state: UserState, 
        dialog: Dialog,
        config,
        project_client # This is the AsyncAzureOpenAI client from app.py
    ):
        self.conversation_state = conversation_state
        self.user_state = user_state
        self.dialog = dialog
        self.config = config
        self.project_client = project_client 

    async def on_turn(self, turn_context: TurnContext):
        await super().on_turn(turn_context)
        await self.conversation_state.save_changes(turn_context)
        await self.user_state.save_changes(turn_context)

    async def on_message_activity(self, turn_context: TurnContext):
        if turn_context.activity.text:
            # Skip AI if user is just navigating the initial menu
            # Otherwise, use the direct client for general chat
            if not any(x in turn_context.activity.text for x in ["Data", "Report"]):
                try:
                    # FIX: Directly use self.project_client without .get_openai_client()
                    response = await self.project_client.chat.completions.create(
                        model=self.config.AI_MODEL_DEPLOYMENT_NAME,
                        messages=[
                            {"role": "system", "content": "You are a helpful Research Assistant."},
                            {"role": "user", "content": turn_context.activity.text}
                        ]
                    )
                    
                    reply_text = response.choices[0].message.content
                    await turn_context.send_activity(reply_text)

                except Exception as e:
                    print(f"AI Connection Error: {e}")
                    # Only notify if it's a real failure, not just a logic bypass
                    if "404" not in str(e):
                         await turn_context.send_activity(f"Error: {str(e)}")

        # Continue the Dialog (this triggers MainDialog for workflows)
        await DialogExtensions.run_dialog(
            self.dialog,
            turn_context,
            self.conversation_state.create_property("DialogState"),
        )

    async def on_members_added_activity(self, members_added, turn_context: TurnContext):
        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                await turn_context.send_activity(
                    "Welcome to the AI Research Assistant! Type anything to start."
                )