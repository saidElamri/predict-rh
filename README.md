# RetentionAI

A full-stack employee retention analysis platform designed to predict turnover risk and generate actionable retention strategies using machine learning.

## Overview

RetentionAI leverages historical employee data to identify key metrics associated with turnover. It utilizes a Random Forest classifier to estimate churn probability and provides a dashboard for HR professionals to monitor workforce stability.

## Architecture

The system is built as a containerized microservices application:

*   **Frontend**: Next.js 14, React, Tailwind CSS (Visualizing risk scores and metrics)
*   **Backend**: FastAPI, Pydantic, SQLAlchemy (API, ML inference, Data validation)
*   **Machine Learning**: Scikit-learn, Pandas, Imbalanced-learn (SMOTE for class imbalance)
*   **Database**: PostgreSQL (Data persistence)
*   **Infrastructure**: Docker, Docker Compose

## Features

*   **Real-time Prediction**: Instant churn risk analysis based on 30+ employee attributes.
*   **Interactive Dashboard**: Data visualization and history tracking.
*   **Risk Categorization**: Automatic classification (Low/Medium/High) with visual indicators.
*   **Secure Authentication**: JWT-based user session management.

## Installation

### Prerequisites

*   Docker Desktop & Docker Compose
*   Node.js 18+ (for local frontend dev)
*   Python 3.10+ (for local backend dev)

### Quick Start (Docker)

1.  **Clone the repository**
    ```bash
    git clone <repository-url>
    cd retention-ai
    ```

2.  **Start services**
    ```bash
    docker-compose up --build -d
    ```

3.  **Access the application**
    *   Frontend: `http://localhost:3000`
    *   API Docs: `http://localhost:8000/docs`

### Local Development

**Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

## API Documentation

The backend exposes a Swagger UI at `/docs`. Key endpoints:

*   `POST /auth/login`: Authenticate and retrieve JWT.
*   `POST /predict`: Submit employee metrics for churn analysis.
*   `GET /predict/history`: Retrieve past analyses.

## License

Proprietary. All rights reserved.
