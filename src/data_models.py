from botbuilder.core import Storage

class UserProfile:
    def __init__(self, name: str = None, preferences: str = None):
        self.name = name
        self.preferences = preferences

class ConversationData:
    def __init__(self, current_workflow: str = None, research_topic: str = None):
        self.current_workflow = current_workflow
        self.research_topic = research_topic
