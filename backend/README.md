# RetentionAI Backend

## Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## Train ML Model

```bash
python ml/ml_pipeline.py
```

## Run API Server

```bash
uvicorn app.main:app --reload
```

## Environment Variables

Create a `.env` file:

```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/retentionai
SECRET_KEY=your-secret-key-here
HF_TOKEN=your-huggingface-token
```
