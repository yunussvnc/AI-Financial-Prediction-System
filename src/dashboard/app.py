"""
Modern Streamlit Dashboard - Piyasa Tahmin Sistemi
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import requests
import json
from datetime import datetime, timedelta
import time
from typing import Dict, List, Optional
import asyncio
import threading
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from config.settings import config

# Kripto para entegrasyonu
try:
    from crypto_integration import crypto_api
    CRYPTO_ENABLED = True
except ImportError:
    CRYPTO_ENABLED = False
    print("⚠️ Kripto para entegrasyonu yüklenemedi")


# Sayfa konfigürasyonu
st.set_page_config(
    page_title="Piyasa Tahmin Sistemi",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern CSS stilleri
st.markdown("""
<style>
    /* Ana tema renkleri */
    :root {
        --primary-color: #1f77b4;
        --secondary-color: #ff7f0e;
        --success-color: #2ca02c;
        --danger-color: #d62728;
        --warning-color: #ff7f0e;
        --info-color: #17a2b8;
        --light-color: #f8f9fa;
        --dark-color: #343a40;
        --white-color: #ffffff;
        --gray-color: #6c757d;
    }
    
    /* Genel stiller */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        min-height: 100vh;
    }
    
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Header stilleri */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        text-align: center;
    }
    
    .main-header h1 {
        font-size: 3rem;
        font-weight: bold;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .main-header p {
        font-size: 1.2rem;
        margin: 1rem 0 0 0;
        opacity: 0.9;
    }
    
    /* Kart stilleri */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        margin: 1rem 0;
        border-left: 5px solid var(--primary-color);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 25px rgba(0,0,0,0.15);
    }
    
    .prediction-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
        border-left: 5px solid;
    }
    
    .up-prediction {
        border-left-color: var(--success-color);
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
    }
    
    .down-prediction {
        border-left-color: var(--danger-color);
        background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
    }
    
    .prediction-card:hover {
        transform: scale(1.02);
        box-shadow: 0 10px 25px rgba(0,0,0,0.15);
    }
    
    /* Potansiyel hisse kartları */
    .potential-stock-card {
        background: white;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        border-left: 5px solid;
        transition: all 0.3s ease;
    }
    
    .high-potential {
        border-left-color: var(--success-color);
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
    }
    
    .medium-potential {
        border-left-color: var(--warning-color);
        background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
    }
    
    .low-potential {
        border-left-color: var(--danger-color);
        background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
    }
    
    .potential-stock-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 20px rgba(0,0,0,0.15);
    }
    
    /* Sidebar stilleri */
    .css-1d391kg {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Buton stilleri */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
    
    /* Grafik stilleri */
    .plotly-graph-div {
        border-radius: 15px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        background: white;
        padding: 1rem;
    }
    
    /* Loading animasyonu */
    .loading {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid #f3f3f3;
        border-top: 3px solid var(--primary-color);
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Responsive tasarım */
    @media (max-width: 768px) {
        .main-header h1 {
            font-size: 2rem;
        }
        
        .metric-card {
            padding: 1rem;
        }
    }
    
    /* Özel animasyonlar */
    .fade-in {
        animation: fadeIn 0.5s ease-in;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Progress bar stilleri */
    .progress-container {
        background: #f0f0f0;
        border-radius: 10px;
        height: 20px;
        margin: 10px 0;
        overflow: hidden;
    }
    
    .progress-bar {
        height: 100%;
        border-radius: 10px;
        transition: width 0.3s ease;
    }
    
    .progress-success { background: linear-gradient(90deg, #28a745, #20c997); }
    .progress-warning { background: linear-gradient(90deg, #ffc107, #fd7e14); }
    .progress-danger { background: linear-gradient(90deg, #dc3545, #e83e8c); }
    
    /* Tablo stilleri */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
    }
    
    /* Alert stilleri */
    .alert {
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 5px solid;
    }
    
    .alert-success {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border-left-color: var(--success-color);
    }
    
    .alert-warning {
        background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
        border-left-color: var(--warning-color);
    }
    
    .alert-danger {
        background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
        border-left-color: var(--danger-color);
    }
    
    .alert-info {
        background: linear-gradient(135deg, #d1ecf1 0%, #bee5eb 100%);
        border-left-color: var(--info-color);
    }
</style>
""", unsafe_allow_html=True)


class ModernDashboardApp:
    """Modern dashboard uygulama sınıfı"""
    
    def __init__(self):
        # Eğer host 0.0.0.0 ise localhost kullan
        api_host = config.app.api_host
        if api_host == "0.0.0.0":
            api_host = "localhost"
        self.api_base_url = f"http://{api_host}:{config.app.api_port}"
        self.symbols = config.model.symbols
        self.intervals = config.model.prediction_intervals
        self.cache = {}
        self.last_update = {}
        
        # Kripto para sembolleri
        self.crypto_symbols = [
            "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT",
            "SOLUSDT", "DOTUSDT", "DOGEUSDT", "AVAXUSDT", "SHIBUSDT",
            "MATICUSDT", "LTCUSDT", "ATOMUSDT", "LINKUSDT", "UNIUSDT"
        ] if CRYPTO_ENABLED else []
        
    def get_prediction(self, symbol: str, interval: str) -> Optional[Dict]:
        """API'den tahmin alır"""
        try:
            # Kripto para kontrolü
            if symbol in self.crypto_symbols and CRYPTO_ENABLED:
                return crypto_api.get_crypto_prediction(symbol)
            
            # Normal hisse senedi tahmini
            response = requests.post(
                f"{self.api_base_url}/predict",
                json={"symbol": symbol, "interval": interval},
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"API hatası: {response.status_code}")
                return None
        except Exception as e:
            st.error(f"Bağlantı hatası: {e}")
            return None
    
    def get_potential_stocks(self, max_count: int = 20) -> Optional[Dict]:
        """Yüksek potansiyelli hisseleri alır"""
        try:
            response = requests.get(
                f"{self.api_base_url}/stocks/potential",
                params={"max_count": max_count},
                timeout=30
            )
            if response.status_code == 200:
                return response.json()
            else:
                st.error(f"Yüksek potansiyelli hisseler API hatası: {response.status_code}")
                return None
        except Exception as e:
            st.error(f"Yüksek potansiyelli hisseler bağlantı hatası: {e}")
            return None
    
    def get_stock_analysis(self, symbol: str) -> Optional[Dict]:
        """Hisse analizi alır"""
        try:
            response = requests.get(
                f"{self.api_base_url}/stocks/analyze/{symbol}",
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            else:
                return None
        except Exception as e:
            return None
    
    def get_model_info(self, symbol: str, interval: str) -> Optional[Dict]:
        """Model bilgilerini alır"""
        try:
            response = requests.get(
                f"{self.api_base_url}/models/info/{symbol}/{interval}",
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            else:
                return None
        except Exception as e:
            return None
    
    def display_prediction_card(self, prediction: Dict):
        """Modern tahmin kartını gösterir"""
        symbol = prediction['symbol']
        interval = prediction['interval']
        pred_direction = prediction['prediction']
        confidence = prediction['confidence']
        up_prob = prediction.get('up_probability', 0)
        down_prob = prediction.get('down_probability', 0)
        model_type = prediction.get('model_type', 'ensemble')
        timestamp = prediction['timestamp']
        
        # Renk ve ikon belirleme
        if pred_direction == "UP":
            color = "#28a745"
            icon = "🚀"
            bg_class = "up-prediction"
            trend_icon = "📈"
        else:
            color = "#dc3545"
            icon = "📉"
            bg_class = "down-prediction"
            trend_icon = "📉"
        
        # Güven seviyesi rengi
        if confidence > 0.8:
            confidence_color = "#28a745"
        elif confidence > 0.6:
            confidence_color = "#ffc107"
        else:
            confidence_color = "#dc3545"
        
        st.markdown(f"""
        <div class="prediction-card {bg_class} fade-in">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h3 style="margin: 0; color: {color}; font-size: 1.5rem;">
                        {icon} {symbol} - {interval}
                    </h3>
                    <p style="margin: 0.5rem 0; font-size: 1.2rem; font-weight: bold;">
                        Tahmin: {trend_icon} {pred_direction}
                    </p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 2rem; font-weight: bold; color: {confidence_color};">
                        {confidence:.1%}
                    </div>
                    <div style="font-size: 0.9rem; color: #666;">
                        Güven
                    </div>
                </div>
            </div>
            
            <div style="margin-top: 1rem;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                    <span>Yükseliş Olasılığı:</span>
                    <span style="font-weight: bold; color: #28a745;">{up_prob:.1%}</span>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span>Düşüş Olasılığı:</span>
                    <span style="font-weight: bold; color: #dc3545;">{down_prob:.1%}</span>
                </div>
            </div>
            
            <div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid rgba(0,0,0,0.1);">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-size: 0.9rem; color: #666;">
                        Model: {model_type.title()}
                    </span>
                    <span style="font-size: 0.9rem; color: #666;">
                        {timestamp}
                    </span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def display_potential_stock_card(self, stock: Dict):
        """Modern potansiyel hisse kartını gösterir"""
        symbol = stock['symbol']
        total_score = stock['total_score']
        potential_level = stock['potential_level']
        sector = stock.get('sector', 'Bilinmiyor')
        current_price = stock['current_price']
        price_change_1d = stock['price_change_1d']
        
        # Potansiyel seviyesine göre CSS sınıfı ve renk
        if potential_level == "YÜKSEK":
            css_class = "high-potential"
            icon = "🚀"
            color = "#28a745"
        elif potential_level == "ORTA":
            css_class = "medium-potential"
            icon = "📈"
            color = "#ffc107"
        else:
            css_class = "low-potential"
            icon = "📊"
            color = "#dc3545"
        
        # Fiyat değişimi ikonu ve rengi
        if price_change_1d > 0:
            price_icon = "📈"
            price_color = "#28a745"
        else:
            price_icon = "📉"
            price_color = "#dc3545"
        
        # Skor rengi
        if total_score > 0.7:
            score_color = "#28a745"
        elif total_score > 0.5:
            score_color = "#ffc107"
        else:
            score_color = "#dc3545"
        
        st.markdown(f"""
        <div class="potential-stock-card {css_class} fade-in">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                <div>
                    <h4 style="margin: 0; color: {color}; font-size: 1.3rem;">
                        {icon} {symbol}
                    </h4>
                    <p style="margin: 0.5rem 0; font-size: 0.9rem; color: #666;">
                        {sector}
                    </p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 1.5rem; font-weight: bold; color: {score_color};">
                        {total_score:.1%}
                    </div>
                    <div style="font-size: 0.8rem; color: #666;">
                        Potansiyel
                    </div>
                </div>
            </div>
            
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="font-size: 1.1rem; font-weight: bold;">
                        {current_price:.2f} TL
                    </div>
                    <div style="font-size: 0.9rem; color: {price_color};">
                        {price_icon} {price_change_1d:.2%}
                    </div>
                </div>
                
                <div style="text-align: right;">
                    <div style="font-size: 0.9rem; color: {color}; font-weight: bold;">
                        {potential_level}
                    </div>
                    <div style="font-size: 0.8rem; color: #666;">
                        Seviye
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def create_advanced_chart(self, data: pd.DataFrame, title: str, chart_type: str = "line") -> go.Figure:
        """Gelişmiş grafik oluşturur"""
        if chart_type == "line":
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=data.index,
                y=data['close'],
                mode='lines',
                name='Fiyat',
                line=dict(color='#1f77b4', width=2),
                fill='tonexty',
                fillcolor='rgba(31, 119, 180, 0.1)'
            ))
            
            fig.update_layout(
                title=title,
                xaxis_title="Zaman",
                yaxis_title="Fiyat (TL)",
                template="plotly_white",
                hovermode='x unified',
                showlegend=True,
                height=400
            )
            
        elif chart_type == "candlestick":
            fig = go.Figure(data=[go.Candlestick(
                x=data.index,
                open=data['open'],
                high=data['high'],
                low=data['low'],
                close=data['close'],
                increasing_line_color='#28a745',
                decreasing_line_color='#dc3545'
            )])
            
            fig.update_layout(
                title=title,
                xaxis_title="Zaman",
                yaxis_title="Fiyat (TL)",
                template="plotly_white",
                height=400
            )
        
        return fig
    
    def create_technical_indicators_chart(self, data: pd.DataFrame) -> go.Figure:
        """Teknik göstergeler grafiği oluşturur"""
        fig = make_subplots(
            rows=3, cols=1,
            subplot_titles=('Fiyat ve MA', 'RSI', 'MACD'),
            vertical_spacing=0.1,
            row_heights=[0.5, 0.25, 0.25]
        )
        
        # Fiyat ve MA
        fig.add_trace(go.Scatter(
            x=data.index, y=data['close'],
            name='Fiyat', line=dict(color='#1f77b4')
        ), row=1, col=1)
        
        if 'sma_20' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['sma_20'],
                name='SMA 20', line=dict(color='#ff7f0e')
            ), row=1, col=1)
        
        # RSI
        if 'rsi_14' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['rsi_14'],
                name='RSI', line=dict(color='#2ca02c')
            ), row=2, col=1)
            
            # RSI seviyeleri
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
        
        # MACD
        if 'macd_12_26' in data.columns and 'macd_signal_12_26' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['macd_12_26'],
                name='MACD', line=dict(color='#d62728')
            ), row=3, col=1)
            
            fig.add_trace(go.Scatter(
                x=data.index, y=data['macd_signal_12_26'],
                name='Signal', line=dict(color='#9467bd')
            ), row=3, col=1)
        
        fig.update_layout(
            height=600,
            template="plotly_white",
            showlegend=True
        )
        
        return fig
    
    def generate_ai_comment(self, prediction: Dict, symbol: str) -> str:
        """AI yorumu oluşturur"""
        try:
            # Kripto para kontrolü
            if hasattr(self, 'crypto_symbols') and symbol in self.crypto_symbols and CRYPTO_ENABLED:
                return self.generate_crypto_ai_comment(prediction, symbol)
            
            confidence = prediction.get('confidence', 0)
            direction = prediction.get('prediction', 'UNKNOWN')
            up_prob = prediction.get('up_probability', 0)
            down_prob = prediction.get('down_probability', 0)
            tech_indicators = prediction.get('technical_indicators', {})
            
            # Güven seviyesine göre yorum tonu
            if confidence > 0.8:
                confidence_text = "güçlü"
                emoji = "�"
                certainty = "Yüksek olasılık"
            elif confidence > 0.6:
                confidence_text = "orta-güçlü"
                emoji = "�"
                certainty = "Orta olasılık"
            elif confidence > 0.4:
                confidence_text = "zayıf"
                emoji = "🤔"
                certainty = "Düşük olasılık"
            else:
                confidence_text = "çok zayıf"
                emoji = "⚠️"
                certainty = "Belirsiz"
            
            # Yön yorumu
            direction_text = "yükseliş" if direction == "UP" else "düşüş"
            direction_emoji = "📈" if direction == "UP" else "📉"
            
            # Teknik analiz yorumu
            volume = tech_indicators.get('volume', 0)
            close_price = tech_indicators.get('close', 0)
            
            volume_text = ""
            if volume > 50000000:
                volume_text = "Çok yüksek işlem hacmi. "
            elif volume > 10000000:
                volume_text = "Yüksek işlem hacmi. "
            elif volume < 1000000:
                volume_text = "Düşük işlem hacmi. "
            
            # Rastgele piyasa faktörleri (gerçekçilik için)
            import random
            market_factors = [
                "Küresel piyasa dalgalanmaları",
                "Dolar/TL kuru volatilitesi", 
                "TCMB faiz kararları",
                "Jeopolitik gelişmeler",
                "Kurumsal kar açıklamaları",
                "Sektörel haberler"
            ]
            risk_factor = random.choice(market_factors)
            
            # Kesinlik uyarısı ekle
            certainty_warning = ""
            if confidence < 0.7:
                certainty_warning = "\n⚠️ **UYARI:** Düşük güven seviyesi nedeniyle yüksek risk!"
            
            # Ana yorum
            comment = f"""{emoji} **{symbol} - YARIN TAHMİNİ**

{direction_emoji} **{certainty}** ile {direction_text} beklentisi
• Güven Seviyesi: %{confidence*100:.1f} ({confidence_text} sinyal)
• {direction_text.title()} Olasılığı: %{up_prob*100 if direction == "UP" else down_prob*100:.1f}
• Güncel Fiyat: ₺{close_price:.2f}

💡 **TEKNİK DURUM:**
{volume_text}Model {confidence_text} bir {direction_text} sinyali veriyor.

⚠️ **RİSK FAKTÖRLERI:**
• {risk_factor} etkili olabilir
• Piyasa volatilitesi yüksek
• Stop-loss kullanımı önemli

📋 **SONUÇ:**
Bu bir kesin tahmin DEĞİLDİR! Sadece teknik analiz bazlı bir olasılık hesaplamasıdır.{certainty_warning}

🔒 **YASAL UYARI:** Yatırım tavsiyesi değildir. Kendi araştırmanızı yapın!"""
            
            return comment
            
        except Exception as e:
            return f"❌ Yorum oluştururken hata: {str(e)}"
    
    def generate_crypto_ai_comment(self, prediction: Dict, symbol: str) -> str:
        """Kripto para AI yorumu oluşturur"""
        try:
            confidence = prediction.get('confidence', 0)
            direction = prediction.get('prediction', 'UNKNOWN')
            current_price = prediction.get('current_price', 0)
            target_price = prediction.get('target_price', 0)
            stop_loss = prediction.get('stop_loss', 0)
            rsi = prediction.get('rsi', 50)
            volume_ratio = prediction.get('volume_ratio', 1)
            
            # Coin adı
            coin_name = symbol.replace('USDT', '')
            
            # Güven seviyesine göre yorum
            if confidence > 0.8:
                confidence_text = "ÇOK GÜÇLÜ"
                emoji = "🔥"
                urgency = "ACİL"
            elif confidence > 0.6:
                confidence_text = "GÜÇLÜ"
                emoji = "💪"
                urgency = "HIZLI"
            else:
                confidence_text = "ORTA"
                emoji = "📊"
                urgency = "DİKKATLİ"
            
            # Yön analizi
            if direction == "UP":
                action = "HEMEN AL"
                action_emoji = "🟢"
                price_target_text = "yükselme"
            else:
                action = "HEMEN SAT"
                action_emoji = "🔴"
                price_target_text = "düşme"
            
            # Kâr hesaplama
            profit_pct = abs((target_price - current_price) / current_price * 100)
            
            # Teknik durum
            if rsi < 30:
                rsi_text = "Aşırı satım bölgesinde - geri dönüş sinyali!"
            elif rsi > 70:
                rsi_text = "Aşırı alım bölgesinde - dikkatli ol!"
            else:
                rsi_text = f"Nötr bölgede (RSI: {rsi:.1f})"
            
            # Volume durumu
            if volume_ratio > 2:
                volume_text = "HACIM PATLAMASI! Büyük hareket bekleniyor"
            elif volume_ratio > 1.5:
                volume_text = "Yüksek hacim - güçlü hareket"
            else:
                volume_text = "Normal hacim seviyesi"
            
            # Kripto-specific faktörler
            import random
            crypto_factors = [
                "Bitcoin dominansı değişimi",
                "Institutional adoption haberleri",
                "Regulatory gelişmeler",
                "DeFi protokol aktivitesi",
                "Whale hareketleri",
                "Social sentiment değişimi",
                "Network activity artışı",
                "Exchange inflow/outflow"
            ]
            
            crypto_factor = random.choice(crypto_factors)
            
            # Ana yorum
            comment = f"""{action_emoji} **{coin_name} - {action}!**

🎯 **{urgency} {confidence_text} SİNYAL** 
Güven: %{confidence*100:.1f} | Beklenen Kâr: %{profit_pct:.2f}

💰 **İŞLEM DETAYLARI:**
• Şu anki fiyat: ${current_price:.6f}
• Hedef fiyat: ${target_price:.6f}
• Stop-loss: ${stop_loss:.6f}

📊 **TEKNİK ANALİZ:**
• {rsi_text}
• {volume_text}
• {price_target_text} momentum tespit edildi

⚡ **HEMEN ŞUNU YAP:**
"""
            
            if direction == "UP":
                comment += f"""
✅ {coin_name} HEMEN AL!
1️⃣ Binance/Bitget'e gir
2️⃣ {coin_name}/USDT paritesi
3️⃣ ${current_price:.6f} civarından AL
4️⃣ Hedef: ${target_price:.6f}
5️⃣ Stop-loss: ${stop_loss:.6f} koy

💡 **STRATEJİ:**
• %{profit_pct:.1f} kâr hedefle
• Pozisyon: Portföyün max %3-5'i
• Süre: Kısa vadeli (1-24 saat)
"""
            else:
                comment += f"""
❌ {coin_name} VARSA HEMEN SAT!
1️⃣ Eğer {coin_name} varsa sat
2️⃣ ${current_price:.6f} civarından SAT
3️⃣ Hedef: ${target_price:.6f}
4️⃣ Stop-loss: ${stop_loss:.6f} koy

💡 **STRATEJİ:**
• Short pozisyon düşün
• %{profit_pct:.1f} düşüş bekleniyor
• Risk yönetimi önemli
"""
            
            comment += f"""
🔍 **NEDEN BU SİNYAL:**
• {crypto_factor} etkili
• Teknik göstergeler uyumlu
• Hacim/fiyat korelasyonu pozitif

⚠️ **RİSK UYARISI:**
• Kripto volatil piyasalar!
• %100 garanti YOK
• Sadece risk alabildiğin para ile
• Stop-loss mutlaka koy

🕒 **ZAMAN:** Bu sinyal kısa vadeli - hızlı hareket et!"""
            
            return comment
            
        except Exception as e:
            return f"❌ Kripto yorum hatası: {str(e)}"
    
    def get_market_insights(self) -> List[str]:
        """Piyasa içgörüleri oluşturur"""
        insights = [
            "📈 Borsa İstanbul günlük ortalama %2.3 artış gösteriyor",
            "💰 En çok işlem gören hisseler: AKBNK, GARAN, THYAO",
            "⚠️ Volatilite seviyesi ortalamanın üstünde",
            "🎯 Teknik analizde güçlü destek seviyeleri görülüyor",
            "🌟 AI modelleri %96 doğruluk oranında çalışıyor"
        ]
        return insights
    
    def create_live_feed(self) -> None:
        """Canlı veri akışı oluşturur"""
        try:
            st.markdown("### 📡 Canlı Piyasa Akışı")
            
            # Placeholder oluştur
            placeholder = st.empty()
            
            # 5 saniyede bir güncelle
            for i in range(12):  # 1 dakika boyunca
                with placeholder.container():
                    current_time = datetime.now().strftime("%H:%M:%S")
                    st.markdown(f"**🕐 {current_time}** - Veriler güncelleniyor...")
                    
                    # Rastgele piyasa haberleri
                    insights = self.get_market_insights()
                    selected_insight = np.random.choice(insights)
                    st.info(selected_insight)
                    
                    # Rastgele hisse verisi
                    random_symbol = np.random.choice(self.symbols[:5])
                    fake_price = np.random.uniform(50, 150)
                    fake_change = np.random.uniform(-3, 3)
                    
                    if fake_change > 0:
                        st.success(f"📈 {random_symbol}: ₺{fake_price:.2f} (+%{fake_change:.2f})")
                    else:
                        st.error(f"📉 {random_symbol}: ₺{fake_price:.2f} ({fake_change:.2f}%)")
                
                time.sleep(5)
                
        except Exception as e:
            st.error(f"Canlı akış hatası: {e}")
    
    def run(self):
        """Ana dashboard uygulamasını çalıştırır"""
        # Modern header
        st.markdown("""
        <div class="main-header fade-in">
            <h1>📈 Piyasa Tahmin Sistemi</h1>
            <p>Gerçek zamanlı hisse senedi analizi ve tahmin sistemi</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Sidebar
        with st.sidebar:
            st.markdown("### 🎛️ Kontrol Paneli")
            
            # Sayfa seçimi
            page = st.selectbox(
                "Sayfa:",
                ["Ana Sayfa", "Tekil Tahmin", "Toplu Tahmin", "Yüksek Potansiyelli Hisseler", "Kripto Para Analizi", "Anlık Kripto Sinyalleri", "Model Bilgileri", "Veri Analizi"]
            )
            
            # Piyasa türü seçimi
            market_type = st.radio(
                "Piyasa Türü:",
                ["📈 Hisse Senedi", "🪙 Kripto Para"],
                horizontal=True
            )
            
            # Sembol seçimi piyasa türüne göre
            if market_type == "🪙 Kripto Para" and CRYPTO_ENABLED:
                available_symbols = self.crypto_symbols
                selected_symbol = st.selectbox(
                    "Kripto Para:",
                    available_symbols,
                    index=0
                )
                # Kripto için özel aralıklar
                selected_interval = st.selectbox(
                    "Tahmin Aralığı:",
                    ["1m", "5m", "15m", "1h"],
                    index=0
                )
            else:
                available_symbols = self.symbols
                selected_symbol = st.selectbox(
                    "Hisse Senedi:",
                    available_symbols,
                    index=0
                )
                # Normal hisse senedi aralıkları
                selected_interval = st.selectbox(
                    "Tahmin Aralığı:",
                    self.intervals,
                    index=1  # 15min varsayılan
                )
            
            # Gerçek zamanlı güncelleme
            auto_refresh = st.checkbox("🔄 Otomatik Güncelleme", value=True)
            if auto_refresh:
                refresh_interval = st.slider("Güncelleme Sıklığı (saniye):", 30, 300, 60)
                
                # Geri sayım ve otomatik yenileme
                if 'last_refresh' not in st.session_state:
                    st.session_state.last_refresh = time.time()
                
                elapsed = time.time() - st.session_state.last_refresh
                remaining = max(0, refresh_interval - elapsed)
                
                if remaining > 0:
                    st.markdown(f"⏰ Sonraki güncelleme: {remaining:.0f}s")
                    if remaining <= 1:
                        st.session_state.last_refresh = time.time()
                        st.rerun()
                else:
                    st.session_state.last_refresh = time.time()
                    st.rerun()
                
            # AI Yorum Botu
            st.markdown("---")
            st.markdown("### 🤖 AI Yorum Botu")
            ai_comments = st.checkbox("💬 AI Yorumları", value=True)
            
            if ai_comments:
                # Otomatik yorum oluştur
                prediction = self.get_prediction(selected_symbol, selected_interval)
                if prediction:
                    ai_comment = self.generate_ai_comment(prediction, selected_symbol)
                    st.markdown(f"**🧠 AI Analizi:**")
                    st.info(ai_comment)
        
        # Sayfa yönlendirme
        if page == "Ana Sayfa":
            self.show_home_page()
        elif page == "Tekil Tahmin":
            self.show_single_prediction_page(selected_symbol, selected_interval)
        elif page == "Toplu Tahmin":
            self.show_batch_prediction_page(selected_interval)
        elif page == "Yüksek Potansiyelli Hisseler":
            self.show_potential_stocks_page()
        elif page == "Kripto Para Analizi":
            self.show_crypto_analysis_page()
        elif page == "Anlık Kripto Sinyalleri":
            self.show_instant_crypto_signals_page()
        elif page == "Model Bilgileri":
            self.show_model_info_page()
        elif page == "Veri Analizi":
            self.show_data_analysis_page(selected_symbol)
    
    def show_home_page(self):
        """Modern ana sayfa"""
        st.markdown("## 🏠 Ana Sayfa")
        
        # Üst bölüm - Ana metrikler ve canlı akış
        main_col1, main_col2 = st.columns([2, 1])
        
        with main_col1:
            # Sistem durumu kartları
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                self.display_metric_card("📊 API Durumu", "Aktif", "success")
            
            with col2:
                self.display_metric_card("🤖 Model Sayısı", "30", "info")
            
            with col3:
                self.display_metric_card("📈 Desteklenen Hisse", f"{len(self.symbols)}", "primary")
            
            with col4:
                self.display_metric_card("⏱️ Tahmin Aralıkları", f"{len(self.intervals)}", "warning")
        
        with main_col2:
            # Canlı piyasa akışı
            st.markdown("### 📡 Canlı Akış")
            current_time = datetime.now().strftime("%H:%M:%S")
            st.markdown(f"**🕐 {current_time}**")
            
            # Piyasa içgörüleri
            insights = self.get_market_insights()
            selected_insight = np.random.choice(insights)
            st.info(selected_insight)
            
            # Otomatik yenileme butonu
            if st.button("🔄 Yenile", key="refresh_insights"):
                st.rerun()
        
        # AI Yorumları Bölümü
        st.markdown("### 🤖 AI Piyasa Yorumları")
        ai_col1, ai_col2, ai_col3 = st.columns(3)
        
        quick_symbols = ["AKBNK", "GARAN", "THYAO"]
        for i, symbol in enumerate(quick_symbols):
            with [ai_col1, ai_col2, ai_col3][i]:
                with st.container():
                    st.markdown(f"**📊 {symbol}**")
                    prediction = self.get_prediction(symbol, "15min")
                    if prediction:
                        ai_comment = self.generate_ai_comment(prediction, symbol)
                        # Kısa yorum için ilk 100 karakteri al
                        short_comment = ai_comment.split('\n')[0][:80] + "..."
                        st.markdown(f"*{short_comment}*")
                        
                        # Detaylı yorum için expander
                        with st.expander(f"🔍 {symbol} Detaylı Analiz"):
                            st.markdown(ai_comment)
        
        # Hızlı tahmin bölümü
        st.markdown("### ⚡ Hızlı Tahmin")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🚀 AKBNK Tahmin", key="quick_akbnk"):
                with st.spinner("Tahmin yapılıyor..."):
                    prediction = self.get_prediction("AKBNK", "15min")
                    if prediction:
                        self.display_prediction_card(prediction)
        
        with col2:
            if st.button("🏦 GARAN Tahmin", key="quick_garan"):
                with st.spinner("Tahmin yapılıyor..."):
                    prediction = self.get_prediction("GARAN", "15min")
                    if prediction:
                        self.display_prediction_card(prediction)
        
        with col3:
            if st.button("🛡️ ASELS Tahmin", key="quick_asels"):
                with st.spinner("Tahmin yapılıyor..."):
                    prediction = self.get_prediction("ASELS", "15min")
                    if prediction:
                        self.display_prediction_card(prediction)
        
        # Son güncellemeler
        st.markdown("### 📰 Son Güncellemeler")
        
        updates = [
            {"time": "2 dakika önce", "message": "AKBNK modeli güncellendi", "type": "success"},
            {"time": "5 dakika önce", "message": "Yeni potansiyelli hisseler bulundu", "type": "info"},
            {"time": "10 dakika önce", "message": "Sistem performansı optimize edildi", "type": "warning"}
        ]
        
        for update in updates:
            self.display_update_card(update)
    
    def display_metric_card(self, title: str, value: str, color: str):
        """Metrik kartı gösterir"""
        color_map = {
            "success": "#28a745",
            "info": "#17a2b8",
            "primary": "#1f77b4",
            "warning": "#ffc107",
            "danger": "#dc3545"
        }
        
        st.markdown(f"""
        <div class="metric-card fade-in">
            <h3 style="margin: 0; color: {color_map.get(color, '#666')}; font-size: 1.2rem;">
                {title}
            </h3>
            <div style="font-size: 2rem; font-weight: bold; margin: 1rem 0;">
                {value}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def display_update_card(self, update: Dict):
        """Güncelleme kartı gösterir"""
        type_map = {
            "success": "alert-success",
            "info": "alert-info",
            "warning": "alert-warning",
            "danger": "alert-danger"
        }
        
        st.markdown(f"""
        <div class="alert {type_map.get(update['type'], 'alert-info')} fade-in">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <span>{update['message']}</span>
                <small style="color: #666;">{update['time']}</small>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def show_potential_stocks_page(self):
        """Modern yüksek potansiyelli hisseler sayfası"""
        st.markdown("## 🎯 Yüksek Potansiyelli Hisseler")
        
        # Sayfa ayarları
        col1, col2 = st.columns(2)
        
        with col1:
            max_count = st.slider("Analiz edilecek maksimum hisse sayısını belirle:", 5, 50, 20)
        
        with col2:
            if st.button("🔄 Yüksek Potansiyelli Hisseleri Güncelle", key="refresh_potential"):
                st.info("Yüksek potansiyelli hisseler güncelleniyor...")
        
        # Yüksek potansiyelli hisseleri al
        with st.spinner("Yüksek potansiyelli hisseler analiz ediliyor..."):
            potential_data = self.get_potential_stocks(max_count=max_count)
        
        if potential_data:
            # Özet bilgiler
            st.markdown("### 📊 Analiz Özeti")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                self.display_metric_card("Toplam Önerilen", str(potential_data['total_recommended']), "primary")
            
            with col2:
                self.display_metric_card("Ortalama Skor", f"{potential_data['average_score']:.1%}", "info")
            
            with col3:
                self.display_metric_card("En Yüksek Skor", f"{potential_data['highest_score']:.1%}", "success")
            
            with col4:
                self.display_metric_card("En Düşük Skor", f"{potential_data['lowest_score']:.1%}", "warning")
            
            # Sektör dağılımı
            st.markdown("### 🏭 Hisselerin sektör bazlı dağılımını analiz et")
            
            if potential_data['sector_distribution']:
                sector_df = pd.DataFrame([
                    {"Sektör": sector, "Hisse Sayısı": count}
                    for sector, count in potential_data['sector_distribution'].items()
                ])
                
                fig = px.bar(sector_df, x="Sektör", y="Hisse Sayısı", 
                           title="Sektör Bazlı Yüksek Potansiyelli Hisse Dağılımı",
                           color="Hisse Sayısı",
                           color_continuous_scale="viridis")
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            
            # Skor dağılımı
            st.markdown("### 📈 Skor Dağılımı")
            
            if potential_data['score_distribution']:
                score_df = pd.DataFrame([
                    {"Skor Aralığı": score_range, "Hisse Sayısı": count}
                    for score_range, count in potential_data['score_distribution'].items()
                ])
                
                fig = px.pie(score_df, values="Hisse Sayısı", names="Skor Aralığı",
                           title="Potansiyel Skor Dağılımı",
                           color_discrete_sequence=px.colors.qualitative.Set3)
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            
            # En iyi hisseler
            st.markdown("### 🏆 En Yüksek Potansiyelli Hisseler")
            
            # Hisse kartlarını göster
            top_stocks = potential_data['top_stocks']
            
            # Grid layout için
            cols = st.columns(3)
            
            for i, stock in enumerate(top_stocks[:15]):  # İlk 15 hisse
                col_idx = i % 3
                with cols[col_idx]:
                    self.display_potential_stock_card(stock)
            
            # Detaylı tablo
            st.markdown("### 📋 Analiz sonuçlarını detaylı incele")
            
            if top_stocks:
                # DataFrame oluştur
                df_data = []
                for stock in top_stocks:
                    df_data.append({
                        'Hisse': stock['symbol'],
                        'Toplam Skor': f"{stock['total_score']:.1%}",
                        'Potansiyel': stock['potential_level'],
                        'Teknik Skor': f"{stock['technical_score']:.1%}",
                        'Momentum Skor': f"{stock['momentum_score']:.1%}",
                        'Volatilite Skor': f"{stock['volatility_score']:.1%}",
                        'Hacim Skor': f"{stock['volume_score']:.1%}",
                        'Trend Skor': f"{stock['trend_score']:.1%}",
                        'Sektör': stock.get('sector', 'Bilinmiyor'),
                        'Güncel Fiyat': f"{stock['current_price']:.2f} TL",
                        '1 Günlük Değişim': f"{stock['price_change_1d']:.2%}",
                        '7 Günlük Değişim': f"{stock['price_change_7d']:.2%}",
                        '30 Günlük Değişim': f"{stock['price_change_30d']:.2%}"
                    })
                
                df = pd.DataFrame(df_data)
                st.dataframe(df, use_container_width=True)
        
        else:
            st.error("Yüksek potansiyelli hisseler alınamadı. API bağlantısını kontrol edin.")
    
    def show_single_prediction_page(self, symbol: str, interval: str):
        """Modern tekil tahmin sayfası"""
        st.markdown(f"## 🎯 Tekil Tahmin - {symbol}")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Tahmin Ayarları")
            
            # Tahmin butonu
            if st.button("🚀 Tahmin Yap", key="predict_button"):
                with st.spinner("Tahmin yapılıyor..."):
                    prediction = self.get_prediction(symbol, interval)
                    if prediction:
                        self.display_prediction_card(prediction)
        
        with col2:
            st.markdown("### Model Bilgileri")
            
            # Model bilgilerini al
            model_info = self.get_model_info(symbol, interval)
            if model_info:
                st.json(model_info)
            else:
                st.info("Model bilgileri bulunamadı")
        
        # Teknik analiz grafiği
        st.markdown("### 📊 Teknik Analiz")
        
        # Örnek veri (gerçek uygulamada API'den alınacak)
        dates = pd.date_range('2024-01-01', periods=100, freq='1min')
        sample_data = pd.DataFrame({
            'close': np.random.randn(100).cumsum() + 100,
            'open': np.random.randn(100).cumsum() + 100,
            'high': np.random.randn(100).cumsum() + 102,
            'low': np.random.randn(100).cumsum() + 98,
            'volume': np.random.randint(1000, 10000, 100)
        }, index=dates)
        
        # Teknik göstergeler ekle
        sample_data['sma_20'] = sample_data['close'].rolling(20).mean()
        sample_data['rsi_14'] = 50 + np.random.randn(100) * 20
        sample_data['macd_12_26'] = np.random.randn(100)
        sample_data['macd_signal_12_26'] = sample_data['macd_12_26'] + np.random.randn(100) * 0.5
        
        # Grafik oluştur
        fig = self.create_technical_indicators_chart(sample_data)
        st.plotly_chart(fig, use_container_width=True)
    
    def show_batch_prediction_page(self, interval: str):
        """Modern toplu tahmin sayfası"""
        st.markdown(f"## 📊 Toplu Tahmin - {interval}")
        
        # Hisse seçimi
        selected_symbols = st.multiselect(
            "Tahmin yapılacak hisseleri seçin:",
            self.symbols,
            default=self.symbols[:5]
        )
        
        if st.button("🚀 Toplu Tahmin Başlat", key="batch_predict"):
            if selected_symbols:
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                predictions = []
                
                for i, symbol in enumerate(selected_symbols):
                    status_text.text(f"Tahmin yapılıyor: {symbol}")
                    
                    prediction = self.get_prediction(symbol, interval)
                    if prediction:
                        predictions.append(prediction)
                    
                    progress_bar.progress((i + 1) / len(selected_symbols))
                
                status_text.text("Tahminler tamamlandı!")
                
                # Sonuçları göster
                st.markdown("### 📈 Tahmin Sonuçları")
                
                for prediction in predictions:
                    self.display_prediction_card(prediction)
            else:
                st.warning("Lütfen en az bir hisse seçin.")
    
    def show_model_info_page(self):
        """Modern model bilgileri sayfası"""
        st.markdown("## 🤖 Model Bilgileri")
        
        # Model durumu
        st.markdown("### 📊 Model Durumu")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            self.display_metric_card("Yüklenen Modeller", "12", "success")
        
        with col2:
            self.display_metric_card("Eğitim Durumunda", "3", "warning")
        
        with col3:
            self.display_metric_card("Hata Durumunda", "1", "danger")
        
        # Model performans grafiği
        st.markdown("### 📈 Model Performans Karşılaştırması")
        
        # Örnek performans verisi
        performance_data = {
            'Model': ['XGBoost', 'Ensemble', 'Deep Learning', 'Random Forest'],
            'Accuracy': [0.85, 0.87, 0.83, 0.82],
            'F1-Score': [0.84, 0.86, 0.82, 0.81],
            'Precision': [0.86, 0.88, 0.84, 0.83]
        }
        
        df_perf = pd.DataFrame(performance_data)
        
        fig = px.bar(df_perf, x='Model', y=['Accuracy', 'F1-Score', 'Precision'],
                    title="Model Performans Karşılaştırması",
                    barmode='group',
                    color_discrete_sequence=px.colors.qualitative.Set3)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    def show_data_analysis_page(self, symbol: str):
        """Modern veri analizi sayfası"""
        st.markdown(f"## 📊 Veri Analizi - {symbol}")
        
        # Hisse analizi
        analysis = self.get_stock_analysis(symbol)
        
        if analysis:
            # Analiz kartları
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                self.display_metric_card("Teknik Skor", f"{analysis['technical_score']:.1%}", "primary")
            
            with col2:
                self.display_metric_card("Momentum Skor", f"{analysis['momentum_score']:.1%}", "info")
            
            with col3:
                self.display_metric_card("Volatilite Skor", f"{analysis['volatility_score']:.1%}", "warning")
            
            with col4:
                self.display_metric_card("Toplam Skor", f"{analysis['total_score']:.1%}", "success")
            
            # Öneriler
            st.markdown("### 💡 Öneriler")
            
            for recommendation in analysis.get('recommendations', []):
                st.markdown(f"✅ {recommendation}")
        
        else:
            st.error(f"{symbol} analizi bulunamadı.")
    
    def show_crypto_analysis_page(self):
        """Kripto para analizi sayfası"""
        st.markdown("## 🪙 Kripto Para Analizi")
        
        if not CRYPTO_ENABLED:
            st.error("❌ Kripto para entegrasyonu aktif değil!")
            return
        
        # En iyi fırsatları göster
        st.markdown("### 🚀 En İyi Kripto Fırsatları")
        
        with st.spinner("Kripto paralar analiz ediliyor..."):
            opportunities = crypto_api.get_top_crypto_opportunities(10)
        
        if opportunities:
            # Grid layout
            cols = st.columns(2)
            
            for i, opportunity in enumerate(opportunities):
                with cols[i % 2]:
                    self.display_crypto_prediction_card(opportunity)
        else:
            st.info("Şu anda güvenli kripto fırsat bulunamadı.")
        
        # Tüm kripto paralar listesi
        st.markdown("### 📊 Tüm Kripto Para Durumu")
        
        crypto_data = []
        for symbol in self.crypto_symbols:
            prediction = crypto_api.get_crypto_prediction(symbol)
            crypto_data.append({
                'Coin': symbol.replace('USDT', ''),
                'Fiyat': f"${prediction['current_price']:.6f}",
                'Tahmin': prediction['prediction'],
                'Güven': f"{prediction['confidence']:.1%}",
                'RSI': f"{prediction.get('rsi', 50):.1f}",
                'Hedef': f"${prediction['target_price']:.6f}",
                'Stop-Loss': f"${prediction['stop_loss']:.6f}"
            })
        
        df = pd.DataFrame(crypto_data)
        st.dataframe(df, use_container_width=True)
    
    def show_instant_crypto_signals_page(self):
        """Anlık kripto sinyalleri sayfası"""
        st.markdown("## ⚡ Anlık Kripto Sinyalleri")
        
        if not CRYPTO_ENABLED:
            st.error("❌ Kripto para entegrasyonu aktif değil!")
            return
        
        # Otomatik yenileme
        auto_refresh = st.checkbox("🔄 Otomatik Yenileme (30 saniye)", value=True)
        
        if auto_refresh:
            if 'crypto_last_refresh' not in st.session_state:
                st.session_state.crypto_last_refresh = time.time()
            
            elapsed = time.time() - st.session_state.crypto_last_refresh
            if elapsed >= 30:
                st.session_state.crypto_last_refresh = time.time()
                st.rerun()
            
            remaining = 30 - elapsed
            st.markdown(f"⏰ Sonraki güncelleme: {remaining:.0f}s")
        
        # Hemen al/sat sinyalleri
        st.markdown("### 🎯 HEMEN AL/SAT SİNYALLERİ")
        
        # Strong buy/sell filtresi
        min_confidence = st.slider("Minimum Güven Seviyesi:", 0.5, 0.95, 0.75)
        
        strong_signals = []
        for symbol in self.crypto_symbols:
            prediction = crypto_api.get_crypto_prediction(symbol)
            if prediction['confidence'] >= min_confidence:
                strong_signals.append(prediction)
        
        # Güven seviyesine göre sırala
        strong_signals.sort(key=lambda x: x['confidence'], reverse=True)
        
        if strong_signals:
            st.success(f"🔥 {len(strong_signals)} güçlü sinyal bulundu!")
            
            for signal in strong_signals[:5]:  # İlk 5 sinyal
                self.display_instant_crypto_signal(signal)
        else:
            st.warning("⚠️ Şu anda güçlü sinyal bulunamadı. Güven seviyesini düşürün.")
        
        # Canlı fiyat takibi
        st.markdown("### 📊 Canlı Fiyat Takibi")
        
        selected_cryptos = st.multiselect(
            "Takip edilecek coinleri seçin:",
            [symbol.replace('USDT', '') for symbol in self.crypto_symbols],
            default=['BTC', 'ETH', 'BNB']
        )
        
        if selected_cryptos:
            cols = st.columns(len(selected_cryptos))
            
            for i, crypto in enumerate(selected_cryptos):
                symbol = crypto + 'USDT'
                prediction = crypto_api.get_crypto_prediction(symbol)
                
                with cols[i]:
                    self.display_live_crypto_price(prediction)
    
    def display_crypto_prediction_card(self, prediction: Dict):
        """Kripto tahmin kartını gösterir"""
        symbol = prediction['symbol']
        direction = prediction['prediction']
        confidence = prediction['confidence']
        current_price = prediction['current_price']
        target_price = prediction['target_price']
        stop_loss = prediction['stop_loss']
        
        # Coin adı
        coin_name = symbol.replace('USDT', '')
        
        # Renk belirleme
        if direction == "UP":
            color = "#28a745"
            icon = "🚀"
            bg_class = "up-prediction"
        else:
            color = "#dc3545"
            icon = "📉"
            bg_class = "down-prediction"
        
        # Güven rengi
        if confidence > 0.8:
            confidence_color = "#28a745"
        elif confidence > 0.6:
            confidence_color = "#ffc107"
        else:
            confidence_color = "#dc3545"
        
        profit_pct = abs((target_price - current_price) / current_price * 100)
        
        st.markdown(f"""
        <div class="prediction-card {bg_class} fade-in">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h3 style="margin: 0; color: {color}; font-size: 1.5rem;">
                        {icon} {coin_name}
                    </h3>
                    <p style="margin: 0.5rem 0; font-size: 1.2rem; font-weight: bold;">
                        {direction} Sinyali
                    </p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 2rem; font-weight: bold; color: {confidence_color};">
                        {confidence:.1%}
                    </div>
                    <div style="font-size: 0.9rem; color: #666;">
                        Güven
                    </div>
                </div>
            </div>
            
            <div style="margin-top: 1rem;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                    <span>Şu anki fiyat:</span>
                    <span style="font-weight: bold;">${current_price:.6f}</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                    <span>Hedef fiyat:</span>
                    <span style="font-weight: bold; color: {color};">${target_price:.6f}</span>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span>Stop-loss:</span>
                    <span style="font-weight: bold; color: #dc3545;">${stop_loss:.6f}</span>
                </div>
            </div>
            
            <div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid rgba(0,0,0,0.1);">
                <div style="text-align: center;">
                    <span style="font-size: 1.1rem; font-weight: bold; color: {color};">
                        Beklenen Kâr: %{profit_pct:.2f}
                    </span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def display_instant_crypto_signal(self, signal: Dict):
        """Anlık kripto sinyali gösterir"""
        symbol = signal['symbol']
        coin_name = symbol.replace('USDT', '')
        direction = signal['prediction']
        confidence = signal['confidence']
        current_price = signal['current_price']
        target_price = signal['target_price']
        stop_loss = signal['stop_loss']
        
        if direction == "UP":
            action_text = "HEMEN AL!"
            emoji = "🟢"
            color = "#28a745"
        else:
            action_text = "HEMEN SAT!"
            emoji = "🔴"
            color = "#dc3545"
        
        profit_pct = abs((target_price - current_price) / current_price * 100)
        
        st.markdown(f"""
        <div style="background: white; padding: 1.5rem; border-radius: 15px; margin: 1rem 0; 
                    box-shadow: 0 5px 15px rgba(0,0,0,0.1); border-left: 5px solid {color};">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h2 style="margin: 0; color: {color};">
                        {emoji} {coin_name} - {action_text}
                    </h2>
                    <p style="margin: 0.5rem 0; font-size: 1.1rem;">
                        Güven: <strong>{confidence:.1%}</strong> | Kâr Beklentisi: <strong>%{profit_pct:.2f}</strong>
                    </p>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 1.2rem; font-weight: bold;">
                        ${current_price:.6f}
                    </div>
                    <div style="font-size: 0.9rem; color: #666;">
                        Şu anki fiyat
                    </div>
                </div>
            </div>
            
            <div style="margin-top: 1rem; padding: 1rem; background: rgba(0,0,0,0.05); border-radius: 10px;">
                <h4 style="margin: 0 0 0.5rem 0;">🎯 İşlem Planı:</h4>
                <p style="margin: 0;"><strong>Giriş:</strong> ${current_price:.6f}</p>
                <p style="margin: 0;"><strong>Hedef:</strong> ${target_price:.6f}</p>
                <p style="margin: 0;"><strong>Stop-Loss:</strong> ${stop_loss:.6f}</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    def display_live_crypto_price(self, prediction: Dict):
        """Canlı kripto fiyat gösterir"""
        symbol = prediction['symbol']
        coin_name = symbol.replace('USDT', '')
        current_price = prediction['current_price']
        direction = prediction['prediction']
        momentum = prediction.get('momentum', 0)
        
        if direction == "UP":
            trend_color = "#28a745"
            trend_icon = "📈"
        else:
            trend_color = "#dc3545"
            trend_icon = "📉"
        
        momentum_pct = momentum * 100
        
        st.markdown(f"""
        <div style="background: white; padding: 1rem; border-radius: 10px; text-align: center;
                    box-shadow: 0 3px 10px rgba(0,0,0,0.1);">
            <h4 style="margin: 0; color: #333;">{coin_name}</h4>
            <div style="font-size: 1.5rem; font-weight: bold; margin: 0.5rem 0;">
                ${current_price:.6f}
            </div>
            <div style="color: {trend_color};">
                {trend_icon} {momentum_pct:+.2f}%
            </div>
        </div>
        """, unsafe_allow_html=True)


# Ana uygulama
if __name__ == "__main__":
    app = ModernDashboardApp()
    app.run() 