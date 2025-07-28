"""
Modern Dashboard Bileşenleri
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import asyncio
import threading
import time


class AdvancedChartComponents:
    """Gelişmiş grafik bileşenleri"""
    
    @staticmethod
    def create_candlestick_chart(data: pd.DataFrame, title: str = "Fiyat Grafiği") -> go.Figure:
        """Gelişmiş mum grafiği oluşturur"""
        fig = go.Figure()
        
        # Mum grafiği
        fig.add_trace(go.Candlestick(
            x=data.index,
            open=data['open'],
            high=data['high'],
            low=data['low'],
            close=data['close'],
            name='Fiyat',
            increasing_line_color='#28a745',
            decreasing_line_color='#dc3545',
            increasing_fillcolor='#28a745',
            decreasing_fillcolor='#dc3545'
        ))
        
        # Hareketli ortalamalar
        if 'sma_20' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['sma_20'],
                name='SMA 20', line=dict(color='#ff7f0e', width=2)
            ))
        
        if 'ema_12' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['ema_12'],
                name='EMA 12', line=dict(color='#1f77b4', width=2)
            ))
        
        # Bollinger Bands
        if all(col in data.columns for col in ['bb_upper_20', 'bb_middle_20', 'bb_lower_20']):
            fig.add_trace(go.Scatter(
                x=data.index, y=data['bb_upper_20'],
                name='BB Üst', line=dict(color='#17a2b8', width=1, dash='dash'),
                fill=None
            ))
            
            fig.add_trace(go.Scatter(
                x=data.index, y=data['bb_lower_20'],
                name='BB Alt', line=dict(color='#17a2b8', width=1, dash='dash'),
                fill='tonexty', fillcolor='rgba(23, 162, 184, 0.1)'
            ))
        
        fig.update_layout(
            title=title,
            xaxis_title="Zaman",
            yaxis_title="Fiyat (TL)",
            template="plotly_white",
            height=500,
            showlegend=True,
            hovermode='x unified'
        )
        
        return fig
    
    @staticmethod
    def create_volume_chart(data: pd.DataFrame, title: str = "Hacim Grafiği") -> go.Figure:
        """Hacim grafiği oluşturur"""
        fig = go.Figure()
        
        # Hacim çubukları
        colors = ['#28a745' if close > open else '#dc3545' 
                 for close, open in zip(data['close'], data['open'])]
        
        fig.add_trace(go.Bar(
            x=data.index,
            y=data['volume'],
            name='Hacim',
            marker_color=colors,
            opacity=0.7
        ))
        
        # Hacim ortalaması
        if 'volume_sma_20' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['volume_sma_20'],
                name='Hacim Ortalama', line=dict(color='#ff7f0e', width=2)
            ))
        
        fig.update_layout(
            title=title,
            xaxis_title="Zaman",
            yaxis_title="Hacim",
            template="plotly_white",
            height=300,
            showlegend=True
        )
        
        return fig
    
    @staticmethod
    def create_technical_indicators_chart(data: pd.DataFrame) -> go.Figure:
        """Teknik göstergeler grafiği oluşturur"""
        fig = make_subplots(
            rows=4, cols=1,
            subplot_titles=('Fiyat ve MA', 'RSI', 'MACD', 'Hacim'),
            vertical_spacing=0.08,
            row_heights=[0.4, 0.2, 0.2, 0.2]
        )
        
        # Fiyat ve MA
        fig.add_trace(go.Candlestick(
            x=data.index,
            open=data['open'],
            high=data['high'],
            low=data['low'],
            close=data['close'],
            name='Fiyat',
            increasing_line_color='#28a745',
            decreasing_line_color='#dc3545'
        ), row=1, col=1)
        
        if 'sma_20' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['sma_20'],
                name='SMA 20', line=dict(color='#ff7f0e')
            ), row=1, col=1)
        
        if 'ema_12' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['ema_12'],
                name='EMA 12', line=dict(color='#1f77b4')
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
            fig.add_hline(y=50, line_dash="dot", line_color="gray", row=2, col=1)
        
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
            
            # MACD histogram
            if 'macd_hist_12_26' in data.columns:
                colors = ['#28a745' if x > 0 else '#dc3545' for x in data['macd_hist_12_26']]
                fig.add_trace(go.Bar(
                    x=data.index, y=data['macd_hist_12_26'],
                    name='MACD Hist', marker_color=colors, opacity=0.7
                ), row=3, col=1)
        
        # Hacim
        colors = ['#28a745' if close > open else '#dc3545' 
                 for close, open in zip(data['close'], data['open'])]
        fig.add_trace(go.Bar(
            x=data.index, y=data['volume'],
            name='Hacim', marker_color=colors, opacity=0.7
        ), row=4, col=1)
        
        fig.update_layout(
            height=800,
            template="plotly_white",
            showlegend=True,
            hovermode='x unified'
        )
        
        return fig
    
    @staticmethod
    def create_prediction_confidence_chart(predictions: List[Dict]) -> go.Figure:
        """Tahmin güven grafiği oluşturur"""
        symbols = [p['symbol'] for p in predictions]
        confidences = [p['confidence'] for p in predictions]
        directions = [p['prediction'] for p in predictions]
        
        colors = ['#28a745' if d == 'UP' else '#dc3545' for d in directions]
        
        fig = go.Figure(data=[
            go.Bar(
                x=symbols,
                y=confidences,
                marker_color=colors,
                text=[f"{c:.1%}" for c in confidences],
                textposition='auto',
            )
        ])
        
        fig.update_layout(
            title="Tahmin Güven Seviyeleri",
            xaxis_title="Hisse Senedi",
            yaxis_title="Güven Oranı",
            template="plotly_white",
            height=400,
            yaxis=dict(tickformat='.1%')
        )
        
        return fig
    
    @staticmethod
    def create_sector_distribution_chart(sector_data: Dict[str, int]) -> go.Figure:
        """Sektör dağılım grafiği oluşturur"""
        sectors = list(sector_data.keys())
        counts = list(sector_data.values())
        
        fig = go.Figure(data=[
            go.Pie(
                labels=sectors,
                values=counts,
                hole=0.3,
                marker_colors=px.colors.qualitative.Set3
            )
        ])
        
        fig.update_layout(
            title="Sektör Dağılımı",
            template="plotly_white",
            height=400
        )
        
        return fig


class RealTimeDataManager:
    """Gerçek zamanlı veri yöneticisi"""
    
    def __init__(self, api_base_url: str):
        self.api_base_url = api_base_url
        self.cache = {}
        self.last_update = {}
        self.update_interval = 60  # saniye
        
    def get_cached_data(self, key: str, max_age: int = 300) -> Optional[Dict]:
        """Önbellekten veri alır"""
        if key in self.cache:
            data, timestamp = self.cache[key]
            if (datetime.now() - timestamp).seconds < max_age:
                return data
        return None
    
    def set_cached_data(self, key: str, data: Dict):
        """Veriyi önbelleğe kaydeder"""
        self.cache[key] = (data, datetime.now())
    
    def get_prediction_with_cache(self, symbol: str, interval: str) -> Optional[Dict]:
        """Önbellekli tahmin alır"""
        cache_key = f"prediction_{symbol}_{interval}"
        cached_data = self.get_cached_data(cache_key, max_age=300)
        
        if cached_data:
            return cached_data
        
        try:
            response = requests.post(
                f"{self.api_base_url}/predict",
                json={"symbol": symbol, "interval": interval},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                self.set_cached_data(cache_key, data)
                return data
        except Exception as e:
            st.error(f"Tahmin hatası: {e}")
        
        return None
    
    def get_potential_stocks_with_cache(self, max_count: int = 20) -> Optional[Dict]:
        """Önbellekli potansiyel hisseler alır"""
        cache_key = f"potential_stocks_{max_count}"
        cached_data = self.get_cached_data(cache_key, max_age=600)  # 10 dakika
        
        if cached_data:
            return cached_data
        
        try:
            response = requests.get(
                f"{self.api_base_url}/stocks/potential",
                params={"max_count": max_count},
                timeout=30
            )
            if response.status_code == 200:
                data = response.json()
                self.set_cached_data(cache_key, data)
                return data
        except Exception as e:
            st.error(f"Potansiyel hisseler hatası: {e}")
        
        return None


class InteractiveWidgets:
    """İnteraktif widget'lar"""
    
    @staticmethod
    def create_time_range_selector() -> Tuple[datetime, datetime]:
        """Zaman aralığı seçici"""
        st.markdown("### 📅 Zaman Aralığı")
        
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input(
                "Başlangıç Tarihi",
                value=datetime.now() - timedelta(days=30),
                max_value=datetime.now()
            )
        
        with col2:
            end_date = st.date_input(
                "Bitiş Tarihi",
                value=datetime.now(),
                max_value=datetime.now()
            )
        
        return start_date, end_date
    
    @staticmethod
    def create_interval_selector() -> str:
        """Aralık seçici"""
        st.markdown("### ⏱️ Tahmin Aralığı")
        
        interval = st.selectbox(
            "Aralık Seçin:",
            ["5min", "15min", "30min"],
            index=1
        )
        
        return interval
    
    @staticmethod
    def create_symbol_selector(symbols: List[str], max_selection: int = 5) -> List[str]:
        """Hisse seçici"""
        st.markdown("### 📊 Hisse Seçimi")
        
        selected = st.multiselect(
            "Hisseleri Seçin:",
            symbols,
            default=symbols[:max_selection],
            max_selections=max_selection
        )
        
        return selected
    
    @staticmethod
    def create_filter_panel():
        """Filtre paneli"""
        st.markdown("### 🔍 Filtreler")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            min_score = st.slider("Minimum Skor", 0.0, 1.0, 0.5, 0.1)
        
        with col2:
            sector_filter = st.selectbox(
                "Sektör Filtresi",
                ["Tümü", "Bankacılık", "Holding", "Endüstriyel", "Savunma", "Teknoloji"]
            )
        
        with col3:
            potential_level = st.selectbox(
                "Potansiyel Seviyesi",
                ["Tümü", "YÜKSEK", "ORTA", "DÜŞÜK"]
            )
        
        return {
            "min_score": min_score,
            "sector": sector_filter,
            "potential_level": potential_level
        }


