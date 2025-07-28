import requests
import time

symbols = [
    "AKBNK", "GARAN", "ISCTR", "THYAO", "ASELS",
    "KCHOL", "SAHOL", "EREGL", "TUPRS", "SISE",
    "BIMAS", "HEKTS", "KRDMD", "SASA", "YKBNK",
    "QNBFB", "ROKET", "STM", "AKSEN", "AKENR", "ENKAI",
    "CCOLA", "ULKER", "KONTR", "PGSUS", "SOKM", "TCELL",
    "GESAN", "ENJSA", "TOASO", "VESTL", "KERVN"
]
intervals = ["5min", "15min", "30min"]

for symbol in symbols:
    for interval in intervals:
        url = f"http://localhost:8001/models/train/{symbol}/{interval}"
        print(f"Eğitiliyor: {symbol} {interval}")
        try:
            response = requests.post(url)
            print(response.json())
        except Exception as e:
            print(f"Hata: {e}")
        time.sleep(2)  # API'yı yormamak için bekleme