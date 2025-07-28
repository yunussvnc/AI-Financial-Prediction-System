import requests
import json

try:
    r = requests.get('http://localhost:8001/health')
    print(f'API Status: {r.status_code}')
    data = r.json()
    print(f'Models loaded: {data.get("models_loaded", 0)}')
    print(f'Supported symbols: {data.get("symbols_supported", 0)}')
    print(f'Full response: {json.dumps(data, indent=2)}')
except Exception as e:
    print(f'Error: {e}')
