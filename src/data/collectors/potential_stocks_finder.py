"""
Yüksek potansiyelli hisseleri bulup sisteme ekleyen modül
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import yfinance as yf
from loguru import logger

from config.settings import config
from src.data.collectors.stock_analyzer import StockAnalyzer


class PotentialStocksFinder:
    """Yüksek potansiyelli hisseleri bulan sınıf"""
    
    def __init__(self):
        self.analyzer = StockAnalyzer()
        self.high_potential_stocks = []
        
        # BIST30 ve BIST100 hisseleri (popüler ve likit)
        self.bist30_stocks = [
            "AKBNK", "GARAN", "ISCTR", "THYAO", "ASELS", "KCHOL", "SAHOL", 
            "EREGL", "TUPRS", "SISE", "BIMAS", "HEKTS", "KRDMD", "SASA",
            "PGSUS", "TOASO", "VESTL", "SASA", "KERVN", "SOKM", "TCELL",
            "GESAN", "ENJSA", "KONTR", "CCOLA", "ULKER", "SASA", "KERVN"
        ]
        
        # Yükselme potansiyeli olan sektörler
        self.potential_sectors = {
            "Teknoloji": ["ASELS", "TCELL", "GESAN", "KERVN"],
            "Savunma": ["ASELS", "ROKET", "STM"],
            "Enerji": ["ENJSA", "AKSEN", "AKENR"],
            "İnşaat": ["TOASO", "VESTL", "ENKAI"],
            "Gıda": ["ULKER", "CCOLA", "SASA"],
            "Otomotiv": ["TOASO", "VESTL", "KONTR"],
            "Finans": ["AKBNK", "GARAN", "ISCTR", "YKBNK", "QNBFB"],
            "Endüstri": ["EREGL", "KRDMD", "TUPRS", "SISE"]
        }
    
    def find_all_potential_stocks(self) -> List[Dict]:
        """
        Tüm yüksek potansiyelli hisseleri bulur
        
        Returns:
            List[Dict]: Yüksek potansiyelli hisseler listesi
        """
        logger.info("🔍 Yüksek potansiyelli hisseler aranıyor...")
        
        all_potential_stocks = []
        
        # BIST30 hisselerini analiz et
        logger.info("📊 BIST30 hisseleri analiz ediliyor...")
        bist30_potential = self.analyzer.find_high_potential_stocks(
            self.bist30_stocks, min_score=0.55
        )
        all_potential_stocks.extend(bist30_potential)
        
        # Sektör bazlı yüksek potansiyelli hisseleri bul
        logger.info("🏭 Sektör bazlı analiz yapılıyor...")
        sector_potential = self._find_sector_potential_stocks()
        all_potential_stocks.extend(sector_potential)
        
        # Teknik analiz ile yüksek potansiyelli hisseleri bul
        logger.info("📈 Teknik analiz ile yüksek potansiyelli hisseler aranıyor...")
        technical_potential = self._find_technical_potential_stocks()
        all_potential_stocks.extend(technical_potential)
        
        # Duplikasyonları kaldır
        unique_stocks = self._remove_duplicates(all_potential_stocks)
        
        # Skora göre sırala
        unique_stocks.sort(key=lambda x: x['total_score'], reverse=True)
        
        logger.info(f"🎯 Toplam {len(unique_stocks)} yüksek potansiyelli hisse bulundu")
        
        return unique_stocks
    
    def _find_sector_potential_stocks(self) -> List[Dict]:
        """Sektör bazlı yüksek potansiyelli hisseleri bulur"""
        sector_potential = []
        
        for sector, stocks in self.potential_sectors.items():
            logger.info(f"🏭 {sector} sektörü analiz ediliyor...")
            
            for stock in stocks:
                try:
                    analysis = self.analyzer.analyze_stock_potential(stock)
                    
                    # Sektör bonusu ekle
                    if analysis['total_score'] > 0:
                        sector_bonus = 0.05  # %5 bonus
                        analysis['total_score'] = min(1.0, analysis['total_score'] + sector_bonus)
                        analysis['sector'] = sector
                        
                        if analysis['total_score'] >= 0.6:
                            sector_potential.append(analysis)
                            logger.info(f"✅ {stock} ({sector}): {analysis['total_score']:.3f}")
                
                except Exception as e:
                    logger.error(f"{stock} sektör analizi hatası: {e}")
                    continue
        
        return sector_potential
    
    def _find_technical_potential_stocks(self) -> List[Dict]:
        """Teknik analiz ile yüksek potansiyelli hisseleri bulur"""
        technical_potential = []
        
        # BIST100'den rastgele hisseler seç
        additional_stocks = [
            "YKBNK", "QNBFB", "ROKET", "STM", "AKSEN", "AKENR", "ENKAI",
            "CCOLA", "ULKER", "KONTR", "PGSUS", "SOKM", "GESAN", "ENJSA"
        ]
        
        for stock in additional_stocks:
            try:
                analysis = self.analyzer.analyze_stock_potential(stock)
                
                # Teknik kriterlere göre filtrele
                if (analysis['technical_score'] > 0.6 and 
                    analysis['momentum_score'] > 0.5 and
                    analysis['volume_score'] > 0.4):
                    
                    analysis['source'] = 'technical_analysis'
                    technical_potential.append(analysis)
                    logger.info(f"📈 {stock} (Teknik): {analysis['total_score']:.3f}")
            
            except Exception as e:
                logger.error(f"{stock} teknik analiz hatası: {e}")
                continue
        
        return technical_potential
    
    def _remove_duplicates(self, stocks: List[Dict]) -> List[Dict]:
        """Duplikasyonları kaldırır"""
        seen_symbols = set()
        unique_stocks = []
        
        for stock in stocks:
            symbol = stock['symbol']
            if symbol not in seen_symbols:
                seen_symbols.add(symbol)
                unique_stocks.append(stock)
        
        return unique_stocks
    
    def get_recommended_stocks(self, max_count: int = 20) -> List[Dict]:
        """
        Önerilen hisseleri döndürür
        
        Args:
            max_count: Maksimum hisse sayısı
        
        Returns:
            List[Dict]: Önerilen hisseler
        """
        all_potential = self.find_all_potential_stocks()
        
        # En yüksek skorlu hisseleri seç
        recommended = all_potential[:max_count]
        
        logger.info(f"💡 {len(recommended)} önerilen hisse seçildi")
        
        return recommended
    
    def update_system_symbols(self, new_symbols: List[str]) -> bool:
        """
        Sisteme yeni hisseleri ekler
        
        Args:
            new_symbols: Eklenecek yeni hisseler
        
        Returns:
            bool: Başarılı mı
        """
        try:
            # Mevcut sembollere ekle
            current_symbols = set(config.model.symbols)
            new_symbols_set = set(new_symbols)
            
            # Yeni sembolleri ekle
            updated_symbols = list(current_symbols.union(new_symbols_set))
            
            # Konfigürasyonu güncelle
            config.model.symbols = updated_symbols
            
            logger.info(f"✅ {len(new_symbols)} yeni hisse sisteme eklendi")
            logger.info(f"📊 Toplam hisse sayısı: {len(updated_symbols)}")
            
            return True
            
        except Exception as e:
            logger.error(f"Sistem güncelleme hatası: {e}")
            return False
    
    def generate_stock_report(self) -> Dict:
        """
        Hisse analiz raporu oluşturur
        
        Returns:
            Dict: Analiz raporu
        """
        try:
            recommended_stocks = self.get_recommended_stocks()
            
            # Sektör dağılımı
            sector_distribution = {}
            for stock in recommended_stocks:
                sector = stock.get('sector', 'Diğer')
                if sector not in sector_distribution:
                    sector_distribution[sector] = 0
                sector_distribution[sector] += 1
            
            # Skor dağılımı
            score_ranges = {
                'Yüksek (0.7+)': len([s for s in recommended_stocks if s['total_score'] >= 0.7]),
                'Orta (0.6-0.7)': len([s for s in recommended_stocks if 0.6 <= s['total_score'] < 0.7]),
                'Düşük (0.5-0.6)': len([s for s in recommended_stocks if 0.5 <= s['total_score'] < 0.6])
            }
            
            report = {
                'analysis_date': datetime.now().isoformat(),
                'total_recommended': len(recommended_stocks),
                'sector_distribution': sector_distribution,
                'score_distribution': score_ranges,
                'top_stocks': recommended_stocks[:10],
                'average_score': np.mean([s['total_score'] for s in recommended_stocks]),
                'highest_score': max([s['total_score'] for s in recommended_stocks]),
                'lowest_score': min([s['total_score'] for s in recommended_stocks])
            }
            
            return report
            
        except Exception as e:
            logger.error(f"Rapor oluşturma hatası: {e}")
            return {}


# Test fonksiyonu
if __name__ == "__main__":
    finder = PotentialStocksFinder()
    
    # Yüksek potansiyelli hisseleri bul
    potential_stocks = finder.get_recommended_stocks(max_count=15)
    
    print("\n🎯 Önerilen Hisseler:")
    for i, stock in enumerate(potential_stocks, 1):
        print(f"{i:2d}. {stock['symbol']}: {stock['total_score']:.3f} ({stock['potential_level']})")
        if 'sector' in stock:
            print(f"    Sektör: {stock['sector']}")
    
    # Rapor oluştur
    report = finder.generate_stock_report()
    
    print(f"\n📊 Analiz Raporu:")
    print(f"Toplam önerilen: {report['total_recommended']}")
    print(f"Ortalama skor: {report['average_score']:.3f}")
    print(f"En yüksek skor: {report['highest_score']:.3f}")
    
    print(f"\n🏭 Sektör Dağılımı:")
    for sector, count in report['sector_distribution'].items():
        print(f"{sector}: {count}") 