class NotificationSystem:
    """Bildirim sistemi"""
    
    @staticmethod
    def show_success(message: str):
        """Başarı bildirimi"""
        st.success(f"✅ {message}")
    
    @staticmethod
    def show_error(message: str):
        """Hata bildirimi"""
        st.error(f"❌ {message}")
    
    @staticmethod
    def show_warning(message: str):
        """Uyarı bildirimi"""
        st.warning(f"⚠️ {message}")
    
    @staticmethod
    def show_info(message: str):
        """Bilgi bildirimi"""
        st.info(f"ℹ️ {message}")
    
    @staticmethod
    def show_loading(message: str = "Yükleniyor..."):
        """Yükleme göstergesi"""
        with st.spinner(f"🔄 {message}"):
            return True


class PerformanceMetrics:
    """Performans metrikleri"""
    
    @staticmethod
    def calculate_prediction_accuracy(predictions: List[Dict]) -> Dict[str, float]:
        """Tahmin doğruluğunu hesaplar"""
        if not predictions:
            return {}
        
        total = len(predictions)
        up_predictions = sum(1 for p in predictions if p['prediction'] == 'UP')
        down_predictions = total - up_predictions
        
        avg_confidence = sum(p['confidence'] for p in predictions) / total
        
        return {
            'total_predictions': total,
            'up_predictions': up_predictions,
            'down_predictions': down_predictions,
            'up_percentage': up_predictions / total,
            'down_percentage': down_predictions / total,
            'avg_confidence': avg_confidence
        }
    
    @staticmethod
    def display_performance_dashboard(metrics: Dict[str, float]):
        """Performans dashboard'u gösterir"""
        st.markdown("### 📊 Performans Metrikleri")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Toplam Tahmin", metrics.get('total_predictions', 0))
        
        with col2:
            st.metric("Yükseliş Tahmini", f"{metrics.get('up_percentage', 0):.1%}")
        
        with col3:
            st.metric("Düşüş Tahmini", f"{metrics.get('down_percentage', 0):.1%}")
        
        with col4:
            st.metric("Ortalama Güven", f"{metrics.get('avg_confidence', 0):.1%}")


