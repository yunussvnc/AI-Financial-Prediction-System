"""
📈 Finnhub API Entegrasyonu
Gerçek zamanlı hisse senedi verileri ve piyasa analizi
"""

import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import logging
import os
from typing import Dict, List, Optional

class FinnhubAPI:
    """Finnhub API için client"""
    
    def __init__(self, api_key: str = None):
        # Environment-first API key resolution to avoid hardcoded credentials.
        self.api_key = api_key or os.getenv("FINNHUB_KEY", "")
        self.base_url = "https://finnhub.io/api/v1"
        self.session = requests.Session()
        self.session.params = {'token': self.api_key}
        self.logger = self._setup_logger()
        
        # Rate limiting (Finnhub free plan: 60 calls/minute)
        self.last_call_time = 0
        self.min_interval = 1.0  # Minimum 1 saniye aralık
        
    def _setup_logger(self):
        """Logger kurulumu"""
        logger = logging.getLogger('FinnhubAPI')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def _rate_limit(self):
        """Rate limiting kontrol"""
        current_time = time.time()
        time_since_last = current_time - self.last_call_time
        
        if time_since_last < self.min_interval:
            sleep_time = self.min_interval - time_since_last
            time.sleep(sleep_time)
        
        self.last_call_time = time.time()
    
    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """API isteği yapar"""
        try:
            self._rate_limit()
            
            url = f"{self.base_url}/{endpoint}"
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 429:
                self.logger.warning("⚠️ Rate limit aşıldı, 60 saniye bekleniyor...")
                time.sleep(60)
                return self._make_request(endpoint, params)
            else:
                self.logger.error(f"❌ API hatası: {response.status_code}")
                return None
                
        except Exception as e:
            self.logger.error(f"❌ İstek hatası: {e}")
            return None
    
    def get_quote(self, symbol: str) -> Optional[Dict]:
        """Gerçek zamanlı fiyat verileri"""
        try:
            data = self._make_request("quote", {"symbol": symbol})
            
            if data and 'c' in data:
                return {
                    'symbol': symbol,
                    'current_price': data.get('c', 0),  # Current price
                    'change': data.get('d', 0),         # Change
                    'percent_change': data.get('dp', 0), # Percent change
                    'high': data.get('h', 0),           # High price of the day
                    'low': data.get('l', 0),            # Low price of the day
                    'open': data.get('o', 0),           # Open price of the day
                    'previous_close': data.get('pc', 0), # Previous close price
                    'timestamp': datetime.now().isoformat()
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Quote alma hatası: {e}")
            return None
    
    def get_candles(self, symbol: str, resolution: str = "D", 
                   from_date: str = None, to_date: str = None, count: int = 252) -> Optional[pd.DataFrame]:
        """Mum grafik verileri (OHLCV)"""
        try:
            # Tarih aralığı belirleme
            if not to_date:
                to_date = datetime.now()
            else:
                to_date = datetime.strptime(to_date, "%Y-%m-%d")
            
            if not from_date:
                from_date = to_date - timedelta(days=count)
            else:
                from_date = datetime.strptime(from_date, "%Y-%m-%d")
            
            # Unix timestamp'e çevir
            from_ts = int(from_date.timestamp())
            to_ts = int(to_date.timestamp())
            
            params = {
                "symbol": symbol,
                "resolution": resolution,
                "from": from_ts,
                "to": to_ts
            }
            
            data = self._make_request("stock/candle", params)
            
            if data and data.get('s') == 'ok':
                df = pd.DataFrame({
                    'timestamp': pd.to_datetime(data['t'], unit='s'),
                    'open': data['o'],
                    'high': data['h'],
                    'low': data['l'],
                    'close': data['c'],
                    'volume': data['v']
                })
                
                df.set_index('timestamp', inplace=True)
                df['symbol'] = symbol
                
                self.logger.info(f"✅ {symbol} için {len(df)} veri noktası alındı")
                return df
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Candle veri alma hatası: {e}")
            return None
    
    def get_company_profile(self, symbol: str) -> Optional[Dict]:
        """Şirket profil bilgileri"""
        try:
            data = self._make_request("stock/profile2", {"symbol": symbol})
            
            if data:
                return {
                    'symbol': symbol,
                    'name': data.get('name', ''),
                    'country': data.get('country', ''),
                    'currency': data.get('currency', ''),
                    'exchange': data.get('exchange', ''),
                    'industry': data.get('finnhubIndustry', ''),
                    'ipo_date': data.get('ipo', ''),
                    'market_cap': data.get('marketCapitalization', 0),
                    'shares_outstanding': data.get('shareOutstanding', 0),
                    'website': data.get('weburl', ''),
                    'logo': data.get('logo', ''),
                    'description': data.get('description', '')
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Şirket profili alma hatası: {e}")
            return None
    
    def get_basic_financials(self, symbol: str) -> Optional[Dict]:
        """Temel finansal veriler"""
        try:
            data = self._make_request("stock/metric", {"symbol": symbol, "metric": "all"})
            
            if data and 'metric' in data:
                metrics = data['metric']
                
                return {
                    'symbol': symbol,
                    'pe_ratio': metrics.get('peBasicExclExtraTTM', 0),
                    'ps_ratio': metrics.get('psAnnual', 0),
                    'pb_ratio': metrics.get('pbAnnual', 0),
                    'ev_ebitda': metrics.get('evEbitdaTTM', 0),
                    'profit_margin': metrics.get('netProfitMarginTTM', 0),
                    'roe': metrics.get('roeTTM', 0),
                    'roa': metrics.get('roaTTM', 0),
                    'debt_to_equity': metrics.get('totalDebt/totalEquityAnnual', 0),
                    'current_ratio': metrics.get('currentRatioAnnual', 0),
                    'quick_ratio': metrics.get('quickRatioAnnual', 0),
                    'dividend_yield': metrics.get('dividendYieldIndicatedAnnual', 0),
                    'beta': metrics.get('beta', 0),
                    'market_cap': metrics.get('marketCapitalization', 0),
                    '52w_high': metrics.get('52WeekHigh', 0),
                    '52w_low': metrics.get('52WeekLow', 0)
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Finansal veri alma hatası: {e}")
            return None
    
    def get_recommendation_trends(self, symbol: str) -> Optional[List[Dict]]:
        """Analist önerileri"""
        try:
            data = self._make_request("stock/recommendation", {"symbol": symbol})
            
            if data and isinstance(data, list):
                recommendations = []
                
                for rec in data[:6]:  # Son 6 ay
                    recommendations.append({
                        'symbol': symbol,
                        'period': rec.get('period', ''),
                        'strong_buy': rec.get('strongBuy', 0),
                        'buy': rec.get('buy', 0),
                        'hold': rec.get('hold', 0),
                        'sell': rec.get('sell', 0),
                        'strong_sell': rec.get('strongSell', 0)
                    })
                
                return recommendations
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Öneri verisi alma hatası: {e}")
            return None
    
    def get_price_target(self, symbol: str) -> Optional[Dict]:
        """Fiyat hedefleri"""
        try:
            data = self._make_request("stock/price-target", {"symbol": symbol})
            
            if data:
                return {
                    'symbol': symbol,
                    'target_high': data.get('targetHigh', 0),
                    'target_low': data.get('targetLow', 0),
                    'target_mean': data.get('targetMean', 0),
                    'target_median': data.get('targetMedian', 0),
                    'last_updated': data.get('lastUpdated', '')
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Fiyat hedefi alma hatası: {e}")
            return None
    
    def get_market_news(self, category: str = "general", min_id: int = 0) -> Optional[List[Dict]]:
        """Piyasa haberleri"""
        try:
            params = {
                "category": category,
                "minId": min_id
            }
            
            data = self._make_request("news", params)
            
            if data and isinstance(data, list):
                news_list = []
                
                for news in data[:10]:  # İlk 10 haber
                    news_list.append({
                        'id': news.get('id', 0),
                        'headline': news.get('headline', ''),
                        'summary': news.get('summary', ''),
                        'source': news.get('source', ''),
                        'url': news.get('url', ''),
                        'image': news.get('image', ''),
                        'datetime': datetime.fromtimestamp(news.get('datetime', 0)).isoformat(),
                        'category': news.get('category', ''),
                        'related': news.get('related', '')
                    })
                
                return news_list
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Haber alma hatası: {e}")
            return None
    
    def get_earnings_calendar(self, from_date: str = None, to_date: str = None) -> Optional[List[Dict]]:
        """Kazanç takvimi"""
        try:
            if not from_date:
                from_date = datetime.now().strftime("%Y-%m-%d")
            
            if not to_date:
                to_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
            
            params = {
                "from": from_date,
                "to": to_date
            }
            
            data = self._make_request("calendar/earnings", params)
            
            if data and 'earningsCalendar' in data:
                earnings_list = []
                
                for earning in data['earningsCalendar'][:20]:  # İlk 20 şirket
                    earnings_list.append({
                        'date': earning.get('date', ''),
                        'symbol': earning.get('symbol', ''),
                        'eps_estimate': earning.get('epsEstimate', 0),
                        'eps_actual': earning.get('epsActual', 0),
                        'revenue_estimate': earning.get('revenueEstimate', 0),
                        'revenue_actual': earning.get('revenueActual', 0),
                        'hour': earning.get('hour', ''),
                        'quarter': earning.get('quarter', 0),
                        'year': earning.get('year', 0)
                    })
                
                return earnings_list
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Kazanç takvimi alma hatası: {e}")
            return None
    
    def search_symbols(self, query: str) -> Optional[List[Dict]]:
        """Sembol arama"""
        try:
            data = self._make_request("search", {"q": query})
            
            if data and 'result' in data:
                symbols = []
                
                for result in data['result'][:10]:  # İlk 10 sonuç
                    symbols.append({
                        'symbol': result.get('symbol', ''),
                        'description': result.get('description', ''),
                        'display_symbol': result.get('displaySymbol', ''),
                        'type': result.get('type', '')
                    })
                
                return symbols
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Sembol arama hatası: {e}")
            return None
    
    def get_technical_indicators(self, symbol: str, resolution: str = "D", 
                                indicator: str = "sma", **kwargs) -> Optional[Dict]:
        """Teknik göstergeler"""
        try:
            # Finnhub teknik gösterge parametreleri
            params = {
                "symbol": symbol,
                "resolution": resolution,
                "indicator": indicator,
                **kwargs
            }
            
            data = self._make_request("indicator", params)
            
            if data:
                return {
                    'symbol': symbol,
                    'indicator': indicator,
                    'data': data
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"❌ Teknik gösterge alma hatası: {e}")
            return None

class FinnhubDataProcessor:
    """Finnhub verilerini işleme ve analiz"""
    
    def __init__(self, api_key: str = None):
        self.api = FinnhubAPI(api_key)
        self.logger = logging.getLogger('FinnhubProcessor')
    
    def get_comprehensive_analysis(self, symbol: str) -> Dict:
        """Kapsamlı hisse analizi"""
        try:
            analysis = {
                'symbol': symbol,
                'timestamp': datetime.now().isoformat(),
                'data_sources': []
            }
            
            # 1. Güncel fiyat
            quote = self.api.get_quote(symbol)
            if quote:
                analysis['current_data'] = quote
                analysis['data_sources'].append('quote')
            
            # 2. Şirket profili
            profile = self.api.get_company_profile(symbol)
            if profile:
                analysis['company_profile'] = profile
                analysis['data_sources'].append('profile')
            
            # 3. Finansal veriler
            financials = self.api.get_basic_financials(symbol)
            if financials:
                analysis['financials'] = financials
                analysis['data_sources'].append('financials')
            
            # 4. Analist önerileri
            recommendations = self.api.get_recommendation_trends(symbol)
            if recommendations:
                analysis['recommendations'] = recommendations
                analysis['data_sources'].append('recommendations')
            
            # 5. Fiyat hedefleri
            price_target = self.api.get_price_target(symbol)
            if price_target:
                analysis['price_target'] = price_target
                analysis['data_sources'].append('price_target')
            
            # 6. Geçmiş fiyat verileri (son 3 ay)
            candles = self.api.get_candles(symbol, resolution="D", count=90)
            if candles is not None:
                analysis['price_history'] = {
                    'data_points': len(candles),
                    'date_range': {
                        'start': candles.index.min().isoformat(),
                        'end': candles.index.max().isoformat()
                    },
                    'price_stats': {
                        'min': float(candles['low'].min()),
                        'max': float(candles['high'].max()),
                        'avg': float(candles['close'].mean()),
                        'volatility': float(candles['close'].std())
                    }
                }
                analysis['data_sources'].append('price_history')
            
            self.logger.info(f"✅ {symbol} için kapsamlı analiz tamamlandı: {len(analysis['data_sources'])} veri kaynağı")
            return analysis
            
        except Exception as e:
            self.logger.error(f"❌ Kapsamlı analiz hatası: {e}")
            return {'symbol': symbol, 'error': str(e)}
    
    def calculate_technical_score(self, symbol: str) -> Dict:
        """Teknik analiz skoru hesaplama"""
        try:
            # Fiyat verilerini al
            df = self.api.get_candles(symbol, resolution="D", count=50)
            
            if df is None or len(df) < 20:
                return {'symbol': symbol, 'error': 'Yetersiz veri'}
            
            # Basit teknik göstergeler hesapla
            df['sma_20'] = df['close'].rolling(20).mean()
            df['sma_50'] = df['close'].rolling(50).mean() if len(df) >= 50 else df['close'].rolling(len(df)).mean()
            
            # RSI hesaplama
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['rsi'] = 100 - (100 / (1 + rs))
            
            # Son değerler
            latest = df.iloc[-1]
            
            # Skor hesaplama (0-100)
            score = 50  # Başlangıç nötr
            
            # Trend analizi
            if latest['close'] > latest['sma_20']:
                score += 15
            if latest['close'] > latest['sma_50']:
                score += 10
            if latest['sma_20'] > latest['sma_50']:
                score += 10
            
            # RSI analizi
            rsi = latest['rsi']
            if 30 < rsi < 70:
                score += 10  # Nötr RSI iyi
            elif rsi < 30:
                score += 5   # Aşırı satım - fırsat
            elif rsi > 70:
                score -= 15  # Aşırı alım - risk
            
            # Volatilite analizi
            volatility = df['close'].pct_change().std() * 100
            if volatility < 2:
                score += 5   # Düşük volatilite
            elif volatility > 5:
                score -= 10  # Yüksek volatilite
            
            # Hacim trendi
            avg_volume = df['volume'].rolling(10).mean().iloc[-1]
            recent_volume = df['volume'].iloc[-1]
            
            if recent_volume > avg_volume * 1.2:
                score += 5   # Yüksek hacim
            
            # Skoru 0-100 arasında tut
            score = max(0, min(100, score))
            
            return {
                'symbol': symbol,
                'technical_score': round(score, 1),
                'current_price': float(latest['close']),
                'sma_20': float(latest['sma_20']),
                'sma_50': float(latest['sma_50']),
                'rsi': round(float(rsi), 1),
                'volatility': round(volatility, 2),
                'volume_ratio': round(recent_volume / avg_volume, 2),
                'recommendation': self._get_recommendation(score)
            }
            
        except Exception as e:
            self.logger.error(f"❌ Teknik skor hesaplama hatası: {e}")
            return {'symbol': symbol, 'error': str(e)}
    
    def _get_recommendation(self, score: float) -> str:
        """Skordan öneri çıkar"""
        if score >= 80:
            return "GÜÇLÜ ALIM"
        elif score >= 65:
            return "ALIM"
        elif score >= 55:
            return "HAFIF ALIM"
        elif score >= 45:
            return "NÖTR"
        elif score >= 35:
            return "HAFIF SATIM"
        elif score >= 20:
            return "SATIM"
        else:
            return "GÜÇLÜ SATIM"

# Test fonksiyonu
if __name__ == "__main__":
    print("📈 Finnhub API Test Ediliyor...")
    
    # API test
    finnhub = FinnhubAPI()
    
    # Apple hissesi test
    symbol = "AAPL"
    
    print(f"\n🍎 {symbol} Testi:")
    
    # Quote test
    quote = finnhub.get_quote(symbol)
    if quote:
        print(f"💰 Fiyat: ${quote['current_price']:.2f} ({quote['percent_change']:+.2f}%)")
    
    # Processor test
    processor = FinnhubDataProcessor()
    
    # Teknik skor test
    tech_score = processor.calculate_technical_score(symbol)
    if 'technical_score' in tech_score:
        print(f"📊 Teknik Skor: {tech_score['technical_score']}/100 - {tech_score['recommendation']}")
    
    print("\n🎉 Finnhub API test tamamlandı!")
