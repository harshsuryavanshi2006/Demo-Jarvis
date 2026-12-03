
import os
from dotenv import load_dotenv
from google import genai

# Load API key from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "Gemini API key not found. Check your .env file."
    )

# Connect to Gemini
client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"


def ask_gemini(prompt):
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        return response.text

    except Exception as error:
        return f"Gemini Error: {error}"


# Test the connection
if __name__ == "__main__":

    print("\nJ.A.R.V.I.S AI ENGINE")
    print("---------------------")

    answer = ask_gemini(
        "Introduce yourself as the AI intelligence "
        "engine of a desktop assistant named JARVIS."
    )

    print("\nGemini Response:")
    print(answer)
