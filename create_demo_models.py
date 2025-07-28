#!/usr/bin/env python3
"""
Demo Model Creator
Creates basic XGBoost models for testing purposes
"""

import os
import pickle
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import warnings
warnings.filterwarnings('ignore')

def create_demo_model():
    """Creates a basic demo model"""
    # Create synthetic data
    np.random.seed(42)
    n_samples = 1000
    
    # Create features (technical indicators)
    features = {
        'open': np.random.uniform(10, 100, n_samples),
        'high': np.random.uniform(10, 100, n_samples),
        'low': np.random.uniform(10, 100, n_samples),
        'close': np.random.uniform(10, 100, n_samples),
        'volume': np.random.uniform(1000, 10000, n_samples),
        'rsi': np.random.uniform(0, 100, n_samples),
        'macd': np.random.uniform(-1, 1, n_samples),
        'sma_20': np.random.uniform(10, 100, n_samples),
        'ema_12': np.random.uniform(10, 100, n_samples),
        'bb_upper': np.random.uniform(10, 100, n_samples),
        'bb_lower': np.random.uniform(10, 100, n_samples),
    }
    
    df = pd.DataFrame(features)
    
    # Create target (price movement)
    df['target'] = np.where(
        df['close'] > df['open'], 1, 0  # 1 if price goes up, 0 if down
    )
    
    # Prepare features and target
    feature_columns = [col for col in df.columns if col != 'target']
    X = df[feature_columns]
    y = df['target']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Create and train model
    model = RandomForestRegressor(
        n_estimators=50,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    
    # Calculate basic accuracy
    train_score = model.score(X_train, y_train)
    test_score = model.score(X_test, y_test)
    
    print(f"  📈 Train Score: {train_score:.3f}")
    print(f"  📉 Test Score: {test_score:.3f}")
    
    return model

def create_all_models():
    """Create models for all stocks and timeframes"""
    print("🤖 Creating Demo Models...")
    print("=" * 50)
    
    # Create models directory
    models_dir = Path("data/models")
    models_dir.mkdir(parents=True, exist_ok=True)
    
    # Also create a models directory in root for compatibility
    root_models_dir = Path("models")
    root_models_dir.mkdir(exist_ok=True)
    
    # Stock symbols and timeframes
    stocks = ['AKBNK', 'GARAN', 'ISCTR', 'THYAO', 'ASELS', 'KCHOL', 
              'SAHOL', 'EREGL', 'TUPRS', 'SISE']
    timeframes = ['5min', '15min', '30min']
    
    created_count = 0
    
    for stock in stocks:
        print(f"\n📊 Creating models for {stock}:")
        
        for timeframe in timeframes:
            model_name = f"{stock}_{timeframe}_xgboost_model.pkl"
            scaler_name = f"{stock}_{timeframe}_xgboost_scaler.pkl"
            
            model_path_data = models_dir / model_name
            model_path_root = root_models_dir / model_name
            scaler_path_data = models_dir / scaler_name
            scaler_path_root = root_models_dir / scaler_name
            
            print(f"  🔧 {timeframe} model...")
            
            # Create model
            model = create_demo_model()
            
            # Create dummy scaler
            from sklearn.preprocessing import StandardScaler
            scaler = StandardScaler()
            # Fit with dummy data
            dummy_data = np.random.random((100, 11))
            scaler.fit(dummy_data)
            
            # Create dummy selector (feature selector)
            from sklearn.feature_selection import SelectKBest, f_classif
            selector = SelectKBest(score_func=f_classif, k=8)
            # Fit with dummy data
            dummy_X = np.random.random((100, 11))
            dummy_y = np.random.randint(0, 2, 100)
            selector.fit(dummy_X, dummy_y)
            
            # File names
            selector_name = f"{stock}_{timeframe}_xgboost_selector.pkl"
            selector_path_data = models_dir / selector_name
            selector_path_root = root_models_dir / selector_name
            
            # Save models to both locations
            with open(model_path_data, 'wb') as f:
                pickle.dump(model, f)
            with open(model_path_root, 'wb') as f:
                pickle.dump(model, f)
            
            # Save scalers to both locations
            with open(scaler_path_data, 'wb') as f:
                pickle.dump(scaler, f)
            with open(scaler_path_root, 'wb') as f:
                pickle.dump(scaler, f)
            
            # Save selectors to both locations
            with open(selector_path_data, 'wb') as f:
                pickle.dump(selector, f)
            with open(selector_path_root, 'wb') as f:
                pickle.dump(selector, f)
            
            created_count += 1
            print(f"  ✅ Saved: {model_name}, {scaler_name} & {selector_name}")
    
    print("\n" + "=" * 50)
    print(f"🎉 Successfully created {created_count} demo models + scalers + selectors!")
    print(f"📁 Models saved to:")
    print(f"   • data/models/")
    print(f"   • models/")
    print("\n💡 These are demo models for testing.")
    print("   For production, train with real historical data.")

if __name__ == "__main__":
    create_all_models()
