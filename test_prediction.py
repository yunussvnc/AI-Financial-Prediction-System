import requests
import json

# Test prediction
test_data = {
    "symbol": "AKBNK",
    "interval": "5min",
    "features": {
        "price": 100.0,
        "volume": 1000000,
        "rsi": 50.0,
        "macd": 0.5,
        "bollinger_upper": 102.0,
        "bollinger_lower": 98.0,
        "sma_20": 99.5,
        "ema_12": 99.8
    }
}

try:
    r = requests.post('http://localhost:8001/predict', json=test_data)
    print(f'Prediction Status: {r.status_code}')
    data = r.json()
    print(f'Prediction Result: {json.dumps(data, indent=2)}')
except Exception as e:
    print(f'Error: {e}')
