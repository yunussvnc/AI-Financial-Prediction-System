"""
Gelişmiş teknik gösterge hesaplama modülü
"""
import pandas as pd
import numpy as np
import pandas_ta as ta
from typing import Dict, List, Optional, Tuple
from loguru import logger
import math


class AdvancedTechnicalIndicators:
    """Gelişmiş teknik gösterge hesaplama sınıfı"""
    
    def __init__(self):
        self.indicators = {}
        self.support_resistance_levels = {}
    
    def calculate_all_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Tüm gelişmiş teknik göstergeleri hesaplar
        
        Args:
            df: OHLCV verisi içeren DataFrame
        
        Returns:
            DataFrame: Gelişmiş teknik göstergeler eklenmiş DataFrame
        """
        try:
            # Veri kopyası oluştur
            result_df = df.copy()
            
            # OHLCV sütunlarını kontrol et
            required_columns = ['open', 'high', 'low', 'close', 'volume']
            for col in required_columns:
                if col not in result_df.columns:
                    logger.error(f"Gerekli sütun bulunamadı: {col}")
                    return df
            
            # Temel göstergeler
            result_df = self._calculate_moving_averages(result_df)
            result_df = self._calculate_momentum_indicators(result_df)
            result_df = self._calculate_volatility_indicators(result_df)
            result_df = self._calculate_volume_indicators(result_df)
            result_df = self._calculate_trend_indicators(result_df)
            result_df = self._calculate_price_changes(result_df)
            
            # Gelişmiş göstergeler
            result_df = self._calculate_fibonacci_levels(result_df)
            result_df = self._calculate_support_resistance(result_df)
            result_df = self._calculate_elliott_wave_indicators(result_df)
            result_df = self._calculate_advanced_momentum(result_df)
            result_df = self._calculate_market_structure(result_df)
            result_df = self._calculate_volatility_analysis(result_df)
            result_df = self._calculate_volume_analysis(result_df)
            result_df = self._calculate_price_patterns(result_df)
            
            # NaN değerleri temizle
            result_df = result_df.dropna()
            
            logger.info(f"Gelişmiş teknik göstergeler hesaplandı. Toplam {len(result_df.columns)} sütun")
            return result_df
            
        except Exception as e:
            logger.error(f"Gelişmiş teknik gösterge hesaplama hatası: {e}")
            return df
    
    def _calculate_moving_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gelişmiş hareketli ortalamaları hesaplar"""
        try:
            # Simple Moving Averages
            df['sma_5'] = df['close'].rolling(window=5).mean()
            df['sma_10'] = df['close'].rolling(window=10).mean()
            df['sma_20'] = df['close'].rolling(window=20).mean()
            df['sma_50'] = df['close'].rolling(window=50).mean()
            df['sma_100'] = df['close'].rolling(window=100).mean()
            df['sma_200'] = df['close'].rolling(window=200).mean()
            
            # Exponential Moving Averages
            df['ema_12'] = df['close'].ewm(span=12).mean()
            df['ema_26'] = df['close'].ewm(span=26).mean()
            df['ema_50'] = df['close'].ewm(span=50).mean()
            df['ema_200'] = df['close'].ewm(span=200).mean()
            
            # Weighted Moving Average
            df['wma_20'] = df['close'].rolling(window=20).apply(
                lambda x: np.average(x, weights=np.arange(1, len(x) + 1))
            )
            
            # Hull Moving Average (HMA)
            df['hma_20'] = self._calculate_hull_ma(df['close'], 20)
            
            # Triple Exponential Moving Average (TEMA)
            df['tema_20'] = self._calculate_tema(df['close'], 20)
            
            # Moving Average Convergence Divergence (MACD) with multiple timeframes
            macd_12_26 = ta.macd(df['close'], fast=12, slow=26, signal=9)
            if macd_12_26 is not None and not macd_12_26.empty:
                df['macd_12_26'] = macd_12_26.iloc[:, 0]
                df['macd_signal_12_26'] = macd_12_26.iloc[:, 1]
                df['macd_hist_12_26'] = macd_12_26.iloc[:, 2]
            
            macd_8_21 = ta.macd(df['close'], fast=8, slow=21, signal=5)
            if macd_8_21 is not None and not macd_8_21.empty:
                df['macd_8_21'] = macd_8_21.iloc[:, 0]
                df['macd_signal_8_21'] = macd_8_21.iloc[:, 1]
                df['macd_hist_8_21'] = macd_8_21.iloc[:, 2]
            
            logger.debug("Gelişmiş hareketli ortalamalar hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Hareketli ortalama hesaplama hatası: {e}")
            return df
    
    def _calculate_hull_ma(self, prices: pd.Series, period: int) -> pd.Series:
        """Hull Moving Average hesaplar"""
        try:
            wma1 = prices.rolling(window=period//2).apply(
                lambda x: np.average(x, weights=np.arange(1, len(x) + 1)))
            wma2 = prices.rolling(window=period).apply(
                lambda x: np.average(x, weights=np.arange(1, len(x) + 1)))
            raw_hma = 2 * wma1 - wma2
            hma = raw_hma.rolling(window=int(math.sqrt(period))).apply(
                lambda x: np.average(x, weights=np.arange(1, len(x) + 1)))
            return hma
        except Exception:
            return prices
    
    def _calculate_tema(self, prices: pd.Series, period: int) -> pd.Series:
        """Triple Exponential Moving Average hesaplar"""
        try:
            ema1 = prices.ewm(span=period).mean()
            ema2 = ema1.ewm(span=period).mean()
            ema3 = ema2.ewm(span=period).mean()
            tema = 3 * ema1 - 3 * ema2 + ema3
            return tema
        except Exception:
            return prices
    
    def _calculate_momentum_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gelişmiş momentum göstergelerini hesaplar"""
        try:
            # RSI with multiple timeframes
            df['rsi_14'] = ta.rsi(df['close'], length=14)
            df['rsi_21'] = ta.rsi(df['close'], length=21)
            df['rsi_50'] = ta.rsi(df['close'], length=50)
            
            # Stochastic with multiple timeframes
            stoch_14 = ta.stoch(df['high'], df['low'], df['close'], k=14, d=3)
            if stoch_14 is not None and not stoch_14.empty:
                df['stoch_k_14'] = stoch_14.iloc[:, 0]
                df['stoch_d_14'] = stoch_14.iloc[:, 1]
            
            stoch_21 = ta.stoch(df['high'], df['low'], df['close'], k=21, d=3)
            if stoch_21 is not None and not stoch_21.empty:
                df['stoch_k_21'] = stoch_21.iloc[:, 0]
                df['stoch_d_21'] = stoch_21.iloc[:, 1]
            
            # Williams %R
            df['williams_r'] = ta.willr(df['high'], df['low'], df['close'])
            
            # CCI (Commodity Channel Index)
            df['cci'] = ta.cci(df['high'], df['low'], df['close'])
            
            # ROC (Rate of Change)
            df['roc_10'] = ta.roc(df['close'], length=10)
            df['roc_20'] = ta.roc(df['close'], length=20)
            
            # Momentum
            df['momentum'] = ta.mom(df['close'], length=10)
            
            # Ultimate Oscillator
            df['ult_osc'] = ta.uo(df['high'], df['low'], df['close'])
            
            # Stochastic RSI
            df['stoch_rsi'] = self._calculate_stoch_rsi(df['close'])
            
            # Awesome Oscillator
            df['ao'] = self._calculate_awesome_oscillator(df['high'], df['low'])
            
            logger.debug("Gelişmiş momentum göstergeleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Momentum gösterge hesaplama hatası: {e}")
            return df
    
    def _calculate_stoch_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Stochastic RSI hesaplar"""
        try:
            rsi = ta.rsi(prices, length=period)
            stoch_rsi = (rsi - rsi.rolling(period).min()) / (rsi.rolling(period).max() - rsi.rolling(period).min())
            return stoch_rsi
        except:
            return prices
    
    def _calculate_awesome_oscillator(self, high: pd.Series, low: pd.Series) -> pd.Series:
        """Awesome Oscillator hesaplar"""
        try:
            median_price = (high + low) / 2
            ao = median_price.rolling(window=5).mean() - median_price.rolling(window=34).mean()
            return ao
        except:
            return high
    
    def _calculate_volatility_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gelişmiş volatilite göstergelerini hesaplar"""
        try:
            # ATR (Average True Range)
            df['atr_14'] = ta.atr(df['high'], df['low'], df['close'], length=14)
            df['atr_21'] = ta.atr(df['high'], df['low'], df['close'], length=21)
            
            # Bollinger Bands with multiple timeframes
            bb_20 = ta.bbands(df['close'], length=20, std=2)
            if bb_20 is not None and not bb_20.empty:
                df['bb_upper_20'] = bb_20.iloc[:, 0]
                df['bb_middle_20'] = bb_20.iloc[:, 1]
                df['bb_lower_20'] = bb_20.iloc[:, 2]
            
            bb_50 = ta.bbands(df['close'], length=50, std=2)
            if bb_50 is not None and not bb_50.empty:
                df['bb_upper_50'] = bb_50.iloc[:, 0]
                df['bb_middle_50'] = bb_50.iloc[:, 1]
                df['bb_lower_50'] = bb_50.iloc[:, 2]
            
            # Bollinger Band genişliği ve pozisyonu
            df['bb_width_20'] = (df['bb_upper_20'] - df['bb_lower_20']) / df['bb_middle_20']
            df['bb_position_20'] = (df['close'] - df['bb_lower_20']) / (df['bb_upper_20'] - df['bb_lower_20'])
            
            # Keltner Channels
            df['keltner_upper'], df['keltner_middle'], df['keltner_lower'] = self._calculate_keltner_channels(
                df['high'], df['low'], df['close'])
            
            # Chaikin Volatility
            df['chaikin_volatility'] = self._calculate_chaikin_volatility(df['high'], df['low'], df['close'])
            
            logger.debug("Gelişmiş volatilite göstergeleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Volatilite gösterge hesaplama hatası: {e}")
            return df
    
    def _calculate_keltner_channels(self, high: pd.Series, low: pd.Series, close: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Keltner Channels hesaplar"""
        try:
            typical_price = (high + low + close) / 3
            atr = ta.atr(high, low, close, length=20)
            
            upper = typical_price + (2 * atr)
            middle = typical_price
            lower = typical_price - (2 * atr)
            
            return upper, middle, lower
        except:
            return close, close, close
    
    def _calculate_chaikin_volatility(self, high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
        """Chaikin Volatility hesaplar"""
        try:
            hl_range = high - low
            chaikin_vol = hl_range.rolling(window=10).mean() / hl_range.rolling(window=10).mean().rolling(window=10).mean()
            return chaikin_vol
        except:
            return high - low 

    def _calculate_volume_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gelişmiş hacim göstergelerini hesaplar"""
        try:
            # OBV (On Balance Volume)
            df['obv'] = ta.obv(df['close'], df['volume'])
            
            # Volume SMA with multiple timeframes
            df['volume_sma_20'] = df['volume'].rolling(window=20).mean()
            df['volume_sma_50'] = df['volume'].rolling(window=50).mean()
            
            # Volume Rate of Change
            df['volume_roc_10'] = ta.roc(df['volume'], length=10)
            df['volume_roc_20'] = ta.roc(df['volume'], length=20)
            
            # Volume Price Trend
            df['vpt'] = ta.ad(df['high'], df['low'], df['close'], df['volume'])
            
            # Money Flow Index
            df['mfi'] = ta.mfi(df['high'], df['low'], df['close'], df['volume'])
            
            # Volume Weighted Average Price (VWAP)
            df['vwap'] = self._calculate_vwap(df['high'], df['low'], df['close'], df['volume'])
            
            # Accumulation/Distribution Line
            df['ad_line'] = ta.adosc(df['high'], df['low'], df['close'], df['volume'])
            
            # Chaikin Money Flow
            df['cmf'] = self._calculate_chaikin_money_flow(df['high'], df['low'], df['close'], df['volume'])
            
            # Volume Profile
            df['volume_profile'] = self._calculate_volume_profile(df['close'], df['volume'])
            
            logger.debug("Gelişmiş hacim göstergeleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Hacim gösterge hesaplama hatası: {e}")
            return df
    
    def _calculate_vwap(self, high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
        """Volume Weighted Average Price hesaplar"""
        try:
            typical_price = (high + low + close) / 3
            vwap = (typical_price * volume).cumsum() / volume.cumsum()
            return vwap
        except:
            return close
    
    def _calculate_chaikin_money_flow(self, high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
        """Chaikin Money Flow hesaplar"""
        try:
            mfm = ((close - low) - (high - close)) / (high - low)
            mfm = mfm.replace([np.inf, -np.inf], 0)
            mfv = mfm * volume
            cmf = mfv.rolling(window=20).sum() / volume.rolling(window=20).sum()
            return cmf
        except:
            return close
    
    def _calculate_volume_profile(self, close: pd.Series, volume: pd.Series) -> pd.Series:
        """Volume Profile hesaplar"""
        try:
            # Basit volume profile - gerçek uygulamada daha karmaşık olabilir
            volume_profile = volume.rolling(window=20).mean() / close.rolling(window=20).mean()
            return volume_profile
        except:
            return volume
    
    def _calculate_trend_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gelişmiş trend göstergelerini hesaplar"""
        try:
            # MACD with multiple timeframes
            df['macd_12_26'], df['macd_signal_12_26'], df['macd_hist_12_26'] = ta.macd(
                df['close'], fast=12, slow=26, signal=9)
            df['macd_8_21'], df['macd_signal_8_21'], df['macd_hist_8_21'] = ta.macd(
                df['close'], fast=8, slow=21, signal=5)
            
            # ADX (Average Directional Index) with multiple timeframes
            adx_result = ta.adx(df['high'], df['low'], df['close'], length=14)
            if isinstance(adx_result, pd.DataFrame):
                df['adx_14'] = adx_result.iloc[:, 0] if not adx_result.empty else 0
            else:
                df['adx_14'] = adx_result
                
            adx_result_21 = ta.adx(df['high'], df['low'], df['close'], length=21)
            if isinstance(adx_result_21, pd.DataFrame):
                df['adx_21'] = adx_result_21.iloc[:, 0] if not adx_result_21.empty else 0
            else:
                df['adx_21'] = adx_result_21
                
            # DirectionalMovement Index göstergeleri
            try:
                df['plus_di_14'] = ta.pdi(df['high'], df['low'], df['close'], length=14)
                df['minus_di_14'] = ta.mdi(df['high'], df['low'], df['close'], length=14)
            except:
                # Alternatif hesaplama
                tr = ta.true_range(df['high'], df['low'], df['close'])
                atr_14 = tr.rolling(window=14).mean()
                
                plus_dm = ((df['high'] - df['high'].shift(1)).clip(lower=0)).where(
                    (df['high'] - df['high'].shift(1)) > (df['low'].shift(1) - df['low']), 0)
                minus_dm = ((df['low'].shift(1) - df['low']).clip(lower=0)).where(
                    (df['low'].shift(1) - df['low']) > (df['high'] - df['high'].shift(1)), 0)
                
                plus_dm_14 = plus_dm.rolling(window=14).mean()
                minus_dm_14 = minus_dm.rolling(window=14).mean()
                
                df['plus_di_14'] = 100 * (plus_dm_14 / atr_14)
                df['minus_di_14'] = 100 * (minus_dm_14 / atr_14)
            
            # Parabolic SAR
            df['sar'] = ta.sar(df['high'], df['low'])
            
            # Ichimoku Cloud
            df['ichimoku_a'] = (df['high'] + df['low']) / 2
            df['ichimoku_b'] = (df['high'].rolling(window=26).max() + df['low'].rolling(window=26).min()) / 2
            df['ichimoku_c'] = df['close'].shift(-26)
            df['ichimoku_d'] = (df['ichimoku_a'] + df['ichimoku_b']) / 2
            df['ichimoku_e'] = (df['high'].rolling(window=52).max() + df['low'].rolling(window=52).min()) / 2
            
            # Supertrend
            df['supertrend'] = self._calculate_supertrend(df['high'], df['low'], df['close'])
            
            # Aroon Oscillator
            df['aroon_up'], df['aroon_down'] = ta.aroon(df['high'], df['low'])
            df['aroon_osc'] = df['aroon_up'] - df['aroon_down']
            
            # Commodity Channel Index (CCI)
            df['cci_14'] = ta.cci(df['high'], df['low'], df['close'], length=14)
            df['cci_20'] = ta.cci(df['high'], df['low'], df['close'], length=20)
            
            logger.debug("Gelişmiş trend göstergeleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Trend gösterge hesaplama hatası: {e}")
            return df
    
    def _calculate_supertrend(self, high: pd.Series, low: pd.Series, close: pd.Series, period: int = 10, multiplier: float = 3.0) -> pd.Series:
        """Supertrend hesaplar"""
        try:
            atr = ta.atr(high, low, close, length=period)
            
            # Basic Upper and Lower Bands
            basic_upper = (high + low) / 2 + (multiplier * atr)
            basic_lower = (high + low) / 2 - (multiplier * atr)
            
            # Final Upper and Lower Bands
            final_upper = basic_upper.copy()
            final_lower = basic_lower.copy()
            
            for i in range(1, len(close)):
                if basic_upper[i] < final_upper[i-1] or close[i-1] > final_upper[i-1]:
                    final_upper[i] = basic_upper[i]
                else:
                    final_upper[i] = final_upper[i-1]
                
                if basic_lower[i] > final_lower[i-1] or close[i-1] < final_lower[i-1]:
                    final_lower[i] = basic_lower[i]
                else:
                    final_lower[i] = final_lower[i-1]
            
            # Supertrend
            supertrend = pd.Series(index=close.index, dtype=float)
            for i in range(len(close)):
                if close[i] > final_upper[i]:
                    supertrend[i] = 1  # Uptrend
                elif close[i] < final_lower[i]:
                    supertrend[i] = -1  # Downtrend
                else:
                    supertrend[i] = supertrend[i-1] if i > 0 else 0
            
            return supertrend
            
        except:
            return pd.Series(0, index=close.index)
    
    def _calculate_price_changes(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gelişmiş fiyat değişimlerini hesaplar"""
        try:
            # Fiyat değişim oranları
            df['price_change_1m'] = df['close'].pct_change(1)
            df['price_change_5m'] = df['close'].pct_change(5)
            df['price_change_15m'] = df['close'].pct_change(15)
            df['price_change_30m'] = df['close'].pct_change(30)
            df['price_change_1h'] = df['close'].pct_change(60)
            
            # Hacim değişimi
            df['volume_change'] = df['volume'].pct_change(1)
            df['volume_change_5m'] = df['volume'].pct_change(5)
            
            # Volatilite hesaplama
            df['volatility_20'] = df['price_change_1m'].rolling(window=20).std()
            df['volatility_50'] = df['price_change_1m'].rolling(window=50).std()
            
            # Yüksek/Düşük oranları
            df['high_low_ratio'] = df['high'] / df['low']
            df['open_close_ratio'] = df['open'] / df['close']
            
            # Price Range
            df['price_range'] = (df['high'] - df['low']) / df['close']
            df['price_range_avg'] = df['price_range'].rolling(window=20).mean()
            
            # Gap Analysis
            df['gap_up'] = (df['open'] > df['close'].shift(1)).astype(int)
            df['gap_down'] = (df['open'] < df['close'].shift(1)).astype(int)
            
            # Price Momentum
            df['price_momentum'] = df['close'] - df['close'].shift(5)
            df['price_momentum_ratio'] = df['price_momentum'] / df['close'].shift(5)
            
            logger.debug("Gelişmiş fiyat değişimleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Fiyat değişimi hesaplama hatası: {e}")
            return df
    
    def _calculate_fibonacci_levels(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fibonacci retracement seviyelerini hesaplar"""
        try:
            # Son 100 periyot için swing high/low bul
            lookback = min(100, len(df))
            recent_data = df.tail(lookback)
            
            swing_high = recent_data['high'].max()
            swing_low = recent_data['low'].min()
            price_range = swing_high - swing_low
            
            # Fibonacci seviyeleri
            fib_levels = [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1]
            
            for level in fib_levels:
                if level == 0:
                    df[f'fib_{int(level*1000)}'] = swing_low
                elif level == 1:
                    df[f'fib_{int(level*1000)}'] = swing_high
                else:
                    fib_price = swing_low + (price_range * level)
                    df[f'fib_{int(level*1000)}'] = fib_price
            
            # Fibonacci pozisyonu
            current_price = df['close'].iloc[-1]
            if price_range > 0:
                fib_position = (current_price - swing_low) / price_range
                df['fib_position'] = fib_position
            else:
                df['fib_position'] = 0.5
            
            logger.debug("Fibonacci seviyeleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Fibonacci hesaplama hatası: {e}")
            return df
    
    def _calculate_support_resistance(self, df: pd.DataFrame) -> pd.DataFrame:
        """Destek ve direnç seviyelerini hesaplar"""
        try:
            # Pivot Points
            df['pivot'] = (df['high'] + df['low'] + df['close']) / 3
            df['r1'] = 2 * df['pivot'] - df['low']
            df['s1'] = 2 * df['pivot'] - df['high']
            df['r2'] = df['pivot'] + (df['high'] - df['low'])
            df['s2'] = df['pivot'] - (df['high'] - df['low'])
            
            # Dynamic Support/Resistance
            df['dynamic_resistance'] = df['high'].rolling(window=20).max()
            df['dynamic_support'] = df['low'].rolling(window=20).min()
            
            # Support/Resistance Strength
            df['resistance_strength'] = self._calculate_level_strength(df['high'], df['close'], 'resistance')
            df['support_strength'] = self._calculate_level_strength(df['low'], df['close'], 'support')
            
            logger.debug("Destek/Direnç seviyeleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Destek/Direnç hesaplama hatası: {e}")
            return df
    
    def _calculate_level_strength(self, level_series: pd.Series, price_series: pd.Series, level_type: str) -> pd.Series:
        """Seviye gücünü hesaplar"""
        try:
            strength = pd.Series(0.0, index=level_series.index)
            
            for i in range(20, len(level_series)):
                if level_type == 'resistance':
                    touches = (level_series.iloc[i-20:i] >= level_series.iloc[i] * 0.99).sum()
                else:  # support
                    touches = (level_series.iloc[i-20:i] <= level_series.iloc[i] * 1.01).sum()
                
                strength.iloc[i] = touches / 20
            
            return strength
            
        except:
            return pd.Series(0.0, index=level_series.index)
    
    def _calculate_elliott_wave_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Elliott Wave göstergelerini hesaplar"""
        try:
            # Basit Elliott Wave analizi
            df['elliott_wave_count'] = self._simple_elliott_wave_count(df['close'])
            df['elliott_wave_position'] = self._elliott_wave_position(df['close'])
            
            # Wave retracement levels
            df['wave_retracement_38'] = df['close'] * 0.618
            df['wave_retracement_50'] = df['close'] * 0.5
            df['wave_retracement_61'] = df['close'] * 0.382
            
            logger.debug("Elliott Wave göstergeleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Elliott Wave hesaplama hatası: {e}")
            return df
    
    def _simple_elliott_wave_count(self, prices: pd.Series) -> pd.Series:
        """Basit Elliott Wave sayımı"""
        try:
            # Basit implementasyon - gerçek uygulamada daha karmaşık olabilir
            wave_count = pd.Series(0, index=prices.index)
            
            for i in range(20, len(prices)):
                recent_prices = prices.iloc[i-20:i+1]
                peaks = self._find_peaks(recent_prices)
                wave_count.iloc[i] = len(peaks)
            
            return wave_count
            
        except:
            return pd.Series(0, index=prices.index)
    
    def _find_peaks(self, series: pd.Series) -> List[int]:
        """Serideki tepe noktalarını bulur"""
        peaks = []
        for i in range(1, len(series) - 1):
            if series.iloc[i] > series.iloc[i-1] and series.iloc[i] > series.iloc[i+1]:
                peaks.append(i)
        return peaks
    
    def _elliott_wave_position(self, prices: pd.Series) -> pd.Series:
        """Elliott Wave pozisyonunu hesaplar"""
        try:
            position = pd.Series(0, index=prices.index)
            
            for i in range(20, len(prices)):
                recent_prices = prices.iloc[i-20:i+1]
                if len(recent_prices) >= 5:
                    # Basit wave pozisyonu
                    if recent_prices.iloc[-1] > recent_prices.iloc[-2]:
                        position.iloc[i] = 1  # Impulse wave
                    else:
                        position.iloc[i] = -1  # Correction wave
            
            return position
            
        except:
            return pd.Series(0, index=prices.index)
    
    def _calculate_advanced_momentum(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gelişmiş momentum göstergelerini hesaplar"""
        try:
            # Rate of Change with multiple timeframes
            df['roc_5'] = ta.roc(df['close'], length=5)
            df['roc_10'] = ta.roc(df['close'], length=10)
            df['roc_20'] = ta.roc(df['close'], length=20)
            
            # Momentum Divergence
            df['momentum_divergence'] = self._calculate_momentum_divergence(df['close'], df['rsi_14'])
            
            # Price Rate of Change
            df['price_roc'] = df['close'].pct_change(10)
            
            # Momentum Strength
            df['momentum_strength'] = self._calculate_momentum_strength(df['close'])
            
            logger.debug("Gelişmiş momentum göstergeleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Gelişmiş momentum hesaplama hatası: {e}")
            return df
    
    def _calculate_momentum_divergence(self, prices: pd.Series, indicator: pd.Series) -> pd.Series:
        """Momentum divergence hesaplar"""
        try:
            divergence = pd.Series(0, index=prices.index)
            
            for i in range(20, len(prices)):
                price_trend = prices.iloc[i] - prices.iloc[i-10]
                indicator_trend = indicator.iloc[i] - indicator.iloc[i-10]
                
                if price_trend > 0 and indicator_trend < 0:
                    divergence.iloc[i] = -1  # Bearish divergence
                elif price_trend < 0 and indicator_trend > 0:
                    divergence.iloc[i] = 1   # Bullish divergence
            
            return divergence
            
        except:
            return pd.Series(0, index=prices.index)
    
    def _calculate_momentum_strength(self, prices: pd.Series) -> pd.Series:
        """Momentum gücünü hesaplar"""
        try:
            momentum = prices.diff(5)
            momentum_ma = momentum.rolling(window=10).mean()
            momentum_strength = momentum / momentum_ma
            return momentum_strength
            
        except:
            return pd.Series(0, index=prices.index)
    
    def _calculate_market_structure(self, df: pd.DataFrame) -> pd.DataFrame:
        """Piyasa yapısı göstergelerini hesaplar"""
        try:
            # Higher Highs and Lower Lows
            df['higher_high'] = self._calculate_higher_highs(df['high'])
            df['lower_low'] = self._calculate_lower_lows(df['low'])
            
            # Market Structure
            df['market_structure'] = self._calculate_market_structure_type(df['high'], df['low'])
            
            # Trend Strength
            df['trend_strength'] = self._calculate_trend_strength(df['close'])
            
            logger.debug("Piyasa yapısı göstergeleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Piyasa yapısı hesaplama hatası: {e}")
            return df
    
    def _calculate_higher_highs(self, highs: pd.Series) -> pd.Series:
        """Higher highs hesaplar"""
        try:
            higher_highs = pd.Series(0, index=highs.index)
            
            for i in range(5, len(highs)):
                if highs.iloc[i] > highs.iloc[i-5:i].max():
                    higher_highs.iloc[i] = 1
            
            return higher_highs
            
        except:
            return pd.Series(0, index=highs.index)
    
    def _calculate_lower_lows(self, lows: pd.Series) -> pd.Series:
        """Lower lows hesaplar"""
        try:
            lower_lows = pd.Series(0, index=lows.index)
            
            for i in range(5, len(lows)):
                if lows.iloc[i] < lows.iloc[i-5:i].min():
                    lower_lows.iloc[i] = 1
            
            return lower_lows
            
        except:
            return pd.Series(0, index=lows.index)
    
    def _calculate_market_structure_type(self, highs: pd.Series, lows: pd.Series) -> pd.Series:
        """Piyasa yapısı tipini hesaplar"""
        try:
            structure = pd.Series(0, index=highs.index)
            
            for i in range(10, len(highs)):
                recent_highs = highs.iloc[i-10:i+1]
                recent_lows = lows.iloc[i-10:i+1]
                
                if recent_highs.iloc[-1] > recent_highs.iloc[:-1].max():
                    structure.iloc[i] = 1  # Uptrend
                elif recent_lows.iloc[-1] < recent_lows.iloc[:-1].min():
                    structure.iloc[i] = -1  # Downtrend
                else:
                    structure.iloc[i] = 0  # Sideways
            
            return structure
            
        except:
            return pd.Series(0, index=highs.index)
    
    def _calculate_trend_strength(self, prices: pd.Series) -> pd.Series:
        """Trend gücünü hesaplar"""
        try:
            # ADX benzeri trend gücü
            price_change = prices.diff()
            positive_change = price_change.where(price_change > 0, 0)
            negative_change = -price_change.where(price_change < 0, 0)
            
            pos_di = positive_change.rolling(window=14).mean()
            neg_di = negative_change.rolling(window=14).mean()
            
            trend_strength = abs(pos_di - neg_di) / (pos_di + neg_di)
            return trend_strength
            
        except:
            return pd.Series(0, index=prices.index)
    
    def _calculate_volatility_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gelişmiş volatilite analizi"""
        try:
            # Volatility Ratio
            df['volatility_ratio'] = df['atr_14'] / df['atr_14'].rolling(window=20).mean()
            
            # Volatility Breakout
            df['volatility_breakout'] = (df['atr_14'] > df['atr_14'].rolling(window=20).mean() * 1.5).astype(int)
            
            # Volatility Contraction
            df['volatility_contraction'] = (df['atr_14'] < df['atr_14'].rolling(window=20).mean() * 0.5).astype(int)
            
            # Volatility Trend
            df['volatility_trend'] = df['atr_14'].pct_change(5)
            
            logger.debug("Gelişmiş volatilite analizi hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Volatilite analizi hatası: {e}")
            return df
    
    def _calculate_volume_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gelişmiş hacim analizi"""
        try:
            # Volume Trend
            df['volume_trend'] = df['volume'].pct_change(5)
            
            # Volume Breakout
            df['volume_breakout'] = (df['volume'] > df['volume'].rolling(window=20).mean() * 2).astype(int)
            
            # Volume Divergence
            df['volume_divergence'] = self._calculate_volume_divergence(df['close'], df['volume'])
            
            # Volume Profile
            df['volume_profile_ratio'] = df['volume'] / df['volume'].rolling(window=20).mean()
            
            logger.debug("Gelişmiş hacim analizi hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Hacim analizi hatası: {e}")
            return df
    
    def _calculate_volume_divergence(self, prices: pd.Series, volume: pd.Series) -> pd.Series:
        """Hacim divergence hesaplar"""
        try:
            divergence = pd.Series(0, index=prices.index)
            
            for i in range(10, len(prices)):
                price_change = prices.iloc[i] - prices.iloc[i-5]
                volume_change = volume.iloc[i] - volume.iloc[i-5]
                
                if price_change > 0 and volume_change < 0:
                    divergence.iloc[i] = -1  # Bearish volume divergence
                elif price_change < 0 and volume_change > 0:
                    divergence.iloc[i] = 1   # Bullish volume divergence
            
            return divergence
            
        except:
            return pd.Series(0, index=prices.index)
    
    def _calculate_price_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fiyat desenlerini hesaplar"""
        try:
            # Doji Pattern
            df['doji'] = self._detect_doji(df['open'], df['high'], df['low'], df['close'])
            
            # Hammer Pattern
            df['hammer'] = self._detect_hammer(df['open'], df['high'], df['low'], df['close'])
            
            # Engulfing Pattern
            df['bullish_engulfing'] = self._detect_bullish_engulfing(df['open'], df['high'], df['low'], df['close'])
            df['bearish_engulfing'] = self._detect_bearish_engulfing(df['open'], df['high'], df['low'], df['close'])
            
            # Pattern Strength
            df['pattern_strength'] = df['doji'] + df['hammer'] + df['bullish_engulfing'] + df['bearish_engulfing']
            
            logger.debug("Fiyat desenleri hesaplandı")
            return df
            
        except Exception as e:
            logger.error(f"Fiyat deseni hesaplama hatası: {e}")
            return df
    
    def _detect_doji(self, open_price: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
        """Doji desenini tespit eder"""
        try:
            body_size = abs(close - open_price)
            total_range = high - low
            doji = ((body_size / total_range) < 0.1) & (total_range > 0)
            return doji.astype(int)
        except:
            return pd.Series(0, index=open_price.index)
    
    def _detect_hammer(self, open_price: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
        """Hammer desenini tespit eder"""
        try:
            body_size = abs(close - open_price)
            lower_shadow = min(open_price, close) - low
            upper_shadow = high - max(open_price, close)
            
            hammer = (lower_shadow > 2 * body_size) & (upper_shadow < body_size)
            return hammer.astype(int)
        except:
            return pd.Series(0, index=open_price.index)
    
    def _detect_bullish_engulfing(self, open_price: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
        """Bullish engulfing desenini tespit eder"""
        try:
            bullish_engulfing = pd.Series(0, index=open_price.index)
            
            for i in range(1, len(open_price)):
                prev_open = open_price.iloc[i-1]
                prev_close = close.iloc[i-1]
                curr_open = open_price.iloc[i]
                curr_close = close.iloc[i]
                
                if (prev_close < prev_open and  # Önceki mum bearish
                    curr_close > curr_open and   # Mevcut mum bullish
                    curr_open < prev_close and   # Mevcut açılış önceki kapanıştan düşük
                    curr_close > prev_open):     # Mevcut kapanış önceki açılıştan yüksek
                    bullish_engulfing.iloc[i] = 1
            
            return bullish_engulfing
        except:
            return pd.Series(0, index=open_price.index)
    
    def _detect_bearish_engulfing(self, open_price: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
        """Bearish engulfing desenini tespit eder"""
        try:
            bearish_engulfing = pd.Series(0, index=open_price.index)
            
            for i in range(1, len(open_price)):
                prev_open = open_price.iloc[i-1]
                prev_close = close.iloc[i-1]
                curr_open = open_price.iloc[i]
                curr_close = close.iloc[i]
                
                if (prev_close > prev_open and  # Önceki mum bullish
                    curr_close < curr_open and   # Mevcut mum bearish
                    curr_open > prev_close and   # Mevcut açılış önceki kapanıştan yüksek
                    curr_close < prev_open):     # Mevcut kapanış önceki açılıştan düşük
                    bearish_engulfing.iloc[i] = 1
            
            return bearish_engulfing
        except:
            return pd.Series(0, index=open_price.index)
    
    def get_feature_columns(self) -> List[str]:
        """Hesaplanan gelişmiş özellik sütunlarını döndürür"""
        return [
            # Moving Averages
            'sma_5', 'sma_10', 'sma_20', 'sma_50', 'sma_100', 'sma_200',
            'ema_12', 'ema_26', 'ema_50', 'ema_200', 'wma_20', 'hma_20', 'tema_20',
            'macd_12_26', 'macd_signal_12_26', 'macd_hist_12_26',
            'macd_8_21', 'macd_signal_8_21', 'macd_hist_8_21',
            
            # Momentum Indicators
            'rsi_14', 'rsi_21', 'rsi_50', 'stoch_k_14', 'stoch_d_14', 'stoch_k_21', 'stoch_d_21',
            'williams_r', 'cci', 'roc_10', 'roc_20', 'momentum', 'ult_osc', 'stoch_rsi', 'ao',
            
            # Volatility Indicators
            'atr_14', 'atr_21', 'bb_upper_20', 'bb_middle_20', 'bb_lower_20',
            'bb_upper_50', 'bb_middle_50', 'bb_lower_50', 'bb_width_20', 'bb_position_20',
            'keltner_upper', 'keltner_middle', 'keltner_lower',
            'donchian_upper', 'donchian_lower', 'donchian_middle',
            'hist_volatility', 'chaikin_vol',
            
            # Volume Indicators
            'obv', 'volume_sma_20', 'volume_sma_50', 'volume_roc_10', 'volume_roc_20',
            'vpt', 'mfi', 'vwap', 'ad_line', 'cmf', 'volume_profile',
            
            # Trend Indicators
            'adx_14', 'adx_21', 'plus_di_14', 'minus_di_14', 'sar',
            'ichimoku_a', 'ichimoku_b', 'ichimoku_c', 'ichimoku_d', 'ichimoku_e',
            'supertrend', 'aroon_up', 'aroon_down', 'aroon_osc', 'cci_14', 'cci_20',
            
            # Price Changes
            'price_change_1m', 'price_change_5m', 'price_change_15m', 'price_change_30m', 'price_change_1h',
            'volume_change', 'volume_change_5m', 'volatility_20', 'volatility_50',
            'high_low_ratio', 'open_close_ratio', 'price_range', 'price_range_avg',
            'gap_up', 'gap_down', 'price_momentum', 'price_momentum_ratio',
            
            # Advanced Indicators
            'fib_position', 'resistance_strength', 'support_strength',
            'elliott_wave_count', 'elliott_wave_position',
            'momentum_divergence', 'momentum_strength',
            'higher_high', 'lower_low', 'market_structure', 'trend_strength',
            'volatility_ratio', 'volatility_breakout', 'volatility_contraction', 'volatility_trend',
            'volume_trend', 'volume_breakout', 'volume_divergence', 'volume_profile_ratio',
            'doji', 'hammer', 'bullish_engulfing', 'bearish_engulfing', 'pattern_strength'
        ]


# Test fonksiyonu
if __name__ == "__main__":
    # Test verisi oluştur
    dates = pd.date_range('2024-01-01', periods=200, freq='1min')
    test_data = pd.DataFrame({
        'timestamp': dates,
        'open': np.random.randn(200).cumsum() + 100,
        'high': np.random.randn(200).cumsum() + 102,
        'low': np.random.randn(200).cumsum() + 98,
        'close': np.random.randn(200).cumsum() + 100,
        'volume': np.random.randint(1000, 10000, 200)
    })
    
    # Gelişmiş teknik göstergeleri hesapla
    indicators = AdvancedTechnicalIndicators()
    result = indicators.calculate_all_indicators(test_data)
    
    print(f"Orijinal sütunlar: {len(test_data.columns)}")
    print(f"Gelişmiş gösterge eklenmiş sütunlar: {len(result.columns)}")
    print(f"Gelişmiş özellik sütunları: {len(indicators.get_feature_columns())}")
    print(f"Yeni göstergeler: {len(result.columns) - len(test_data.columns)}")
    print(result.head()) 