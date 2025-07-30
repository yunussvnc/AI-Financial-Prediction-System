"""
Gelişmiş makine öğrenmesi modelleri
"""
import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import optuna
from typing import Dict, Tuple, Any
from loguru import logger
import warnings
warnings.filterwarnings('ignore')

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))



class AdvancedMLModels:
    """Gelişmiş makine öğrenmesi modelleri sınıfı"""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.feature_selectors = {}
        self.best_params = {}
        self.model_performances = {}
        self.ensemble_model = None
        
    def prepare_features(self, df: pd.DataFrame, target_column: str = 'target') -> Tuple[pd.DataFrame, pd.Series]:
        """
        Özellikleri hazırlar ve hedef değişkeni oluşturur
        
        Args:
            df: Teknik göstergeler içeren DataFrame
            target_column: Hedef değişken sütunu
        
        Returns:
            Tuple: Özellikler ve hedef değişken
        """
        try:
            # Hedef değişkeni oluştur (gelecek fiyat yönü)
            df['future_price'] = df['close'].shift(-1)
            df['price_direction'] = np.where(df['future_price'] > df['close'], 1, 0)
            
            # NaN değerleri temizle
            df = df.dropna()
            
            # Özellik sütunlarını seç
            feature_columns = [
                # Moving Averages
                'sma_5', 'sma_10', 'sma_20', 'sma_50', 'sma_100', 'sma_200',
                'ema_12', 'ema_26', 'ema_50', 'ema_200', 'wma_20', 'hma_20', 'tema_20',
                
                # MACD
                'macd_12_26', 'macd_signal_12_26', 'macd_hist_12_26',
                'macd_8_21', 'macd_signal_8_21', 'macd_hist_8_21',
                
                # Momentum
                'rsi_14', 'rsi_21', 'rsi_50', 'stoch_k_14', 'stoch_d_14',
                'williams_r', 'cci', 'roc_10', 'roc_20', 'momentum', 'ult_osc',
                
                # Volatility
                'atr_14', 'atr_21', 'bb_width_20', 'bb_position_20',
                'hist_volatility', 'chaikin_vol',
                
                # Volume
                'obv', 'volume_sma_20', 'volume_sma_50', 'mfi', 'vwap',
                
                # Trend
                'adx_14', 'adx_21', 'plus_di_14', 'minus_di_14',
                'supertrend', 'aroon_osc', 'cci_14', 'cci_20',
                
                # Price Changes
                'price_change_1m', 'price_change_5m', 'price_change_15m', 'price_change_30m',
                'volume_change', 'volatility_20', 'volatility_50',
                'high_low_ratio', 'open_close_ratio', 'price_range',
                
                # Advanced
                'fib_position', 'resistance_strength', 'support_strength',
                'momentum_divergence', 'momentum_strength',
                'higher_high', 'lower_low', 'market_structure', 'trend_strength',
                'volatility_ratio', 'volatility_breakout', 'volatility_contraction',
                'volume_trend', 'volume_breakout', 'volume_divergence',
                'doji', 'hammer', 'bullish_engulfing', 'bearish_engulfing', 'pattern_strength'
            ]
            
            # Mevcut sütunları kontrol et
            available_features = [col for col in feature_columns if col in df.columns]
            
            X = df[available_features].copy()
            
            # Tüm sütunları numeric'e çevir ve NaN değerleri doldur
            for col in X.columns:
                X[col] = pd.to_numeric(X[col], errors='coerce')
                X[col] = X[col].fillna(0)
            
            # String değer olan sütunları kaldır
            X = X.select_dtypes(include=[np.number])
            
            # Sonsuz değerleri temizle
            X = X.replace([np.inf, -np.inf], np.nan)
            X = X.fillna(0)
            
            # Çok büyük değerleri sınırla
            for col in X.columns:
                if X[col].dtype in ['float64', 'float32']:
                    max_val = np.finfo(np.float32).max / 10  # Float32 max'ın 1/10'u
                    X[col] = np.clip(X[col], -max_val, max_val)
            
            y = df['price_direction']
            
            logger.info(f"Özellik hazırlama tamamlandı. {len(X.columns)} özellik, {len(y)} örnek")
            return X, y
            
        except Exception as e:
            logger.error(f"Özellik hazırlama hatası: {e}")
            return pd.DataFrame(), pd.Series()
    
    def train_xgboost_model(self, X: pd.DataFrame, y: pd.Series, symbol: str, interval: str) -> bool:
        """
        Gelişmiş XGBoost modeli eğitir
        
        Args:
            X: Özellikler
            y: Hedef değişken
            symbol: Hisse sembolü
            interval: Tahmin aralığı
        
        Returns:
            bool: Başarılı mı
        """
        try:
            # Veriyi böl
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Özellik seçimi
            feature_selector = SelectKBest(score_func=f_classif, k=min(50, len(X.columns)))
            X_train_selected = feature_selector.fit_transform(X_train, y_train)
            X_test_selected = feature_selector.transform(X_test)
            
            # Ölçeklendirme
            scaler = RobustScaler()
            X_train_scaled = scaler.fit_transform(X_train_selected)
            X_test_scaled = scaler.transform(X_test_selected)
            
            # Hiperparametre optimizasyonu
            best_params = self._optimize_xgboost_hyperparameters(X_train_scaled, y_train)
            
            # Model eğitimi
            model = xgb.XGBClassifier(
                **best_params,
                random_state=42,
                eval_metric='logloss',
                use_label_encoder=False
            )
            
            model.fit(
                X_train_scaled, y_train,
                eval_set=[(X_test_scaled, y_test)],
                early_stopping_rounds=50,
                verbose=False
            )
            
            # Performans değerlendirme
            y_pred = model.predict(X_test_scaled)
            performance = self._evaluate_model(y_test, y_pred)
            
            # Modeli kaydet
            model_key = f"{symbol}_{interval}"
            self.models[model_key] = model
            self.scalers[model_key] = scaler
            self.feature_selectors[model_key] = feature_selector
            self.best_params[model_key] = best_params
            self.model_performances[model_key] = performance
            
            logger.info(f"XGBoost modeli eğitildi: {symbol} {interval}")
            logger.info(f"Performans: {performance}")
            
            return True
            
        except Exception as e:
            logger.error(f"XGBoost eğitim hatası: {e}")
            return False
    
    def _optimize_xgboost_hyperparameters(self, X: np.ndarray, y: pd.Series) -> Dict[str, Any]:
        """XGBoost hiperparametrelerini optimize eder"""
        try:
            def objective(trial):
                params = {
                    'n_estimators': trial.suggest_int('n_estimators', 100, 1000),
                    'max_depth': trial.suggest_int('max_depth', 3, 10),
                    'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3),
                    'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                    'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                    'min_child_weight': trial.suggest_int('min_child_weight', 1, 7),
                    'gamma': trial.suggest_float('gamma', 0, 5),
                    'reg_alpha': trial.suggest_float('reg_alpha', 0, 10),
                    'reg_lambda': trial.suggest_float('reg_lambda', 0, 10)
                }
                
                model = xgb.XGBClassifier(**params, random_state=42, use_label_encoder=False)
                scores = cross_val_score(model, X, y, cv=3, scoring='f1')
                return scores.mean()
            
            study = optuna.create_study(direction='maximize')
            study.optimize(objective, n_trials=50)
            
            return study.best_params
            
        except Exception as e:
            logger.error(f"Hiperparametre optimizasyon hatası: {e}")
            return {
                'n_estimators': 500,
                'max_depth': 6,
                'learning_rate': 0.1,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'min_child_weight': 3,
                'gamma': 0,
                'reg_alpha': 0,
                'reg_lambda': 1
            }
    
    def train_ensemble_model(self, X: pd.DataFrame, y: pd.Series, symbol: str, interval: str) -> bool:
        """
        Ensemble model eğitir
        
        Args:
            X: Özellikler
            y: Hedef değişken
            symbol: Hisse sembolü
            interval: Tahmin aralığı
        
        Returns:
            bool: Başarılı mı
        """
        try:
            # Veriyi böl
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Özellik seçimi
            feature_selector = SelectKBest(score_func=f_classif, k=min(50, len(X.columns)))
            X_train_selected = feature_selector.fit_transform(X_train, y_train)
            X_test_selected = feature_selector.transform(X_test)
            
            # Ölçeklendirme
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train_selected)
            X_test_scaled = scaler.transform(X_test_selected)
            
            # Modelleri oluştur
            models = [
                ('xgb', xgb.XGBClassifier(random_state=42, use_label_encoder=False)),
                ('rf', RandomForestClassifier(n_estimators=200, random_state=42)),
                ('gb', GradientBoostingClassifier(random_state=42)),
                ('lr', LogisticRegression(random_state=42, max_iter=1000)),
                ('svm', SVC(probability=True, random_state=42)),
                ('mlp', MLPClassifier(hidden_layer_sizes=(100, 50), random_state=42, max_iter=500))
            ]
            
            # Ensemble model
            ensemble = VotingClassifier(
                estimators=models,
                voting='soft'
            )
            
            # Eğitim
            ensemble.fit(X_train_scaled, y_train)
            
            # Performans değerlendirme
            y_pred = ensemble.predict(X_test_scaled)
            performance = self._evaluate_model(y_test, y_pred)
            
            # Modeli kaydet
            model_key = f"{symbol}_{interval}_ensemble"
            self.models[model_key] = ensemble
            self.scalers[model_key] = scaler
            self.feature_selectors[model_key] = feature_selector
            self.model_performances[model_key] = performance
            
            logger.info(f"Ensemble model eğitildi: {symbol} {interval}")
            logger.info(f"Performans: {performance}")
            
            return True
            
        except Exception as e:
            logger.error(f"Ensemble eğitim hatası: {e}")
            return False
    
    def train_deep_learning_model(self, X: pd.DataFrame, y: pd.Series, symbol: str, interval: str) -> bool:
        """
        Derin öğrenme modeli eğitir
        
        Args:
            X: Özellikler
            y: Hedef değişken
            symbol: Hisse sembolü
            interval: Tahmin aralığı
        
        Returns:
            bool: Başarılı mı
        """
        try:
            # Veriyi böl
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Özellik seçimi
            feature_selector = SelectKBest(score_func=f_classif, k=min(50, len(X.columns)))
            X_train_selected = feature_selector.fit_transform(X_train, y_train)
            X_test_selected = feature_selector.transform(X_test)
            
            # Ölçeklendirme
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train_selected)
            X_test_scaled = scaler.transform(X_test_selected)
            
            # Gelişmiş MLP modeli
            model = MLPClassifier(
                hidden_layer_sizes=(200, 100, 50),
                activation='relu',
                solver='adam',
                alpha=0.001,
                learning_rate='adaptive',
                max_iter=1000,
                random_state=42,
                early_stopping=True,
                validation_fraction=0.1
            )
            
            # Eğitim
            model.fit(X_train_scaled, y_train)
            
            # Performans değerlendirme
            y_pred = model.predict(X_test_scaled)
            performance = self._evaluate_model(y_test, y_pred)
            
            # Modeli kaydet
            model_key = f"{symbol}_{interval}_deep"
            self.models[model_key] = model
            self.scalers[model_key] = scaler
            self.feature_selectors[model_key] = feature_selector
            self.model_performances[model_key] = performance
            
            logger.info(f"Derin öğrenme modeli eğitildi: {symbol} {interval}")
            logger.info(f"Performans: {performance}")
            
            return True
            
        except Exception as e:
            logger.error(f"Derin öğrenme eğitim hatası: {e}")
            return False
    
    def predict(self, X: pd.DataFrame, symbol: str, interval: str, model_type: str = 'ensemble') -> Dict[str, Any]:
        """
        Tahmin yapar
        
        Args:
            X: Özellikler
            symbol: Hisse sembolü
            interval: Tahmin aralığı
            model_type: Model tipi ('xgboost', 'ensemble', 'deep')
        
        Returns:
            Dict: Tahmin sonuçları
        """
        try:
            model_key = f"{symbol}_{interval}_{model_type}"
            
            if model_key not in self.models:
                logger.error(f"Model bulunamadı: {model_key}")
                return {}
            
            model = self.models[model_key]
            scaler = self.scalers[model_key]
            feature_selector = self.feature_selectors[model_key]
            
            # Özellik seçimi ve ölçeklendirme
            X_selected = feature_selector.transform(X)
            X_scaled = scaler.transform(X_selected)
            
            # Tahmin
            prediction = model.predict(X_scaled)
            probabilities = model.predict_proba(X_scaled)
            
            # Sonuçları hazırla
            result = {
                'prediction': 'UP' if prediction[-1] == 1 else 'DOWN',
                'confidence': float(max(probabilities[-1])),
                'up_probability': float(probabilities[-1][1]),
                'down_probability': float(probabilities[-1][0]),
                'model_type': model_type,
                'model_performance': self.model_performances.get(model_key, {})
            }
            
            logger.info(f"Tahmin tamamlandı: {symbol} {interval} - {result['prediction']} ({result['confidence']:.3f})")
            return result
            
        except Exception as e:
            logger.error(f"Tahmin hatası: {e}")
            return {}
    
    def _evaluate_model(self, y_true: pd.Series, y_pred: np.ndarray) -> Dict[str, float]:
        """Model performansını değerlendirir"""
        try:
            return {
                'accuracy': accuracy_score(y_true, y_pred),
                'precision': precision_score(y_true, y_pred, average='weighted'),
                'recall': recall_score(y_true, y_pred, average='weighted'),
                'f1_score': f1_score(y_true, y_pred, average='weighted')
            }
        except Exception as e:
            logger.error(f"Performans değerlendirme hatası: {e}")
            return {}
    
    def save_models(self, symbol: str, interval: str):
        """Modelleri kaydeder"""
        try:
            os.makedirs("models", exist_ok=True)  # Klasör yoksa oluştur
            for model_type in ['xgboost', 'ensemble', 'deep']:
                model_key = f"{symbol}_{interval}_{model_type}"
                
                if model_key in self.models:
                    # Model dosya yolları
                    model_path = f"models/{symbol}_{interval}_{model_type}_model.pkl"
                    scaler_path = f"models/{symbol}_{interval}_{model_type}_scaler.pkl"
                    selector_path = f"models/{symbol}_{interval}_{model_type}_selector.pkl"
                    
                    # Kaydet
                    joblib.dump(self.models[model_key], model_path)
                    joblib.dump(self.scalers[model_key], scaler_path)
                    joblib.dump(self.feature_selectors[model_key], selector_path)
                    
                    logger.info(f"Model kaydedildi: {model_path}")
            
        except Exception as e:
            logger.error(f"Model kaydetme hatası: {e}")
    
    def load_models(self, symbol: str, interval: str):
        """Modelleri yükler"""
        try:
            for model_type in ['xgboost', 'ensemble', 'deep']:
                model_key = f"{symbol}_{interval}_{model_type}"
                
                # Model dosya yolları
                model_path = f"models/{symbol}_{interval}_{model_type}_model.pkl"
                scaler_path = f"models/{symbol}_{interval}_{model_type}_scaler.pkl"
                selector_path = f"models/{symbol}_{interval}_{model_type}_selector.pkl"
                
                # Dosya mevcudiyetini kontrol et
                if not os.path.exists(model_path):
                    logger.warning(f"Model dosyası bulunamadı: {model_path}")
                    continue
                
                # Yükle
                self.models[model_key] = joblib.load(model_path)
                
                # Scaler ve selector opsiyonel
                if os.path.exists(scaler_path):
                    self.scalers[model_key] = joblib.load(scaler_path)
                if os.path.exists(selector_path):
                    self.feature_selectors[model_key] = joblib.load(selector_path)
                
                logger.info(f"Model yüklendi: {model_path}")
            
        except Exception as e:
            logger.error(f"Model yükleme hatası: {e}")
    
    def get_model_info(self, symbol: str, interval: str) -> Dict[str, Any]:
        """Model bilgilerini döndürür"""
        try:
            info = {}
            
            for model_type in ['xgboost', 'ensemble', 'deep']:
                model_key = f"{symbol}_{interval}_{model_type}"
                
                if model_key in self.models:
                    info[model_type] = {
                        'performance': self.model_performances.get(model_key, {}),
                        'best_params': self.best_params.get(model_key, {}),
                        'model_type': type(self.models[model_key]).__name__
                    }
            
            return info
            
        except Exception as e:
            logger.error(f"Model bilgi alma hatası: {e}")
            return {}


# Test fonksiyonu
if __name__ == "__main__":
    # Test verisi oluştur
    np.random.seed(42)
    n_samples = 1000
    n_features = 50
    
    X = pd.DataFrame(np.random.randn(n_samples, n_features), 
                    columns=[f'feature_{i}' for i in range(n_features)])
    y = pd.Series(np.random.randint(0, 2, n_samples))
    
    # Model eğitimi
    ml_models = AdvancedMLModels()
    
    # XGBoost
    ml_models.train_xgboost_model(X, y, "TEST", "15min")
    
    # Ensemble
    ml_models.train_ensemble_model(X, y, "TEST", "15min")
    
    # Deep Learning
    ml_models.train_deep_learning_model(X, y, "TEST", "15min")
    
    # Tahmin
    prediction = ml_models.predict(X.tail(1), "TEST", "15min", "ensemble")
    print(f"Tahmin: {prediction}")
    
    # Model bilgileri
    info = ml_models.get_model_info("TEST", "15min")
    print(f"Model bilgileri: {info}") 