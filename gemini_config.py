"""
Gemini AI Configuration
Google Gemini API anahtarınızı buraya ekleyin
"""

# Gemini API Key - https://makersuite.google.com/app/apikey adresinden alabilirsiniz
GEMINI_API_KEY = "AIzaSyBHp1234567890abcdefghijklmnop"  # Gerçek API key'inizi buraya yazın

# Gemini Model ayarları
GEMINI_MODEL_NAME = 'gemini-pro'
GEMINI_TEMPERATURE = 0.7
GEMINI_MAX_TOKENS = 1000

# Safety settings
GEMINI_SAFETY_SETTINGS = [
    {
        "category": "HARM_CATEGORY_HARASSMENT",
        "threshold": "BLOCK_MEDIUM_AND_ABOVE"
    },
    {
        "category": "HARM_CATEGORY_HATE_SPEECH",
        "threshold": "BLOCK_MEDIUM_AND_ABOVE"
    },
    {
        "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
        "threshold": "BLOCK_MEDIUM_AND_ABOVE"
    },
    {
        "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
        "threshold": "BLOCK_MEDIUM_AND_ABOVE"
    }
]
