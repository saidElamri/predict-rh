"""
RetentionAI - Machine Learning Pipeline
Employee Churn Prediction Model

This module contains the complete ML pipeline for:
- Data loading and EDA
- Preprocessing (OneHotEncoder, StandardScaler)
- Model training (Logistic Regression, Random Forest)
- Evaluation (Confusion Matrix, ROC, Classification Report)
- Hyperparameter optimization (GridSearchCV)
- Model persistence
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_curve,
    roc_auc_score,
    accuracy_score
)
import joblib
import os
from pathlib import Path
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline

# Configuration
DATA_PATH = Path(__file__).parent.parent.parent / "data" / "datas.csv"
MODEL_PATH = Path(__file__).parent / "model.pkl"
PIPELINE_PATH = Path(__file__).parent / "preprocessing_pipeline.pkl"
FIGURES_PATH = Path(__file__).parent / "figures"

# Target column
TARGET = "Attrition"

# Columns to drop (irrelevant or redundant)
DROP_COLUMNS = [
    "EmployeeCount",      # Same value for all
    "EmployeeNumber",     # ID column
    "Over18",             # Same value for all
    "StandardHours",      # Same value for all (80)
]


def load_data():
    """Load the employee dataset."""
    df = pd.read_csv(DATA_PATH)
    print(f"Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
    return df


def explore_data(df: pd.DataFrame, save_figures: bool = True):
    """
    Perform Exploratory Data Analysis with Seaborn visualizations.
    """
    if save_figures:
        FIGURES_PATH.mkdir(exist_ok=True)
    
    print("\n" + "="*60)
    print("EXPLORATORY DATA ANALYSIS")
    print("="*60)
    
    # Basic info
    print("\n--- Dataset Info ---")
    print(f"Shape: {df.shape}")
    print(f"\nColumn Types:\n{df.dtypes.value_counts()}")
    
    # Missing values
    print("\n--- Missing Values ---")
    missing = df.isnull().sum()
    if missing.sum() == 0:
        print("No missing values found!")
    else:
        print(missing[missing > 0])
    
    # Target distribution
    print("\n--- Target Distribution (Attrition) ---")
    print(df[TARGET].value_counts())
    print(f"\nAttrition Rate: {(df[TARGET] == 'Yes').sum() / len(df) * 100:.2f}%")
    
    # Visualizations
    if save_figures:
        # 1. Target distribution
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.countplot(data=df, x=TARGET, palette="viridis", ax=ax)
        ax.set_title("Employee Attrition Distribution", fontsize=14, fontweight='bold')
        ax.set_xlabel("Attrition")
        ax.set_ylabel("Count")
        plt.tight_layout()
        plt.savefig(FIGURES_PATH / "01_attrition_distribution.png", dpi=150)
        plt.close()
        
        # 2. Attrition by Department
        fig, ax = plt.subplots(figsize=(10, 5))
        df_dept = df.groupby(['Department', TARGET]).size().unstack(fill_value=0)
        df_dept_pct = df_dept.div(df_dept.sum(axis=1), axis=0) * 100
        df_dept_pct['Yes'].plot(kind='bar', color='coral', ax=ax)
        ax.set_title("Attrition Rate by Department", fontsize=14, fontweight='bold')
        ax.set_xlabel("Department")
        ax.set_ylabel("Attrition Rate (%)")
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(FIGURES_PATH / "02_attrition_by_department.png", dpi=150)
        plt.close()
        
        # 3. Attrition by Job Role
        fig, ax = plt.subplots(figsize=(14, 6))
        df_role = df.groupby(['JobRole', TARGET]).size().unstack(fill_value=0)
        df_role_pct = df_role.div(df_role.sum(axis=1), axis=0) * 100
        df_role_pct['Yes'].sort_values(ascending=False).plot(kind='bar', color='teal', ax=ax)
        ax.set_title("Attrition Rate by Job Role", fontsize=14, fontweight='bold')
        ax.set_xlabel("Job Role")
        ax.set_ylabel("Attrition Rate (%)")
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(FIGURES_PATH / "03_attrition_by_jobrole.png", dpi=150)
        plt.close()
        
        # 4. Correlation heatmap (numeric features)
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        # Create binary target for correlation
        df_corr = df.copy()
        df_corr['Attrition_Binary'] = (df_corr[TARGET] == 'Yes').astype(int)
        
        fig, ax = plt.subplots(figsize=(16, 14))
        corr_matrix = df_corr[numeric_cols + ['Attrition_Binary']].corr()
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        sns.heatmap(corr_matrix, mask=mask, annot=False, cmap='RdBu_r', 
                    center=0, ax=ax, square=True, linewidths=0.5)
        ax.set_title("Feature Correlation Matrix", fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(FIGURES_PATH / "04_correlation_heatmap.png", dpi=150)
        plt.close()
        
        # 5. Top correlations with target
        target_corr = corr_matrix['Attrition_Binary'].drop('Attrition_Binary').sort_values(key=abs, ascending=False)
        print("\n--- Top Correlations with Attrition ---")
        print(target_corr.head(10).to_string())
        
        fig, ax = plt.subplots(figsize=(10, 8))
        target_corr.head(15).plot(kind='barh', color=['coral' if x > 0 else 'steelblue' for x in target_corr.head(15)], ax=ax)
        ax.set_title("Top 15 Features Correlated with Attrition", fontsize=14, fontweight='bold')
        ax.set_xlabel("Correlation Coefficient")
        plt.tight_layout()
        plt.savefig(FIGURES_PATH / "05_top_correlations.png", dpi=150)
        plt.close()
        
        # 6. Age distribution by attrition
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.kdeplot(data=df, x='Age', hue=TARGET, fill=True, alpha=0.5, ax=ax)
        ax.set_title("Age Distribution by Attrition", fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(FIGURES_PATH / "06_age_by_attrition.png", dpi=150)
        plt.close()
        
        # 7. Monthly Income by attrition
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.boxplot(data=df, x=TARGET, y='MonthlyIncome', palette='viridis', ax=ax)
        ax.set_title("Monthly Income by Attrition", fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(FIGURES_PATH / "07_income_by_attrition.png", dpi=150)
        plt.close()
        
        # 8. Years at Company by attrition
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.boxplot(data=df, x=TARGET, y='YearsAtCompany', palette='viridis', ax=ax)
        ax.set_title("Years at Company by Attrition", fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(FIGURES_PATH / "08_years_by_attrition.png", dpi=150)
        plt.close()
        
        print(f"\n✓ EDA figures saved to: {FIGURES_PATH}")
    
    return df


def visualize_smote_effect(X_train, y_train, X_train_resampled, y_train_resampled, preprocessor):
    """
    Visualize the effect of SMOTE on class distribution.
    """
    FIGURES_PATH.mkdir(exist_ok=True)
    
    print("\n--- SMOTE Effect Visualization ---")
    
    # Class distribution before and after SMOTE
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Before SMOTE
    unique, counts = np.unique(y_train, return_counts=True)
    colors = ['#2ecc71', '#e74c3c']
    axes[0].bar(['Stay (0)', 'Leave (1)'], counts, color=colors, edgecolor='black', alpha=0.8)
    axes[0].set_title('Class Distribution - Before SMOTE', fontsize=14, fontweight='bold')
    axes[0].set_ylabel('Count')
    for i, (label, count) in enumerate(zip(['Stay', 'Leave'], counts)):
        axes[0].text(i, count + 10, str(count), ha='center', fontsize=12, fontweight='bold')
    axes[0].set_ylim(0, max(counts) * 1.15)
    
    # After SMOTE
    unique_smote, counts_smote = np.unique(y_train_resampled, return_counts=True)
    axes[1].bar(['Stay (0)', 'Leave (1)'], counts_smote, color=colors, edgecolor='black', alpha=0.8)
    axes[1].set_title('Class Distribution - After SMOTE', fontsize=14, fontweight='bold')
    axes[1].set_ylabel('Count')
    for i, (label, count) in enumerate(zip(['Stay', 'Leave'], counts_smote)):
        axes[1].text(i, count + 10, str(count), ha='center', fontsize=12, fontweight='bold')
    axes[1].set_ylim(0, max(counts_smote) * 1.15)
    
    plt.tight_layout()
    plt.savefig(FIGURES_PATH / "11_smote_class_distribution.png", dpi=150)
    plt.close()
    
    # Summary statistics
    print(f"\nBefore SMOTE:")
    print(f"  - Total samples: {len(y_train)}")
    print(f"  - Class 0 (Stay): {counts[0]} ({counts[0]/len(y_train)*100:.1f}%)")
    print(f"  - Class 1 (Leave): {counts[1]} ({counts[1]/len(y_train)*100:.1f}%)")
    print(f"  - Imbalance ratio: {counts[0]/counts[1]:.2f}:1")
    
    print(f"\nAfter SMOTE:")
    print(f"  - Total samples: {len(y_train_resampled)}")
    print(f"  - Class 0 (Stay): {counts_smote[0]} ({counts_smote[0]/len(y_train_resampled)*100:.1f}%)")
    print(f"  - Class 1 (Leave): {counts_smote[1]} ({counts_smote[1]/len(y_train_resampled)*100:.1f}%)")
    print(f"  - Imbalance ratio: {counts_smote[0]/counts_smote[1]:.2f}:1")
    
    print(f"\n✓ SMOTE visualization saved to: {FIGURES_PATH}")


def preprocess_data(df: pd.DataFrame):
    """
    Prepare data for modeling.
    Returns X, y, and column information.
    """
    print("\n" + "="*60)
    print("DATA PREPROCESSING")
    print("="*60)
    
    # Drop irrelevant columns
    df_clean = df.drop(columns=DROP_COLUMNS, errors='ignore')
    print(f"\nDropped columns: {DROP_COLUMNS}")
    
    # Convert target to binary
    y = (df_clean[TARGET] == 'Yes').astype(int)
    X = df_clean.drop(columns=[TARGET])
    
    print(f"Features: {X.shape[1]}")
    print(f"Target distribution: {y.value_counts().to_dict()}")
    
    # Identify column types
    categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
    numeric_cols = X.select_dtypes(include=[np.number]).columns.tolist()
    
    print(f"\nCategorical columns ({len(categorical_cols)}): {categorical_cols}")
    print(f"Numeric columns ({len(numeric_cols)}): {len(numeric_cols)} features")
    
    return X, y, categorical_cols, numeric_cols


def create_preprocessing_pipeline(categorical_cols: list, numeric_cols: list):
    """
    Create a preprocessing pipeline with:
    - OneHotEncoder for categorical variables
    - StandardScaler for numeric variables
    """
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_cols),
            ('cat', OneHotEncoder(drop='first', sparse_output=False, handle_unknown='ignore'), categorical_cols)
        ],
        remainder='passthrough'
    )
    return preprocessor


def train_models(X_train, X_test, y_train, y_test, preprocessor, use_smote=False):
    """
    Train Logistic Regression and Random Forest classifiers.
    Optionally apply SMOTE for handling class imbalance.
    Returns the best model and evaluation results.
    """
    smote_label = " (with SMOTE)" if use_smote else ""
    print("\n" + "="*60)
    print(f"MODEL TRAINING{smote_label}")
    print("="*60)
    
    results = {}
    
    # 1. Logistic Regression
    print(f"\n--- Logistic Regression{smote_label} ---")
    if use_smote:
        lr_pipeline = ImbPipeline([
            ('preprocessor', preprocessor),
            ('smote', SMOTE(random_state=42)),
            ('classifier', LogisticRegression(max_iter=1000, random_state=42))
        ])
    else:
        lr_pipeline = Pipeline([
            ('preprocessor', preprocessor),
            ('classifier', LogisticRegression(max_iter=1000, random_state=42))
        ])
    lr_pipeline.fit(X_train, y_train)
    y_pred_lr = lr_pipeline.predict(X_test)
    y_proba_lr = lr_pipeline.predict_proba(X_test)[:, 1]
    
    results['LogisticRegression'] = {
        'model': lr_pipeline,
        'accuracy': accuracy_score(y_test, y_pred_lr),
        'roc_auc': roc_auc_score(y_test, y_proba_lr),
        'predictions': y_pred_lr,
        'probabilities': y_proba_lr
    }
    print(f"Accuracy: {results['LogisticRegression']['accuracy']:.4f}")
    print(f"ROC-AUC: {results['LogisticRegression']['roc_auc']:.4f}")
    
    # 2. Random Forest
    print(f"\n--- Random Forest{smote_label} ---")
    if use_smote:
        rf_pipeline = ImbPipeline([
            ('preprocessor', preprocessor),
            ('smote', SMOTE(random_state=42)),
            ('classifier', RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1))
        ])
    else:
        rf_pipeline = Pipeline([
            ('preprocessor', preprocessor),
            ('classifier', RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1))
        ])
    rf_pipeline.fit(X_train, y_train)
    y_pred_rf = rf_pipeline.predict(X_test)
    y_proba_rf = rf_pipeline.predict_proba(X_test)[:, 1]
    
    results['RandomForest'] = {
        'model': rf_pipeline,
        'accuracy': accuracy_score(y_test, y_pred_rf),
        'roc_auc': roc_auc_score(y_test, y_proba_rf),
        'predictions': y_pred_rf,
        'probabilities': y_proba_rf
    }
    print(f"Accuracy: {results['RandomForest']['accuracy']:.4f}")
    print(f"ROC-AUC: {results['RandomForest']['roc_auc']:.4f}")
    
    return results


def optimize_model(X_train, y_train, preprocessor, use_smote=False):
    """
    Perform GridSearchCV to optimize Random Forest hyperparameters.
    Optionally includes SMOTE in the pipeline.
    """
    smote_label = " (with SMOTE)" if use_smote else ""
    print("\n" + "="*60)
    print(f"HYPERPARAMETER OPTIMIZATION{smote_label} (GridSearchCV)")
    print("="*60)
    
    if use_smote:
        pipeline = ImbPipeline([
            ('preprocessor', preprocessor),
            ('smote', SMOTE(random_state=42)),
            ('classifier', RandomForestClassifier(random_state=42, n_jobs=-1))
        ])
    else:
        pipeline = Pipeline([
            ('preprocessor', preprocessor),
            ('classifier', RandomForestClassifier(random_state=42, n_jobs=-1))
        ])
    
    param_grid = {
        'classifier__n_estimators': [100, 200],
        'classifier__max_depth': [10, 20, None],
        'classifier__min_samples_split': [2, 5],
        'classifier__min_samples_leaf': [1, 2]
    }
    
    print("Searching hyperparameters...")
    grid_search = GridSearchCV(
        pipeline, 
        param_grid, 
        cv=5, 
        scoring='roc_auc',
        n_jobs=-1,
        verbose=1
    )
    grid_search.fit(X_train, y_train)
    
    print(f"\nBest parameters: {grid_search.best_params_}")
    print(f"Best CV ROC-AUC: {grid_search.best_score_:.4f}")
    
    return grid_search.best_estimator_


def evaluate_model(model, X_test, y_test, model_name: str = "Model"):
    """
    Generate comprehensive evaluation metrics and visualizations.
    """
    print("\n" + "="*60)
    print(f"MODEL EVALUATION: {model_name}")
    print("="*60)
    
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    
    # Classification Report
    print("\n--- Classification Report ---")
    print(classification_report(y_test, y_pred, target_names=['Stay', 'Leave']))
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    print("\n--- Confusion Matrix ---")
    print(cm)
    
    # ROC-AUC
    roc_auc = roc_auc_score(y_test, y_proba)
    print(f"\nROC-AUC Score: {roc_auc:.4f}")
    
    # Visualizations
    FIGURES_PATH.mkdir(exist_ok=True)
    
    # Confusion Matrix plot
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
                xticklabels=['Stay', 'Leave'], yticklabels=['Stay', 'Leave'])
    ax.set_title(f"Confusion Matrix - {model_name}", fontsize=14, fontweight='bold')
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    plt.tight_layout()
    plt.savefig(FIGURES_PATH / f"09_confusion_matrix_{model_name.lower().replace(' ', '_')}.png", dpi=150)
    plt.close()
    
    # ROC Curve
    fpr, tpr, _ = roc_curve(y_test, y_proba)
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.4f})')
    ax.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random')
    ax.set_xlim([0.0, 1.0])
    ax.set_ylim([0.0, 1.05])
    ax.set_xlabel('False Positive Rate')
    ax.set_ylabel('True Positive Rate')
    ax.set_title(f'ROC Curve - {model_name}', fontsize=14, fontweight='bold')
    ax.legend(loc='lower right')
    plt.tight_layout()
    plt.savefig(FIGURES_PATH / f"10_roc_curve_{model_name.lower().replace(' ', '_')}.png", dpi=150)
    plt.close()
    
    print(f"\n✓ Evaluation figures saved to: {FIGURES_PATH}")
    
    return {
        'accuracy': accuracy_score(y_test, y_pred),
        'roc_auc': roc_auc,
        'confusion_matrix': cm,
        'classification_report': classification_report(y_test, y_pred, output_dict=True)
    }


def save_model(model, preprocessor=None):
    """Save the trained model and preprocessing pipeline."""
    print("\n" + "="*60)
    print("SAVING MODEL")
    print("="*60)
    
    joblib.dump(model, MODEL_PATH)
    print(f"✓ Model saved to: {MODEL_PATH}")
    
    if preprocessor:
        joblib.dump(preprocessor, PIPELINE_PATH)
        print(f"✓ Preprocessing pipeline saved to: {PIPELINE_PATH}")


def load_model():
    """Load the trained model."""
    return joblib.load(MODEL_PATH)


def get_feature_names(model):
    """Get feature names from the trained pipeline."""
    try:
        preprocessor = model.named_steps['preprocessor']
        feature_names = []
        
        # Numeric features
        if hasattr(preprocessor.transformers_[0][1], 'get_feature_names_out'):
            feature_names.extend(preprocessor.transformers_[0][2])
        else:
            feature_names.extend(preprocessor.transformers_[0][2])
        
        # Categorical features (one-hot encoded)
        cat_encoder = preprocessor.transformers_[1][1]
        cat_features = cat_encoder.get_feature_names_out(preprocessor.transformers_[1][2])
        feature_names.extend(cat_features)
        
        return feature_names
    except:
        return None


def compare_models_visualization(results_without_smote, results_with_smote, eval_without, eval_with):
    """
    Create visualization comparing model performance with and without SMOTE.
    """
    FIGURES_PATH.mkdir(exist_ok=True)
    
    print("\n" + "="*60)
    print("MODEL COMPARISON: With vs Without SMOTE")
    print("="*60)
    
    # Comparison data
    metrics = ['Accuracy', 'ROC-AUC', 'Precision (Leave)', 'Recall (Leave)', 'F1 (Leave)']
    
    # Extract metrics
    # Helper to safely get metrics
    def get_metrics(report):
        leave_metrics = report.get('Leave', {'precision': 0, 'recall': 0, 'f1-score': 0})
        return [
            leave_metrics.get('precision', 0),
            leave_metrics.get('recall', 0),
            leave_metrics.get('f1-score', 0)
        ]

    without_smote = [
        eval_without['accuracy'],
        eval_without['roc_auc']
    ] + get_metrics(eval_without['classification_report'])
    
    with_smote = [
        eval_with['accuracy'],
        eval_with['roc_auc']
    ] + get_metrics(eval_with['classification_report'])
    
    # Create comparison bar chart
    x = np.arange(len(metrics))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(12, 6))
    bars1 = ax.bar(x - width/2, without_smote, width, label='Without SMOTE', color='#3498db', alpha=0.8)
    bars2 = ax.bar(x + width/2, with_smote, width, label='With SMOTE', color='#e74c3c', alpha=0.8)
    
    ax.set_xlabel('Metrics')
    ax.set_ylabel('Score')
    ax.set_title('Model Performance Comparison: With vs Without SMOTE', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, rotation=15, ha='right')
    ax.legend()
    ax.set_ylim(0, 1.1)
    
    # Add value labels on bars
    for bar in bars1:
        height = bar.get_height()
        ax.annotate(f'{height:.3f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=9)
    
    for bar in bars2:
        height = bar.get_height()
        ax.annotate(f'{height:.3f}',
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 3), textcoords="offset points",
                    ha='center', va='bottom', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(FIGURES_PATH / "12_smote_comparison.png", dpi=150)
    plt.close()
    
    # Print comparison table
    print("\n--- Performance Comparison ---")
    print(f"{'Metric':<20} {'Without SMOTE':<15} {'With SMOTE':<15} {'Improvement':<15}")
    print("-" * 65)
    for metric, wo, w in zip(metrics, without_smote, with_smote):
        improvement = ((w - wo) / wo * 100) if wo != 0 else 0
        sign = "+" if improvement >= 0 else ""
        print(f"{metric:<20} {wo:<15.4f} {w:<15.4f} {sign}{improvement:.2f}%")
    
    print(f"\n✓ Comparison visualization saved to: {FIGURES_PATH}")


def main():
    """Run the complete ML pipeline with SMOTE comparison."""
    print("\n" + "="*60)
    print("RETENTIONAI - EMPLOYEE CHURN PREDICTION PIPELINE")
    print("="*60)
    
    # 1. Load data
    df = load_data()
    
    # 2. EDA
    df = explore_data(df, save_figures=True)
    
    # 3. Preprocessing
    X, y, categorical_cols, numeric_cols = preprocess_data(df)
    
    # 4. Train/Test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"\nTrain set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # 5. Create preprocessing pipeline
    preprocessor = create_preprocessing_pipeline(categorical_cols, numeric_cols)
    
    # 6. Apply SMOTE for visualization
    print("\n" + "="*60)
    print("APPLYING SMOTE FOR CLASS BALANCING")
    print("="*60)
    
    # Fit preprocessor and transform training data for SMOTE visualization
    preprocessor_fitted = create_preprocessing_pipeline(categorical_cols, numeric_cols)
    X_train_transformed = preprocessor_fitted.fit_transform(X_train)
    
    # Apply SMOTE
    smote = SMOTE(random_state=42)
    X_train_resampled, y_train_resampled = smote.fit_resample(X_train_transformed, y_train)
    
    # Visualize SMOTE effect
    visualize_smote_effect(X_train, y_train, X_train_resampled, y_train_resampled, preprocessor_fitted)
    
    # 7. Train models WITHOUT SMOTE
    print("\n" + "="*60)
    print("TRAINING MODELS WITHOUT SMOTE (BASELINE)")
    print("="*60)
    results_without_smote = train_models(X_train, X_test, y_train, y_test, preprocessor, use_smote=False)
    best_model_without_smote = optimize_model(X_train, y_train, preprocessor, use_smote=False)
    eval_without_smote = evaluate_model(best_model_without_smote, X_test, y_test, "RF_Without_SMOTE")
    
    # 8. Train models WITH SMOTE
    print("\n" + "="*60)
    print("TRAINING MODELS WITH SMOTE")
    print("="*60)
    results_with_smote = train_models(X_train, X_test, y_train, y_test, preprocessor, use_smote=True)
    best_model_with_smote = optimize_model(X_train, y_train, preprocessor, use_smote=True)
    eval_with_smote = evaluate_model(best_model_with_smote, X_test, y_test, "RF_With_SMOTE")
    
    # 9. Compare models
    compare_models_visualization(results_without_smote, results_with_smote, eval_without_smote, eval_with_smote)
    
    # 10. Select and save best model
    print("\n" + "="*60)
    print("MODEL SELECTION")
    print("="*60)
    
    # Choose model with better recall on minority class (Leave)
    recall_without = eval_without_smote['classification_report'].get('Leave', {}).get('recall', 0)
    recall_with = eval_with_smote['classification_report'].get('Leave', {}).get('recall', 0)
    
    if eval_with_smote['roc_auc'] >= eval_without_smote['roc_auc'] or recall_with > recall_without:
        best_model = best_model_with_smote
        best_eval = eval_with_smote
        model_type = "With SMOTE"
        print("✓ Selected: Model WITH SMOTE (better minority class detection)")
    else:
        best_model = best_model_without_smote
        best_eval = eval_without_smote
        model_type = "Without SMOTE"
        print("✓ Selected: Model WITHOUT SMOTE (better overall performance)")
    
    # Save the best model
    save_model(best_model)
    
    print("\n" + "="*60)
    print("PIPELINE COMPLETE!")
    print("="*60)
    print(f"\nBest Model: Random Forest {model_type}")
    print(f"Final Model Performance:")
    print(f"  - Accuracy: {best_eval['accuracy']:.4f}")
    print(f"  - ROC-AUC: {best_eval['roc_auc']:.4f}")
    print(f"  - Recall (Leave): {best_eval['classification_report'].get('Leave', {}).get('recall', 0):.4f}")
    
    return best_model, best_eval, {
        'without_smote': eval_without_smote,
        'with_smote': eval_with_smote
    }


if __name__ == "__main__":
    model, results, comparison = main()
