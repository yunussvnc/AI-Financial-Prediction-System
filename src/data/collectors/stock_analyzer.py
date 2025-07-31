import pandas as pd

class StockAnalyzer:
    """
    Hisse analizleri için temel sınıf.
    Gelişmiş analiz fonksiyonları buraya eklenebilir.
    """
    def __init__(self):
        self.potential_finder = None  # Lazy loading to avoid circular import

    def _get_potential_finder(self):
        """Lazy loading for PotentialStocksFinder to avoid circular import"""
        if self.potential_finder is None:
            try:
                from .potential_stocks_finder import PotentialStocksFinder
                self.potential_finder = PotentialStocksFinder()
            except ImportError:
                self.potential_finder = None
        return self.potential_finder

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
            finder = self._get_potential_finder()
            if finder:
                return finder.get_recommended_stocks(symbols=symbols, top_n=top_n)
            else:
                return {"error": "PotentialStocksFinder yüklenemedi", "recommendations": []}
        except Exception as e:
            return {"error": f"Analiz sırasında hata: {str(e)}", "recommendations": []} 