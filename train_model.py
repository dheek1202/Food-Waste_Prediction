import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

def main():
    print("Loading dataset...")
    try:
        df = pd.read_csv("dataset.csv")
    except FileNotFoundError:
        print("dataset.csv not found! Run generate_data.py first.")
        return

    # Features and Target
    # We'll drop Date as it's not a direct feature for predicting (though day of week is)
    # We will also drop DishName as DishID uniquely identifies it.
    
    target_col = "DishRequiredKg"
    
    # Let's consider features that are available on the day before
    features = [
        "DayOfWeek", "IsWeekend", "IsFestival", "IsHoliday", "IsExamDay", 
        "MealType", "EffectiveStudents", "DishID", "PopularityScore", 
        "IsCompulsory", "PrevDishConsumption", "PrevDishWastage"
    ]
    
    X = df[features]
    y = df[target_col]

    # Preprocessing pipelines for both numeric and categorical data
    numeric_features = ["EffectiveStudents", "DishID", "PopularityScore", "PrevDishConsumption", "PrevDishWastage"]
    numeric_transformer = Pipeline(steps=[
        ("scaler", StandardScaler())
    ])

    categorical_features = ["DayOfWeek", "IsWeekend", "IsFestival", "IsHoliday", "IsExamDay", "MealType", "IsCompulsory"]
    categorical_transformer = Pipeline(steps=[
        ("onehot", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", categorical_transformer, categorical_features),
        ]
    )

    # Append regressor to preprocessor
    # Added max_depth and min_samples_leaf to prevent overfitting to the synthetic noise
    model = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("regressor", RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1))
    ])

    print("Splitting data into train/test sets...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("Training Random Forest Regressor...")
    model.fit(X_train, y_train)

    print("Evaluating model...")
    y_pred = model.predict(X_test)
    
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Mean Absolute Error: {mae:.2f} Kg")
    print(f"R^2 Score: {r2:.4f}")

    print("Saving model pipeline to model.pkl...")
    joblib.dump(model, "model.pkl")
    print("Model saved successfully!")

if __name__ == "__main__":
    main()
