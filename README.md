# 🎯 RetentionAI

**HR Decision Support System for Employee Churn Prediction**

RetentionAI is a full-stack application that predicts employee resignation risk using supervised machine learning and generates personalized retention plans using Generative AI.

## ✨ Features

- **📊 ML Prediction**: Random Forest model trained on 30+ employee features
- **🎯 Risk Assessment**: Automatic categorization into Low/Medium/High risk levels
- **🤖 AI Retention Plans**: Hugging Face LLM integration for personalized action recommendations
- **🔐 JWT Authentication**: Secure API access with bcrypt password hashing
- **📈 Prediction History**: Track and review all predictions
- **🐳 Docker Ready**: One-command deployment with docker-compose

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Hugging Face API token (for AI retention plans)

### 1. Clone and Configure

```bash
cd RetentionAI

# Create environment file
cp .env.example .env

# Edit .env and add your HF_TOKEN
```

### 2. Start with Docker

```bash
docker-compose up -d
```

### 3. Train the ML Model

```bash
# Enter backend container
docker exec -it retentionai-backend bash

# Train model
python ml/ml_pipeline.py
```

### 4. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 📁 Project Structure

```
RetentionAI/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI application
│   │   ├── config.py         # Settings
│   │   ├── database.py       # PostgreSQL connection
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   └── routers/
│   │       ├── auth.py       # JWT authentication
│   │       ├── predict.py    # Churn prediction
│   │       └── retention.py  # AI retention plans
│   ├── ml/
│   │   ├── ml_pipeline.py    # Training pipeline
│   │   └── model.pkl         # Trained model
│   └── tests/
├── frontend/
│   └── src/app/
│       ├── page.tsx          # Landing page
│       ├── login/            # Login page
│       ├── register/         # Registration
│       └── dashboard/        # Main dashboard
├── data/
│   └── datas.csv             # Employee dataset
├── docker-compose.yml
└── .env.example
```

## 🔌 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register new user |
| POST | `/auth/login` | Get JWT token |
| GET | `/auth/me` | Get current user |

### Prediction (JWT Protected)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/predict` | Predict churn probability |
| GET | `/predict/history` | Get prediction history |

### Retention Plans (JWT Protected)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/retention/generate-retention-plan` | AI-generated plan |
| POST | `/retention/generate-fallback` | Rule-based plan |

## 🧠 Machine Learning

The ML pipeline (`ml/ml_pipeline.py`) includes:

1. **EDA**: Correlation analysis, visualizations with Seaborn
2. **Preprocessing**: OneHotEncoder + StandardScaler
3. **Models**: Logistic Regression, Random Forest
4. **Evaluation**: Confusion Matrix, ROC-AUC, Classification Report
5. **Optimization**: GridSearchCV for hyperparameters

Expected performance: **ROC-AUC > 0.80**

## 🤖 Generative AI Integration

Uses Hugging Face Inference API with structured JSON output:

- **Model**: `Qwen/Qwen2.5-7B-Instruct` (configurable)
- **Provider**: Nebius (configurable)
- **Output**: Exactly 3 personalized retention actions

## 🧪 Testing

```bash
cd backend
pip install pytest pytest-asyncio httpx
pytest tests/ -v
```

## 🔧 Development

### Backend (without Docker)

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Train model first
python ml/ml_pipeline.py

# Run server
uvicorn app.main:app --reload
```

### Frontend (without Docker)

```bash
cd frontend
npm install
npm run dev
```

## 📝 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/retentionai` |
| `SECRET_KEY` | JWT signing key | Change in production! |
| `HF_TOKEN` | Hugging Face API token | Required for AI plans |
| `HF_MODEL` | LLM model name | `Qwen/Qwen2.5-7B-Instruct` |
| `HF_PROVIDER` | Inference provider | `nebius` |

## 📄 License

MIT License - See LICENSE file for details.

---

Built with ❤️ for HR professionals
