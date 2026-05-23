from pydantic import BaseModel

gemini_model_name = "gemini-2.5-flash-lite"
file_directory = "data"
environment="local"

class Setting:
    STARTER_MESSAGE="Summaries this resume for a deatiled interview session."
    GEMINI_MODEL_NAME = "gemini-2.5-flash-lite"
    FILE_DIRECTORY = "data"
    ENVIRONMENT = "local"