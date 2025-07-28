"""
RSS Haber Beslemesi Modülü
Finansal haberler için RSS kaynaklarından veri toplama
"""

import feedparser
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
from dataclasses import dataclass
import time
import re
from urllib.parse import urlparse

# Logging yapılandırması
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class NewsItem:
    """Haber öğesi veri sınıfı"""
    title: str
    summary: str
    link: str
    published: datetime
    source: str
    tags: List[str]
    relevance_score: float = 0.0

class RSSNewsCollector:
    """RSS haber beslemesi toplayıcısı"""
    
    def __init__(self):
        """RSS haber toplayıcısını başlat"""
        self.financial_feeds = {
            "Yahoo Finance": "https://feeds.finance.yahoo.com/rss/2.0/headline",
            "MarketWatch": "https://feeds.marketwatch.com/marketwatch/marketpulse/",
            "Reuters Business": "https://feeds.reuters.com/reuters/businessNews",
            "Bloomberg": "https://feeds.bloomberg.com/markets/news.rss",
            "CNBC": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664",
            "Financial Times": "https://www.ft.com/rss/home",
            "Wall Street Journal": "https://feeds.wsj.com/wsj/xml/rss/3_7455.xml",
            "InvestorPlace": "https://investorplace.com/feed/",
            "Seeking Alpha": "https://seekingalpha.com/market_currents.xml",
            "TradingView": "https://tr.tradingview.com/feed/"
        }
        
        self.crypto_feeds = {
            "CoinDesk": "https://feeds.coindesk.com/rss",
            "Cointelegraph": "https://cointelegraph.com/rss",
            "CryptoNews": "https://cryptonews.com/news/feed/",
            "Decrypt": "https://decrypt.co/feed",
            "The Block": "https://www.theblockcrypto.com/rss.xml",
            "CoinMarketCap": "https://coinmarketcap.com/headlines/rss/",
            "Bitcoin Magazine": "https://bitcoinmagazine.com/feed",
            "NewsBTC": "https://www.newsbtc.com/feed/"
        }
        
        # Önemli anahtar kelimeler
        self.important_keywords = {
            "high": ["fed", "federal reserve", "interest rate", "inflation", "recession", "gdp", "unemployment"],
            "medium": ["earnings", "dividend", "merger", "acquisition", "ipo", "stock split", "buyback"],
            "low": ["analyst", "upgrade", "downgrade", "target price", "recommendation"]
        }
        
        self.crypto_keywords = {
            "high": ["bitcoin", "btc", "ethereum", "eth", "sec", "regulation", "ban", "adoption"],
            "medium": ["altcoin", "defi", "nft", "blockchain", "mining", "halving", "fork"],
            "low": ["trading", "volume", "price", "market cap", "technical analysis"]
        }
    
    def get_financial_news(self, max_articles: int = 50, hours_back: int = 24) -> List[NewsItem]:
        """Finansal haberlerini topla"""
        all_news = []
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        
        logger.info(f"📰 Finansal haberler toplanıyor (son {hours_back} saat)...")
        
        for source_name, feed_url in self.financial_feeds.items():
            try:
                news_items = self._parse_rss_feed(feed_url, source_name, cutoff_time)
                for item in news_items:
                    item.relevance_score = self._calculate_relevance_score(item, self.important_keywords)
                all_news.extend(news_items)
                
                logger.info(f"✅ {source_name}: {len(news_items)} haber toplandı")
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                logger.warning(f"⚠️ {source_name} feed'i okunamadı: {e}")
                continue
        
        # Önem skoruna göre sırala ve limitele
        all_news.sort(key=lambda x: x.relevance_score, reverse=True)
        return all_news[:max_articles]
    
    def get_crypto_news(self, max_articles: int = 30, hours_back: int = 24) -> List[NewsItem]:
        """Kripto haberlerini topla"""
        all_news = []
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        
        logger.info(f"🪙 Kripto haberler toplanıyor (son {hours_back} saat)...")
        
        for source_name, feed_url in self.crypto_feeds.items():
            try:
                news_items = self._parse_rss_feed(feed_url, source_name, cutoff_time)
                for item in news_items:
                    item.relevance_score = self._calculate_relevance_score(item, self.crypto_keywords)
                all_news.extend(news_items)
                
                logger.info(f"✅ {source_name}: {len(news_items)} haber toplandı")
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                logger.warning(f"⚠️ {source_name} feed'i okunamadı: {e}")
                continue
        
        # Önem skoruna göre sırala ve limitele
        all_news.sort(key=lambda x: x.relevance_score, reverse=True)
        return all_news[:max_articles]
    
    def get_symbol_specific_news(self, symbol: str, max_articles: int = 20) -> List[NewsItem]:
        """Belirli sembol için haber ara"""
        logger.info(f"🔍 {symbol} için özel haberler aranıyor...")
        
        # Önce genel haberleri topla
        all_news = self.get_financial_news(max_articles=100)
        
        # Sembole özel filtrele
        symbol_news = []
        symbol_patterns = [
            symbol.upper(),
            symbol.lower(),
            f"${symbol.upper()}",
            symbol.replace("USDT", "").replace("USD", "")  # Kripto için
        ]
        
        for news_item in all_news:
            text_to_search = f"{news_item.title} {news_item.summary}".lower()
            
            for pattern in symbol_patterns:
                if pattern.lower() in text_to_search:
                    news_item.relevance_score += 2.0  # Sembol match bonus
                    symbol_news.append(news_item)
                    break
        
        # Tekrarları kaldır ve sırala
        unique_news = []
        seen_urls = set()
        for news in symbol_news:
            if news.link not in seen_urls:
                unique_news.append(news)
                seen_urls.add(news.link)
        
        unique_news.sort(key=lambda x: x.relevance_score, reverse=True)
        return unique_news[:max_articles]
    
    def _parse_rss_feed(self, feed_url: str, source_name: str, cutoff_time: datetime) -> List[NewsItem]:
        """RSS feed'ini parse et"""
        try:
            # User-Agent ekle
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            # RSS feed'ini oku
            response = requests.get(feed_url, headers=headers, timeout=10)
            feed = feedparser.parse(response.content)
            
            news_items = []
            
            for entry in feed.entries:
                try:
                    # Tarih parse et
                    if hasattr(entry, 'published_parsed') and entry.published_parsed:
                        published = datetime(*entry.published_parsed[:6])
                    elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                        published = datetime(*entry.updated_parsed[:6])
                    else:
                        published = datetime.now()
                    
                    # Sadece belirli zaman aralığındaki haberleri al
                    if published < cutoff_time:
                        continue
                    
                    # Başlık ve özet
                    title = getattr(entry, 'title', 'Başlık Yok')
                    summary = getattr(entry, 'summary', '')
                    if not summary:
                        summary = getattr(entry, 'description', '')
                    
                    # HTML etiketlerini temizle
                    title = self._clean_html(title)
                    summary = self._clean_html(summary)
                    
                    # Etiketleri topla
                    tags = []
                    if hasattr(entry, 'tags'):
                        tags = [tag.term for tag in entry.tags]
                    
                    news_item = NewsItem(
                        title=title,
                        summary=summary[:500],  # Özeti sınırla
                        link=getattr(entry, 'link', ''),
                        published=published,
                        source=source_name,
                        tags=tags
                    )
                    
                    news_items.append(news_item)
                    
                except Exception as e:
                    logger.warning(f"Entry parse hatası: {e}")
                    continue
            
            return news_items
            
        except Exception as e:
            logger.error(f"RSS feed parse hatası ({feed_url}): {e}")
            return []
    
    def _calculate_relevance_score(self, news_item: NewsItem, keywords: Dict[str, List[str]]) -> float:
        """Haberin önem skorunu hesapla"""
        score = 0.0
        text = f"{news_item.title} {news_item.summary}".lower()
        
        # Anahtar kelime eşleşmeleri
        for priority, word_list in keywords.items():
            for keyword in word_list:
                if keyword in text:
                    if priority == "high":
                        score += 3.0
                    elif priority == "medium":
                        score += 2.0
                    else:
                        score += 1.0
        
        # Başlıkta anahtar kelime varsa bonus
        title_text = news_item.title.lower()
        for priority, word_list in keywords.items():
            for keyword in word_list:
                if keyword in title_text:
                    score += 1.0
        
        # Yenilik bonusu
        hours_ago = (datetime.now() - news_item.published).total_seconds() / 3600
        if hours_ago < 1:
            score += 2.0
        elif hours_ago < 6:
            score += 1.0
        
        return score
    
    def _clean_html(self, text: str) -> str:
        """HTML etiketlerini temizle"""
        if not text:
            return ""
        
        # HTML etiketlerini kaldır
        clean = re.compile('<.*?>')
        text = re.sub(clean, '', text)
        
        # HTML varlıklarını çöz
        html_entities = {
            '&amp;': '&',
            '&lt;': '<',
            '&gt;': '>',
            '&quot;': '"',
            '&#39;': "'",
            '&nbsp;': ' '
        }
        
        for entity, char in html_entities.items():
            text = text.replace(entity, char)
        
        return text.strip()
    
    def get_trending_topics(self, news_list: List[NewsItem]) -> Dict[str, int]:
        """Trend olan konuları analiz et"""
        topic_counts = {}
        
        for news in news_list:
            text = f"{news.title} {news.summary}".lower()
            
            # Önemli kelimeleri say
            all_keywords = []
            for keyword_list in self.important_keywords.values():
                all_keywords.extend(keyword_list)
            for keyword_list in self.crypto_keywords.values():
                all_keywords.extend(keyword_list)
            
            for keyword in all_keywords:
                if keyword in text:
                    topic_counts[keyword] = topic_counts.get(keyword, 0) + 1
        
        # En çok bahsedilenleri döndür
        return dict(sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:10])

def test_rss_collector():
    """RSS toplayıcısını test et"""
    collector = RSSNewsCollector()
    
    print("🧪 RSS Haber Toplayıcısı Test Ediliyor...")
    
    # Finansal haberler
    financial_news = collector.get_financial_news(max_articles=5, hours_back=24)
    print(f"\n📈 Finansal Haberler ({len(financial_news)} adet):")
    for i, news in enumerate(financial_news[:3], 1):
        print(f"{i}. {news.title[:60]}... (Skor: {news.relevance_score:.1f})")
    
    # Kripto haberler
    crypto_news = collector.get_crypto_news(max_articles=5, hours_back=24)
    print(f"\n🪙 Kripto Haberler ({len(crypto_news)} adet):")
    for i, news in enumerate(crypto_news[:3], 1):
        print(f"{i}. {news.title[:60]}... (Skor: {news.relevance_score:.1f})")
    
    # Trend analizi
    all_news = financial_news + crypto_news
    trends = collector.get_trending_topics(all_news)
    print(f"\n🔥 Trend Konular:")
    for topic, count in list(trends.items())[:5]:
        print(f"• {topic}: {count} kez bahsedildi")

if __name__ == "__main__":
    test_rss_collector()
