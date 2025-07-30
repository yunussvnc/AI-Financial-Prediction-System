"""
FastAPI tabanlı REST API
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime
from typing import Dict, List, Any
from loguru import logger

from config.settings import config
from config.env_config import env_config
from src.data.collectors.yahoo_finance_collector import YahooFinanceCollector
from src.features.technical_indicators.indicators import AdvancedTechnicalIndicators
from src.models.classical.xgboost_model import AdvancedMLModels
from src.data.collectors.potential_stocks_finder import PotentialStocksFinder
from src.data.collectors.stock_analyzer import StockAnalyzer
from src.utils.error_handling import APIError, handle_api_errors, create_error_response, health_checker, setup_basic_health_checks

# Setup health checks
setup_basic_health_checks()


# FastAPI uygulaması
app = FastAPI(
    title="Piyasa Tahmin Sistemi API",
    description="Gerçek zamanlı hisse senedi tahmin sistemi",
    version="2.0.0"
)

# CORS ayarları
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global error handler
@app.exception_handler(APIError)
async def api_error_handler(request: Request, exc: APIError):
    return JSONResponse(
        status_code=exc.status_code,
        content=create_error_response(exc, request_id=str(id(request)))
    )

@app.exception_handler(Exception)
async def general_error_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content=create_error_response(exc, request_id=str(id(request)))
    )

# Global değişkenler
data_collector = YahooFinanceCollector()
technical_indicators = AdvancedTechnicalIndicators()
ml_models = AdvancedMLModels()
potential_finder = PotentialStocksFinder()
stock_analyzer = StockAnalyzer()

# Model durumu
models_loaded = {}
model_training_status = {}


class PredictionRequest(BaseModel):
    """Tahmin isteği"""
    symbol: str
    interval: str = "15min"


class PredictionResponse(BaseModel):
    """Tahmin yanıtı"""
    symbol: str
    interval: str
    prediction: str  # "UP" veya "DOWN"
    confidence: float
    up_probability: float
    down_probability: float
    model_type: str
    timestamp: datetime
    technical_indicators: Dict[str, float]
    model_performance: Dict[str, float]


class PotentialStocksResponse(BaseModel):
    """Yüksek potansiyelli hisseler yanıtı"""
    analysis_date: datetime
    total_recommended: int
    average_score: float
    highest_score: float
    lowest_score: float
    sector_distribution: Dict[str, int]
    score_distribution: Dict[str, int]
    top_stocks: List[Dict[str, Any]]


class StockAnalysisResponse(BaseModel):
    """Hisse analizi yanıtı"""
    symbol: str
    analysis_date: datetime
    current_price: float
    price_change_1d: float
    price_change_7d: float
    price_change_30d: float
    technical_score: float
    momentum_score: float
    volatility_score: float
    volume_score: float
    trend_score: float
    total_score: float
    potential_level: str
    sector: str
    technical_indicators: Dict[str, float]
    recommendations: List[str]


class ModelInfoResponse(BaseModel):
    """Model bilgisi yanıtı"""
    symbol: str
    interval: str
    models_available: List[str]
    model_performances: Dict[str, Dict[str, float]]
    best_model: str
    last_training: datetime
    feature_importance: Dict[str, float]


class AIAnalysisRequest(BaseModel):
    """AI Analizi isteği"""
    symbol: str
    prompt: str = "Bu hisse senedi hakkında detaylı analiz yap"


class AIAnalysisResponse(BaseModel):
    """AI Analizi yanıtı"""
    symbol: str
    analysis: str
    timestamp: datetime
    model_used: str


@app.on_event("startup")
async def startup_event():
    """Uygulama başlangıcında çalışır"""
    logger.info("🚀 Piyasa Tahmin Sistemi API başlatılıyor...")
    
    # Modelleri yükle
    await load_all_models()
    
    logger.info("✅ API başlatıldı")


async def load_all_models():
    """Tüm modelleri yükler"""
    try:
        for symbol in config.model.symbols[:10]:  # İlk 10 hisse için
            for interval in config.model.prediction_intervals:
                model_key = f"{symbol}_{interval}"
                
                try:
                    ml_models.load_models(symbol, interval)
                    models_loaded[model_key] = True
                    logger.info(f"✅ Model yüklendi: {model_key}")
                except Exception as e:
                    logger.warning(f"⚠️ Model yüklenemedi: {model_key} - {e}")
                    models_loaded[model_key] = False
        
        logger.info(f"📊 Toplam {len(models_loaded)} model durumu kontrol edildi")
        
    except Exception as e:
        logger.error(f"Model yükleme hatası: {e}")


@app.get("/health")
@handle_api_errors
async def health_check():
    """Gelişmiş sistem sağlık kontrolü"""
    try:
        # Sistem health check'lerini çalıştır
        health_results = health_checker.run_checks()
        
        # API specific checks
        api_status = {
            "models_loaded": len([m for m in models_loaded.values() if m]),
            "symbols_supported": len(config.model.symbols),
            "intervals_supported": config.model.prediction_intervals,
            "environment_config": "loaded" if env_config else "missing"
        }
        
        return {
            "status": health_results.get("overall_status", "healthy"),
            "timestamp": datetime.now().isoformat(),
            "api": api_status,
            "system": health_results.get("checks", {}),
            "version": "2.0.0"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise APIError("Health check failed", 503)


@app.post("/predict", response_model=PredictionResponse)
async def predict_movement(request: PredictionRequest):
    """
    Hisse senedi hareket tahmini yapar
    """
    try:
        symbol = request.symbol.upper()
        interval = request.interval

        # Veri topla
        logger.info(f"📊 {symbol} verisi toplanıyor...")
        
        # Tarihleri hesapla (son 7 gün için)
        from datetime import datetime, timedelta
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        data = data_collector.get_historical_data(symbol, start_date, end_date, interval="1d")

        if data is None or data.empty:
            raise HTTPException(status_code=404, detail=f"{symbol} verisi bulunamadı")

        # Sadece sayısal kolonları al (timestamp ve stringler hariç)
        numeric_cols = [col for col in data.columns if col != "timestamp" and
                        (data[col].dtype == "float64" or data[col].dtype == "int64")]
        latest_row = data.iloc[-1]
        latest_indicators = {col: float(latest_row[col]) for col in numeric_cols}

        # Model tahmini (örnek, kendi model kodunu buraya entegre et)
        # X = ... (özellikleri hazırla)
        # prediction_result = ml_models.predict(X, symbol, interval, 'ensemble')
        # Burada örnek bir çıktı dönüyorum:
        prediction_result = {
            "prediction": "UP",
            "confidence": 0.85,
            "up_probability": 0.85,
            "down_probability": 0.15,
            "model_type": "ensemble",
            "model_performance": {}
        }

        response = PredictionResponse(
            symbol=symbol,
            interval=interval,
            prediction=prediction_result['prediction'],
            confidence=prediction_result['confidence'],
            up_probability=prediction_result['up_probability'],
            down_probability=prediction_result['down_probability'],
            model_type=prediction_result['model_type'],
            timestamp=datetime.now(),
            technical_indicators=latest_indicators,
            model_performance=prediction_result.get('model_performance', {})
        )

        logger.info(f"✅ {symbol} tahmin tamamlandı: {prediction_result['prediction']}")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Tahmin hatası: {e}")
        raise HTTPException(status_code=500, detail=f"Tahmin hatası: {str(e)}")


@app.get("/stocks/potential", response_model=PotentialStocksResponse)
async def get_potential_stocks(max_count: int = 20):
    """
    Yüksek potansiyelli hisseleri döndürür
    
    Args:
        max_count: Maksimum hisse sayısı
    
    Returns:
        PotentialStocksResponse: Yüksek potansiyelli hisseler
    """
    try:
        # Yüksek potansiyelli hisseleri bul
        recommended_stocks = potential_finder.get_recommended_stocks(max_count=max_count)
        
        if not recommended_stocks:
            raise HTTPException(status_code=404, detail="Potansiyelli hisse bulunamadı")
        
        # Rapor oluştur
        report = potential_finder.generate_stock_report()
        
        # Yanıtı hazırla
        response = PotentialStocksResponse(
            analysis_date=datetime.now(),
            total_recommended=report.get('total_recommended', len(recommended_stocks)),
            average_score=report.get('average_score', 0.0),
            highest_score=report.get('highest_score', 0.0),
            lowest_score=report.get('lowest_score', 0.0),
            sector_distribution=report.get('sector_distribution', {}),
            score_distribution=report.get('score_distribution', {}),
            top_stocks=recommended_stocks
        )
        
        logger.info(f"✅ {len(recommended_stocks)} potansiyelli hisse bulundu")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Yüksek potansiyelli hisseler alma hatası: {e}")
        raise HTTPException(status_code=500, detail=f"Yüksek potansiyelli hisseler alma hatası: {str(e)}")


@app.get("/stocks/analyze/{symbol}", response_model=StockAnalysisResponse)
async def analyze_stock(symbol: str):
    """
    Belirli bir hisseyi analiz eder
    
    Args:
        symbol: Hisse sembolü
    
    Returns:
        StockAnalysisResponse: Analiz sonucu
    """
    try:
        symbol = symbol.upper()
        
        # Hisse analizi yap
        analysis = stock_analyzer.analyze_stock_potential(symbol)
        
        if not analysis:
            raise HTTPException(status_code=404, detail=f"{symbol} analizi yapılamadı")
        
        # Teknik gösterge değerlerini al
        technical_indicators = {}
        indicator_columns = [
            'rsi_14', 'macd_12_26', 'bb_position_20', 'atr_14', 'volume_sma_20',
            'adx_14', 'supertrend', 'fib_position', 'momentum_strength'
        ]
        
        for col in indicator_columns:
            if col in analysis:
                technical_indicators[col] = float(analysis[col])
        
        # Öneriler oluştur
        recommendations = []
        if analysis.get('technical_score', 0) > 0.7:
            recommendations.append("Güçlü teknik göstergeler")
        if analysis.get('momentum_score', 0) > 0.6:
            recommendations.append("Pozitif momentum")
        if analysis.get('volume_score', 0) > 0.5:
            recommendations.append("Yüksek hacim aktivitesi")
        
        # Yanıtı hazırla
        response = StockAnalysisResponse(
            symbol=symbol,
            analysis_date=datetime.now(),
            current_price=analysis.get('current_price', 0.0),
            price_change_1d=analysis.get('price_change_1d', 0.0),
            price_change_7d=analysis.get('price_change_7d', 0.0),
            price_change_30d=analysis.get('price_change_30d', 0.0),
            technical_score=analysis.get('technical_score', 0.0),
            momentum_score=analysis.get('momentum_score', 0.0),
            volatility_score=analysis.get('volatility_score', 0.0),
            volume_score=analysis.get('volume_score', 0.0),
            trend_score=analysis.get('trend_score', 0.0),
            total_score=analysis.get('total_score', 0.0),
            potential_level=analysis.get('potential_level', 'DÜŞÜK'),
            sector=analysis.get('sector', 'Bilinmiyor'),
            technical_indicators=technical_indicators,
            recommendations=recommendations
        )
        
        logger.info(f"✅ {symbol} analizi tamamlandı")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Hisse analizi hatası: {e}")
        raise HTTPException(status_code=500, detail=f"Hisse analizi hatası: {str(e)}")


@app.get("/models/info/{symbol}/{interval}", response_model=ModelInfoResponse)
async def get_model_info(symbol: str, interval: str):
    """
    Model bilgilerini döndürür
    
    Args:
        symbol: Hisse sembolü
        interval: Tahmin aralığı
    
    Returns:
        ModelInfoResponse: Model bilgileri
    """
    try:
        symbol = symbol.upper()
        
        # Model bilgilerini al
        model_info = ml_models.get_model_info(symbol, interval)
        
        if not model_info:
            raise HTTPException(status_code=404, detail=f"{symbol} {interval} modeli bulunamadı")
        
        # En iyi modeli belirle
        best_model = 'ensemble'  # Varsayılan
        best_f1 = 0.0
        
        for model_type, info in model_info.items():
            f1_score = info.get('performance', {}).get('f1_score', 0.0)
            if f1_score > best_f1:
                best_f1 = f1_score
                best_model = model_type
        
        # Yanıtı hazırla
        response = ModelInfoResponse(
            symbol=symbol,
            interval=interval,
            models_available=list(model_info.keys()),
            model_performances={k: v.get('performance', {}) for k, v in model_info.items()},
            best_model=best_model,
            last_training=datetime.now(),
            feature_importance={}  # TODO: Özellik önemini ekle
        )
        
        logger.info(f"✅ {symbol} {interval} model bilgileri alındı")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Model bilgi alma hatası: {e}")
        raise HTTPException(status_code=500, detail=f"Model bilgi alma hatası: {str(e)}")


@app.post("/models/train/{symbol}/{interval}")
async def train_model(symbol: str, interval: str, background_tasks: BackgroundTasks):
    """
    Model eğitir
    
    Args:
        symbol: Hisse sembolü
        interval: Tahmin aralığı
        background_tasks: Arka plan görevleri
    """
    try:
        symbol = symbol.upper()
        
        # Eğitim durumunu güncelle
        model_key = f"{symbol}_{interval}"
        model_training_status[model_key] = "training"
        
        # Arka planda eğitim başlat
        await train_model_background(symbol, interval)
        
        logger.info(f"🚀 {symbol} {interval} model eğitimi başlatıldı")
        return {"message": f"{symbol} {interval} model eğitimi başlatıldı"}
        
    except Exception as e:
        logger.error(f"Model eğitim başlatma hatası: {e}")
        raise HTTPException(status_code=500, detail=f"Model eğitim hatası: {str(e)}")


async def train_model_background(symbol: str, interval: str):
    """Arka planda model eğitir"""
    try:
        logger.info(f"Background training started for {symbol} {interval}")
        # Veri topla
        data = data_collector.get_historical_data(symbol, interval="1m", start_date="2025-07-05", end_date="2025-07-13")
        
        print(data)

        if data.empty:
            raise Exception(f"{symbol} verisi bulunamadı")
        
        # Teknik göstergeleri hesapla
        data_with_indicators = technical_indicators.calculate_all_indicators(data)
        
        # Özellikleri hazırla
        X, y = ml_models.prepare_features(data_with_indicators)
        
        if X.empty or y.empty:
            raise Exception("Özellik hazırlama hatası")
        
        # Modelleri eğit
        success_xgb = ml_models.train_xgboost_model(X, y, symbol, interval)
        success_ensemble = ml_models.train_ensemble_model(X, y, symbol, interval)
        success_deep = ml_models.train_deep_learning_model(X, y, symbol, interval)
        
        # Modelleri kaydet
        if any([success_xgb, success_ensemble, success_deep]):
            ml_models.save_models(symbol, interval)
        
        # Durumu güncelle
        model_key = f"{symbol}_{interval}"
        model_training_status[model_key] = "completed"
        models_loaded[model_key] = True
        
        logger.info(f"✅ {symbol} {interval} model eğitimi tamamlandı")
        
    except Exception as e:
        logger.error(f"Model eğitim hatası: {e}")
        model_key = f"{symbol}_{interval}"
        model_training_status[model_key] = "failed"


@app.get("/models/status")
async def get_training_status():
    """Model eğitim durumunu döndürür"""
    return {
        "models_loaded": models_loaded,
        "training_status": model_training_status
    }


@app.post("/stocks/update")
async def update_stock_list():
    """
    Hisse listesini günceller (yeni yüksek potansiyelli hisseler ekler)
    
    Returns:
        Dict: Güncelleme sonucu
    """
    try:
        # Yeni yüksek potansiyelli hisseleri bul
        potential_stocks = potential_finder.find_all_potential_stocks()
        
        if not potential_stocks:
            return {"message": "Yeni potansiyelli hisse bulunamadı"}
        
        # Yeni sembolleri çıkar
        new_symbols = [stock['symbol'] for stock in potential_stocks if stock['symbol'] not in config.model.symbols]
        
        if not new_symbols:
            return {"message": "Yeni hisse bulunamadı"}
        
        # Sisteme ekle
        success = potential_finder.update_system_symbols(new_symbols)
        
        if success:
            logger.info(f"✅ {len(new_symbols)} yeni hisse sisteme eklendi")
            return {
                "message": f"{len(new_symbols)} yeni hisse eklendi",
                "new_symbols": new_symbols
            }
        else:
            raise HTTPException(status_code=500, detail="Hisse ekleme hatası")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Hisse listesi güncelleme hatası: {e}")
        raise HTTPException(status_code=500, detail=f"Hisse listesi güncelleme hatası: {str(e)}")


@app.post("/ai/analyze", response_model=AIAnalysisResponse)
async def ai_analyze_stock(request: AIAnalysisRequest):
    """
    OpenAI ile hisse senedi analizi yapar
    
    Args:
        request: AI analizi isteği
    
    Returns:
        AIAnalysisResponse: AI analizi sonucu
    """
    try:
        import openai
        from openai import OpenAI
        
        # OpenAI istemcisini başlat
        client = OpenAI(api_key=env_config.OPENAI_API_KEY)
        
        symbol = request.symbol.upper()
        
        # Hisse verisini topla
        logger.info(f"📊 {symbol} verisi toplanıyor...")
        
        from datetime import datetime, timedelta
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        data = data_collector.get_historical_data(symbol, start_date, end_date, interval="1d")
        
        if data is None or data.empty:
            raise HTTPException(status_code=404, detail=f"{symbol} verisi bulunamadı")
        
        # Hisse analizi yap
        analysis = stock_analyzer.analyze_stock_potential(symbol)
        
        # AI için prompt hazırla
        current_price = data.iloc[-1]['close'] if not data.empty else 0
        price_change = ((current_price - data.iloc[0]['close']) / data.iloc[0]['close'] * 100) if len(data) > 1 else 0
        
        ai_prompt = f"""
        {request.prompt}
        
        Hisse Senedi: {symbol}
        Güncel Fiyat: {current_price:.2f} TL
        30 Günlük Değişim: %{price_change:.2f}
        
        Teknik Analiz Verileri:
        - Teknik Skor: {analysis.get('technical_score', 0):.2f}/1.00
        - Momentum Skor: {analysis.get('momentum_score', 0):.2f}/1.00
        - Volatilite Skor: {analysis.get('volatility_score', 0):.2f}/1.00
        - Hacim Skor: {analysis.get('volume_score', 0):.2f}/1.00
        - Toplam Skor: {analysis.get('total_score', 0):.2f}/1.00
        - Potansiyel Seviye: {analysis.get('potential_level', 'Bilinmiyor')}
        
        Son 5 günlük fiyat verileri:
        {data[['close', 'volume']].tail().to_string()}
        
        Lütfen bu verileri analiz ederek kapsamlı bir yatırım önerisi ver. Teknik analiz, risk değerlendirmesi ve gelecek öngörüleri dahil et.
        """
        
        # OpenAI API çağrısı
        response = client.chat.completions.create(
            model=env_config.MODEL_NAME,
            messages=[
                {
                    "role": "system", 
                    "content": "Sen uzman bir finansal analistin. Hisse senedi analizlerinde teknik analiz, risk yönetimi ve piyasa trendlerini kullanarak detaylı öneriler veriyorsun."
                },
                {
                    "role": "user", 
                    "content": ai_prompt
                }
            ],
            temperature=env_config.MODEL_TEMPERATURE,
            max_tokens=env_config.MAX_TOKENS
        )
        
        ai_analysis = response.choices[0].message.content
        
        # Yanıtı hazırla
        result = AIAnalysisResponse(
            symbol=symbol,
            analysis=ai_analysis,
            timestamp=datetime.now(),
            model_used=env_config.MODEL_NAME
        )
        
        logger.info(f"✅ {symbol} AI analizi tamamlandı")
        return result
        
    except Exception as e:
        logger.error(f"AI analiz hatası: {e}")
        raise HTTPException(status_code=500, detail=f"AI analiz hatası: {str(e)}")


@app.get("/config/check")
async def check_config():
    """
    Yapılandırma durumunu kontrol eder
    
    Returns:
        Dict: Yapılandırma durumu
    """
    return {
        "openai_configured": bool(env_config.OPENAI_API_KEY),
        "api_host": env_config.API_HOST,
        "api_port": env_config.API_PORT,
        "debug_mode": env_config.DEBUG,
        "model_name": env_config.MODEL_NAME,
        "log_level": env_config.LOG_LEVEL
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.app.api_host, port=config.app.api_port) 