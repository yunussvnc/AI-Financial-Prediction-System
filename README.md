# Financial Market Prediction System

A comprehensive financial market prediction system for Turkish stocks (BIST) using machine learning and technical analysis.

## 🏗️ Project Structure

```
├── src/                    # Source code
│   ├── api/               # FastAPI REST API
│   ├── dashboard/         # Streamlit web interface
│   ├── data/             # Data collection & processing
│   ├── features/         # Technical indicators
│   └── models/           # ML models
├── data/                  # Data storage
│   ├── raw/              # Raw market data
│   ├── processed/        # Cleaned data
│   └── models/           # Trained models
├── notebooks/            # Jupyter notebooks
├── logs/                 # Application logs
└── config/              # Configuration files
```

## 🚀 Quick Start

### Option 1: Python Virtual Environment (Recommended for Development)

```bash
# Create and activate virtual environment
python -m venv venv
venv\\Scripts\\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements-light.txt

# Create demo models (first time only)
python create_demo_models.py

# Start the API
python src/main.py

# Start the dashboard (in another terminal)
streamlit run src/dashboard/app.py --server.port 8502
```

**Accessible URLs:**

- API: http://localhost:8001
- Dashboard: http://localhost:8502

### Option 2: Docker (Optional - Production Deployment)

```bash
# Build and start all services
docker-compose up --build

# API: http://localhost:8000
# Dashboard: http://localhost:8501
```

## 📦 Dependencies

- **Light build**: `requirements-light.txt` (faster, core features)
- **Full build**: `requirements.txt` (all ML features including TensorFlow)

## 🔧 Development

### Cleaning Up

```bash
# Clean Python cache and temporary files
python cleanup.py

# Clean Docker resources
python docker_cleanup.py
```

### Testing

```bash
# Run system tests
python test_system.py
```

## 📊 Features

- **Data Collection**: Yahoo Finance integration for BIST stocks
- **Technical Analysis**: 50+ technical indicators
- **Machine Learning**: XGBoost, Random Forest models
- **Web API**: FastAPI with automatic documentation
- **Dashboard**: Interactive Streamlit interface
- **Real-time Updates**: Live market data integration

## 🔧 Configuration

Edit `config/settings.py` to customize:

- Database connections
- API settings
- Model parameters
- Data sources

## 📈 Usage

1. **Data Collection**: System automatically fetches market data
2. **Feature Engineering**: Technical indicators calculated automatically
3. **Model Training**: Train models on historical data
4. **Predictions**: Get predictions via API or dashboard
5. **Monitoring**: View logs and metrics in dashboard

## 🐳 Docker Services

- `postgres`: Database for storing market data
- `redis`: Caching layer for performance
- `api`: FastAPI application server
- `dashboard`: Streamlit web interface

## 📝 Logging

Logs are stored in `logs/app.log` with rotation and configurable levels.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.
