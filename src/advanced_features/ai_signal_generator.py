"""
🤖 Gelişmiş AI Sinyal Üretme Sistemi
Machine Learning ve Deep Learning ile sinyal analizi
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import pickle
import os
from typing import Dict, List, Tuple, Optional
import logging

class AISignalGenerator:
    """AI destekli sinyal üretme sistemi"""
    
    def __init__(self, model_path: str = "models/"):
        self.model_path = model_path
        self.models = {}
        self.logger = self._setup_logger()
        self.feature_importance = {}
        
        # Model dizini yoksa oluştur
        os.makedirs(model_path, exist_ok=True)
        
    def _setup_logger(self):
        """Logger kurulumu"""
        logger = logging.getLogger('AISignalGenerator')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """ML için özellik mühendisliği"""
        try:
            features_df = df.copy()
            
            # Teknik göstergeler
            features_df['sma_5'] = df['close'].rolling(5).mean()
            features_df['sma_20'] = df['close'].rolling(20).mean()
            features_df['sma_50'] = df['close'].rolling(50).mean()
            
            # Momentum göstergeleri
            features_df['rsi_14'] = self._calculate_rsi(df['close'], 14)
            features_df['rsi_7'] = self._calculate_rsi(df['close'], 7)
            
            # Volatilite göstergeleri
            features_df['bb_upper'], features_df['bb_lower'] = self._calculate_bollinger_bands(df['close'])
            features_df['atr'] = self._calculate_atr(df)
            
            # Fiyat değişimleri
            for period in [1, 3, 5, 10]:
                features_df[f'price_change_{period}'] = df['close'].pct_change(period)
                features_df[f'volume_change_{period}'] = df['volume'].pct_change(period)
            
            # Fiyat pozisyonu göstergeleri
            features_df['price_position_sma20'] = df['close'] / features_df['sma_20']
            features_df['price_position_sma50'] = df['close'] / features_df['sma_50']
            
            # Hacim göstergeleri
            features_df['volume_sma'] = df['volume'].rolling(20).mean()
            features_df['volume_ratio'] = df['volume'] / features_df['volume_sma']
            
            # MACD
            ema_12 = df['close'].ewm(span=12).mean()
            ema_26 = df['close'].ewm(span=26).mean()
            features_df['macd'] = ema_12 - ema_26
            features_df['macd_signal'] = features_df['macd'].ewm(span=9).mean()
            features_df['macd_histogram'] = features_df['macd'] - features_df['macd_signal']
            
            # Candlestick patterns
            features_df['doji'] = self._detect_doji(df)
            features_df['hammer'] = self._detect_hammer(df)
            features_df['shooting_star'] = self._detect_shooting_star(df)
            
            # Zaman bazlı özellikler
            features_df['hour'] = pd.to_datetime(df.index).hour
            features_df['day_of_week'] = pd.to_datetime(df.index).dayofweek
            features_df['month'] = pd.to_datetime(df.index).month
            
            # NaN değerleri temizle
            features_df = features_df.dropna()
            
            self.logger.info(f"✅ {len(features_df.columns)} özellik hazırlandı")
            return features_df
            
        except Exception as e:
            self.logger.error(f"❌ Özellik hazırlama hatası: {e}")
            return df
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """RSI hesaplama"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def _calculate_bollinger_bands(self, prices: pd.Series, period: int = 20, std: int = 2):
        """Bollinger Bands hesaplama"""
        sma = prices.rolling(period).mean()
        std_dev = prices.rolling(period).std()
        upper_band = sma + (std_dev * std)
        lower_band = sma - (std_dev * std)
        return upper_band, lower_band
    
    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Average True Range hesaplama"""
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())
        
        true_range = np.maximum(high_low, np.maximum(high_close, low_close))
        return true_range.rolling(period).mean()
    
    def _detect_doji(self, df: pd.DataFrame, threshold: float = 0.1) -> pd.Series:
        """Doji pattern algılama"""
        body_size = np.abs(df['close'] - df['open'])
        range_size = df['high'] - df['low']
        return (body_size / range_size) < threshold
    
    def _detect_hammer(self, df: pd.DataFrame) -> pd.Series:
        """Hammer pattern algılama"""
        body_size = np.abs(df['close'] - df['open'])
        lower_shadow = np.minimum(df['open'], df['close']) - df['low']
        upper_shadow = df['high'] - np.maximum(df['open'], df['close'])
        
        return (lower_shadow > 2 * body_size) & (upper_shadow < body_size)
    
    def _detect_shooting_star(self, df: pd.DataFrame) -> pd.Series:
        """Shooting Star pattern algılama"""
        body_size = np.abs(df['close'] - df['open'])
        upper_shadow = df['high'] - np.maximum(df['open'], df['close'])
        lower_shadow = np.minimum(df['open'], df['close']) - df['low']
        
        return (upper_shadow > 2 * body_size) & (lower_shadow < body_size)
    
    def train_xgboost_model(self, df: pd.DataFrame, symbol: str, target_hours: int = 4):
        """XGBoost model eğitimi"""
        try:
            import xgboost as xgb
            from sklearn.model_selection import train_test_split
            from sklearn.metrics import accuracy_score, classification_report
            
            # Özellikler hazırla
            features_df = self.prepare_features(df)
            
            # Hedef değişken oluştur (gelecekteki fiyat hareketi)
            future_return = features_df['close'].shift(-target_hours) / features_df['close'] - 1
            
            # Sinyaller: 1 (Alım), 0 (Bekle), -1 (Satım)
            target = np.where(future_return > 0.02, 1,  # %2+ artış
                            np.where(future_return < -0.02, -1, 0))  # %2+ düşüş
            
            # Özellik seçimi (numeric sütunlar)
            feature_columns = features_df.select_dtypes(include=[np.number]).columns.tolist()
            feature_columns = [col for col in feature_columns if col not in ['close', 'open', 'high', 'low', 'volume']]
            
            X = features_df[feature_columns].iloc[:-target_hours]  # Hedef değişken kadar geri al
            y = target[:-target_hours]
            
            # NaN temizle
            mask = ~(np.isnan(X).any(axis=1) | np.isnan(y))
            X = X[mask]
            y = y[mask]
            
            if len(X) < 100:
                self.logger.warning(f"❌ Yetersiz veri: {len(X)} sample")
                return False
            
            # Train-test split
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Model eğitimi
            model = xgb.XGBClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42,
                eval_metric='logloss'
            )
            
            model.fit(X_train, y_train)
            
            # Model değerlendirme
            y_pred = model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            # Model kaydet
            model_file = os.path.join(self.model_path, f"{symbol}_xgboost.pkl")
            with open(model_file, 'wb') as f:
                pickle.dump({
                    'model': model,
                    'feature_columns': feature_columns,
                    'accuracy': accuracy,
                    'trained_date': datetime.now()
                }, f)
            
            self.models[symbol] = {
                'model': model,
                'feature_columns': feature_columns,
                'type': 'xgboost'
            }
            
            # Feature importance kaydet
            importance_dict = dict(zip(feature_columns, model.feature_importances_))
            self.feature_importance[symbol] = importance_dict
            
            self.logger.info(f"✅ {symbol} XGBoost model eğitildi - Accuracy: {accuracy:.3f}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ XGBoost eğitim hatası: {e}")
            return False
    
    def train_lstm_model(self, df: pd.DataFrame, symbol: str, sequence_length: int = 60):
        """LSTM model eğitimi"""
        try:
            import tensorflow as tf
            from tensorflow.keras.models import Sequential
            from tensorflow.keras.layers import LSTM, Dense, Dropout
            from sklearn.preprocessing import MinMaxScaler
            
            # Veri hazırlama
            features_df = self.prepare_features(df)
            
            # Sadece numeric sütunlar
            numeric_columns = features_df.select_dtypes(include=[np.number]).columns.tolist()
            data = features_df[numeric_columns].values
            
            # Normalizasyon
            scaler = MinMaxScaler()
            scaled_data = scaler.fit_transform(data)
            
            # LSTM için sequence oluştur
            X, y = [], []
            for i in range(sequence_length, len(scaled_data) - 1):
                X.append(scaled_data[i-sequence_length:i])
                
                # Hedef: sonraki periyottaki fiyat artış/azalış
                current_price = features_df['close'].iloc[i]
                next_price = features_df['close'].iloc[i + 1]
                price_change = (next_price - current_price) / current_price
                
                # Sınıflandırma: 0 (düşüş), 1 (artış)
                y.append(1 if price_change > 0 else 0)
            
            X, y = np.array(X), np.array(y)
            
            if len(X) < 100:
                self.logger.warning(f"❌ LSTM için yetersiz veri: {len(X)} sample")
                return False
            
            # Train-test split
            split_idx = int(0.8 * len(X))
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # LSTM modeli
            model = Sequential([
                LSTM(50, return_sequences=True, input_shape=(sequence_length, len(numeric_columns))),
                Dropout(0.2),
                LSTM(50, return_sequences=False),
                Dropout(0.2),
                Dense(25),
                Dense(1, activation='sigmoid')
            ])
            
            model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
            
            # Eğitim
            history = model.fit(
                X_train, y_train,
                batch_size=32,
                epochs=50,
                validation_data=(X_test, y_test),
                verbose=0
            )
            
            # Model kaydet
            model_dir = os.path.join(self.model_path, f"{symbol}_lstm")
            model.save(model_dir)
            
            # Scaler kaydet
            scaler_file = os.path.join(self.model_path, f"{symbol}_lstm_scaler.pkl")
            with open(scaler_file, 'wb') as f:
                pickle.dump({
                    'scaler': scaler,
                    'sequence_length': sequence_length,
                    'feature_columns': numeric_columns,
                    'trained_date': datetime.now()
                }, f)
            
            self.models[symbol] = {
                'model': model,
                'scaler': scaler,
                'sequence_length': sequence_length,
                'feature_columns': numeric_columns,
                'type': 'lstm'
            }
            
            # Accuracy hesapla
            y_pred = (model.predict(X_test) > 0.5).astype(int)
            accuracy = np.mean(y_pred.flatten() == y_test)
            
            self.logger.info(f"✅ {symbol} LSTM model eğitildi - Accuracy: {accuracy:.3f}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ LSTM eğitim hatası: {e}")
            return False
    
    def load_model(self, symbol: str) -> bool:
        """Kayıtlı modeli yükle"""
        try:
            # XGBoost model kontrol
            xgb_file = os.path.join(self.model_path, f"{symbol}_xgboost.pkl")
            if os.path.exists(xgb_file):
                with open(xgb_file, 'rb') as f:
                    model_data = pickle.load(f)
                
                self.models[symbol] = {
                    'model': model_data['model'],
                    'feature_columns': model_data['feature_columns'],
                    'type': 'xgboost'
                }
                
                self.logger.info(f"✅ {symbol} XGBoost model yüklendi")
                return True
            
            # LSTM model kontrol
            lstm_dir = os.path.join(self.model_path, f"{symbol}_lstm")
            scaler_file = os.path.join(self.model_path, f"{symbol}_lstm_scaler.pkl")
            
            if os.path.exists(lstm_dir) and os.path.exists(scaler_file):
                import tensorflow as tf
                
                model = tf.keras.models.load_model(lstm_dir)
                
                with open(scaler_file, 'rb') as f:
                    scaler_data = pickle.load(f)
                
                self.models[symbol] = {
                    'model': model,
                    'scaler': scaler_data['scaler'],
                    'sequence_length': scaler_data['sequence_length'],
                    'feature_columns': scaler_data['feature_columns'],
                    'type': 'lstm'
                }
                
                self.logger.info(f"✅ {symbol} LSTM model yüklendi")
                return True
            
            self.logger.warning(f"❌ {symbol} için model bulunamadı")
            return False
            
        except Exception as e:
            self.logger.error(f"❌ Model yükleme hatası: {e}")
            return False
    
    def predict_signal(self, df: pd.DataFrame, symbol: str) -> Dict:
        """AI ile sinyal tahmin et"""
        try:
            if symbol not in self.models:
                if not self.load_model(symbol):
                    return self._fallback_signal(df, symbol)
            
            model_info = self.models[symbol]
            model_type = model_info['type']
            
            if model_type == 'xgboost':
                return self._predict_xgboost(df, symbol, model_info)
            elif model_type == 'lstm':
                return self._predict_lstm(df, symbol, model_info)
            else:
                return self._fallback_signal(df, symbol)
                
        except Exception as e:
            self.logger.error(f"❌ AI tahmin hatası: {e}")
            return self._fallback_signal(df, symbol)
    
    def _predict_xgboost(self, df: pd.DataFrame, symbol: str, model_info: Dict) -> Dict:
        """XGBoost ile tahmin"""
        try:
            features_df = self.prepare_features(df)
            model = model_info['model']
            feature_columns = model_info['feature_columns']
            
            # Son veriyi al
            latest_features = features_df[feature_columns].iloc[-1:].values
            
            # Tahmin
            prediction = model.predict(latest_features)[0]
            probability = model.predict_proba(latest_features)[0]
            
            # Sinyal dönüştür
            if prediction == 1:
                action = "ALIM"
                confidence = int(probability[1] * 100)
            elif prediction == -1:
                action = "SATIM"  
                confidence = int(probability[0] * 100)
            else:
                action = "BEKLEMEDİ"
                confidence = int(max(probability) * 100)
            
            return {
                'symbol': symbol,
                'action': action,
                'confidence': confidence,
                'model_type': 'XGBoost AI',
                'prediction_raw': int(prediction),
                'probabilities': probability.tolist(),
                'analysis': f"AI model {action} sinyali veriyor (%{confidence} güven)"
            }
            
        except Exception as e:
            self.logger.error(f"❌ XGBoost tahmin hatası: {e}")
            return self._fallback_signal(df, symbol)
    
    def _predict_lstm(self, df: pd.DataFrame, symbol: str, model_info: Dict) -> Dict:
        """LSTM ile tahmin"""
        try:
            features_df = self.prepare_features(df)
            model = model_info['model']
            scaler = model_info['scaler']
            sequence_length = model_info['sequence_length']
            feature_columns = model_info['feature_columns']
            
            # Veri hazırla
            data = features_df[feature_columns].values
            scaled_data = scaler.transform(data)
            
            # Son sequence'i al
            if len(scaled_data) < sequence_length:
                return self._fallback_signal(df, symbol)
            
            last_sequence = scaled_data[-sequence_length:].reshape(1, sequence_length, len(feature_columns))
            
            # Tahmin
            prediction_prob = model.predict(last_sequence)[0][0]
            prediction = 1 if prediction_prob > 0.5 else 0
            
            # Sinyal dönüştür
            if prediction == 1:
                action = "ALIM"
                confidence = int(prediction_prob * 100)
            else:
                action = "SATIM"
                confidence = int((1 - prediction_prob) * 100)
            
            return {
                'symbol': symbol,
                'action': action,
                'confidence': confidence,
                'model_type': 'LSTM Deep Learning',
                'prediction_prob': float(prediction_prob),
                'analysis': f"Deep Learning modeli {action} sinyali veriyor (%{confidence} güven)"
            }
            
        except Exception as e:
            self.logger.error(f"❌ LSTM tahmin hatası: {e}")
            return self._fallback_signal(df, symbol)
    
    def _fallback_signal(self, df: pd.DataFrame, symbol: str) -> Dict:
        """Yedek sinyal sistemi"""
        try:
            latest = df.iloc[-1]
            
            # Basit RSI tabanlı sinyal
            rsi = self._calculate_rsi(df['close']).iloc[-1]
            
            if rsi < 30:
                action = "ALIM"
                confidence = int((30 - rsi) * 2 + 60)
            elif rsi > 70:
                action = "SATIM"
                confidence = int((rsi - 70) * 2 + 60)
            else:
                action = "BEKLEMEDİ"
                confidence = 50
            
            return {
                'symbol': symbol,
                'action': action,
                'confidence': min(confidence, 85),
                'model_type': 'Teknik Analiz (Fallback)',
                'rsi': float(rsi),
                'analysis': f"RSI tabanlı {action} sinyali (Model mevcut değil)"
            }
            
        except Exception as e:
            self.logger.error(f"❌ Fallback sinyal hatası: {e}")
            return {
                'symbol': symbol,
                'action': "BEKLEMEDİ",
                'confidence': 50,
                'model_type': 'Error',
                'analysis': "Sinyal üretilemedi"
            }

# Test fonksiyonu
if __name__ == "__main__":
    print("🤖 AI Sinyal Üretme Sistemi Test Ediliyor...")
    
    # Test verisi oluştur
    dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='H')
    test_data = pd.DataFrame({
        'open': np.random.randn(len(dates)).cumsum() + 100,
        'high': np.random.randn(len(dates)).cumsum() + 102,
        'low': np.random.randn(len(dates)).cumsum() + 98,
        'close': np.random.randn(len(dates)).cumsum() + 100,
        'volume': np.random.randint(1000, 10000, len(dates))
    }, index=dates)
    
    # AI sistemi başlat
    ai_generator = AISignalGenerator()
    
    # Özellik hazırlama test
    features = ai_generator.prepare_features(test_data)
    print(f"✅ {len(features.columns)} özellik hazırlandı")
    
    # Sinyal tahmin test
    signal = ai_generator.predict_signal(test_data, "TEST")
    print(f"✅ Sinyal üretildi: {signal['action']} (%{signal['confidence']})")
    
    print("\n🎉 AI Sinyal Sistemi başarıyla test edildi!")
