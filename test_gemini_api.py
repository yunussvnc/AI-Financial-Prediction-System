import requests
from config.gemini_config import GEMINI_API_KEY

def gemini_test_query(prompt: str):
    """Gemini API'ye basit bir test isteği gönderir."""
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-pro-latest:generateContent"
    headers = {"Content-Type": "application/json"}
    params = {"key": GEMINI_API_KEY}
    data = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    response = requests.post(url, headers=headers, params=params, json=data)
    try:
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e), "response": response.text}

if __name__ == "__main__":
    result = gemini_test_query("Merhaba, Gemini API çalışıyor mu?")
    print(result)
