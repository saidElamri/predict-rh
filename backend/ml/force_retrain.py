
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, roc_auc_score
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
import joblib
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).parent.parent.parent
DATA_PATH = BASE_DIR / "data" / "datas.csv"
MODEL_PATH = BASE_DIR / "backend" / "ml" / "model.pkl"

# Config
TARGET = "Attrition"
DROP_COLS = ["EmployeeCount", "EmployeeNumber", "Over18", "StandardHours"]

def train():
    print("🚀 Starting Aggressive Retraining...")
    
    # 1. Load
    df = pd.read_csv(DATA_PATH)
    
    # 2. Preprocess
    df_clean = df.drop(columns=DROP_COLS, errors='ignore')
    y = (df_clean[TARGET] == 'Yes').astype(int)
    X = df_clean.drop(columns=[TARGET])
    
    # Types
    cat_cols = X.select_dtypes(include=['object']).columns.tolist()
    num_cols = X.select_dtypes(include=[np.number]).columns.tolist()
    
    # 3. Pipeline
    preprocessor = ColumnTransformer([
        ('num', StandardScaler(), num_cols),
        ('cat', OneHotEncoder(drop='first', sparse_output=False, handle_unknown='ignore'), cat_cols)
    ])
    
    # 4. Model (Aggressive Configuration)
    # class_weight='balanced_subsample' makes the model pay WAY more attention to the minority class
    model = ImbPipeline([
        ('preprocessor', preprocessor),
        ('smote', SMOTE(random_state=42, sampling_strategy=0.8)), # aggressive oversampling
        ('classifier', RandomForestClassifier(
            n_estimators=200,
            max_depth=10,            # limit depth to prevent overfitting to majority
            min_samples_leaf=4,      # stronger generalization
            class_weight='balanced_subsample', # CRITICAL: Penalize mistakes on minority class
            random_state=42,
            n_jobs=-1
        ))
    ])
    
    # 5. Train
    print("Training with SMOTE + Class Weights...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    model.fit(X_train, y_train)
    
    # 6. Evaluate
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    
    print("\nEvaluation Results:")
    print(classification_report(y_test, y_pred, target_names=['Stay', 'Leave']))
    print(f"ROC-AUC: {roc_auc_score(y_test, y_proba):.4f}")
    
    # 7. Sanity Check with Fake High Risk Profile
    # Low income, bad environment, overtime, low satisfaction
    fake_profile = X_test.iloc[0:1].copy()
    fake_profile['MonthlyIncome'] = 2000
    fake_profile['OverTime'] = 'Yes'
    fake_profile['JobSatisfaction'] = 1
    fake_profile['EnvironmentSatisfaction'] = 1
    fake_profile['YearsAtCompany'] = 2
    
    fake_prob = model.predict_proba(fake_profile)[0, 1]
    print(f"\nTest High Risk Profile Probability: {fake_prob:.2%}")
    
    if fake_prob < 0.4:
        print("⚠️ WARNING: Model is still too conservative!")
    else:
        print("✅ Model is reactive!")

    # 8. Save
    joblib.dump(model, MODEL_PATH)
    print(f"Saved to {MODEL_PATH}")

if __name__ == "__main__":
    train()
