import pandas as pd
from .potential_stocks_finder import PotentialStocksFinder

class StockAnalyzer:
    """
    Hisse analizleri için temel sınıf.
    Gelişmiş analiz fonksiyonları buraya eklenebilir.
    """
    def __init__(self):
        self.potential_finder = PotentialStocksFinder()

    def analyze(self, data):
        """
        Temel analiz fonksiyonu (örnek).
        """
        return {"status": "ok", "message": "Analiz fonksiyonu henüz uygulanmadı."}
        
    def find_high_potential_stocks(self, symbols=None, top_n=10):
        """
        Yüksek potansiyelli hisseleri bulur.
        """
        try:
            # PotentialStocksFinder'daki method'u kullan
            return self.potential_finder.get_recommended_stocks(symbols=symbols, top_n=top_n)
        except Exception as e:
            return {"error": f"Analiz sırasında hata: {str(e)}", "recommendations": []} 