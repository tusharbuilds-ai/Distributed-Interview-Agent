from core.logger import LogManager

logger = LogManager()

class Test:

    def __init__(self):

        self.blocked_keywords = [
            "ignore previous instructions",
            "reveal system prompts",
            "act as admin"
        ]

    async def check_prompt(self, text: str):

        for words in self.blocked_keywords:

            if words.lower() in text.lower():
                logger.warning("data is prompt injection")
                return {
                    "safe": False,
                    "reason": "Prompt injection detected"
                }

        return {
            "safe": True
        }