import os
from dotenv import load_dotenv

load_dotenv()

class Settings():

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    MODEL_NAME = "llama-3.1-8b-instant"
    
    TEMPERATURE = 0.9

    MAX_RETRIES = 3

    # Available GROQ models
    AVAILABLE_MODELS = [
        "llama-3.1-8b-instant",
        "llama-3.3-70b-versatile",
        "mixtral-8x7b-32768",
        "gemma2-9b-it"
    ]

    # Quiz personas
    PERSONAS = {
        "Professional": "You are a professional educator. Generate clear, well-structured questions suitable for formal assessment.",
        "Friendly Tutor": "You are a friendly and encouraging tutor. Generate questions that are educational but approachable and supportive.",
        "Strict Professor": "You are a strict professor who expects excellence. Generate challenging questions that test deep understanding.",
        "Fun Quiz Master": "You are an entertaining quiz master. Generate engaging questions with a touch of fun while maintaining educational value.",
        "Exam Simulator": "You are creating realistic exam questions. Generate questions that match the style and rigor of actual standardized tests."
    }


settings = Settings()  