class DataExporter:
    """Veri dışa aktarma"""
    
    @staticmethod
    def export_to_csv(data: pd.DataFrame, filename: str = "data.csv"):
        """CSV olarak dışa aktar"""
        csv = data.to_csv(index=False)
        st.download_button(
            label="📥 CSV İndir",
            data=csv,
            file_name=filename,
            mime="text/csv"
        )
    
    @staticmethod
    def export_to_excel(data: pd.DataFrame, filename: str = "data.xlsx"):
        """Excel olarak dışa aktar"""
        try:
            import io
            buffer = io.BytesIO()
            
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                data.to_excel(writer, index=False, sheet_name='Data')
            
            buffer.seek(0)
            
            st.download_button(
                label="📥 Excel İndir",
                data=buffer.getvalue(),
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        except ImportError:
            st.error("Excel dışa aktarma için openpyxl gerekli")


# Test fonksiyonu
if __name__ == "__main__":
    # Test verisi
    dates = pd.date_range('2024-01-01', periods=100, freq='1min')
    test_data = pd.DataFrame({
        'open': np.random.randn(100).cumsum() + 100,
        'high': np.random.randn(100).cumsum() + 102,
        'low': np.random.randn(100).cumsum() + 98,
        'close': np.random.randn(100).cumsum() + 100,
        'volume': np.random.randint(1000, 10000, 100)
    }, index=dates)
    
    # Grafik testi
    chart_components = AdvancedChartComponents()
    fig = chart_components.create_candlestick_chart(test_data)
    print("Grafik bileşenleri test edildi") 