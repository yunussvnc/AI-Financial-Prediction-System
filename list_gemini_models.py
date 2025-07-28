import requests
from config.gemini_config import GEMINI_API_KEY

def list_gemini_models():
    url = "https://generativelanguage.googleapis.com/v1beta/models"
    params = {"key": GEMINI_API_KEY}
    response = requests.get(url, params=params)
    try:
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e), "response": response.text}

if __name__ == "__main__":
    result = list_gemini_models()
    print(result)
