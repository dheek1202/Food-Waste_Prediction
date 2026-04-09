from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pandas as pd
import joblib
from datetime import datetime, timedelta
import os

app = Flask(__name__)
CORS(app)

# Load the trained model
MODEL_PATH = "model.pkl"
try:
    model = joblib.load(MODEL_PATH)
except:
    print(f"Error loading {MODEL_PATH}. Make sure to run train_model.py first.")
    model = None

# Dish definitions matching generate_data.py
dishes = [
    {"id": 1, "name": "Idli", "pop": 8, "compulsory": "No", "meal": "Breakfast", "kg_per_serving": 0.1, "ingredients": {"Rice (Kg)": 0.07, "Urad Dal (Kg)": 0.03}},
    {"id": 2, "name": "Dosa", "pop": 9, "compulsory": "No", "meal": "Breakfast", "kg_per_serving": 0.12, "ingredients": {"Rice (Kg)": 0.09, "Urad Dal (Kg)": 0.03}},
    {"id": 3, "name": "Poha", "pop": 6, "compulsory": "No", "meal": "Breakfast", "kg_per_serving": 0.08, "ingredients": {"Beaten Rice (Kg)": 0.06, "Peanuts (Kg)": 0.01, "Onions/Spices (Kg)": 0.01}},
    {"id": 4, "name": "Tea/Coffee", "pop": 10, "compulsory": "Yes", "meal": "Breakfast", "kg_per_serving": 0.015, "ingredients": {"Milk (L)": 0.05, "Tea/Coffee Powder (Kg)": 0.015, "Sugar (Kg)": 0.02}},
    {"id": 5, "name": "Rice", "pop": 7, "compulsory": "Yes", "meal": "Lunch", "kg_per_serving": 0.1, "ingredients": {"Raw Rice (Kg)": 0.1}},
    {"id": 6, "name": "Dal", "pop": 8, "compulsory": "Yes", "meal": "Lunch", "kg_per_serving": 0.05, "ingredients": {"Toor Dal (Kg)": 0.04, "Tomato/Onion (Kg)": 0.01}},
    {"id": 7, "name": "Chapati", "pop": 7, "compulsory": "Yes", "meal": "Lunch", "kg_per_serving": 0.06, "ingredients": {"Wheat Flour (Kg)": 0.06}},
    {"id": 8, "name": "Mix Veg", "pop": 5, "compulsory": "No", "meal": "Lunch", "kg_per_serving": 0.15, "ingredients": {"Mixed Vegetables (Kg)": 0.12, "Spices/Oil (Kg)": 0.03}},
    {"id": 9, "name": "Chicken Curry", "pop": 10, "compulsory": "No", "meal": "Dinner", "kg_per_serving": 0.15, "ingredients": {"Chicken (Kg)": 0.12, "Onion/Tomato (Kg)": 0.02, "Spices (Kg)": 0.01}},
    {"id": 10, "name": "Paneer Masala", "pop": 9, "compulsory": "No", "meal": "Dinner", "kg_per_serving": 0.15, "ingredients": {"Paneer (Kg)": 0.10, "Onion/Tomato Gravy (Kg)": 0.04, "Spices (Kg)": 0.01}},
    {"id": 11, "name": "Rice", "pop": 7, "compulsory": "Yes", "meal": "Dinner", "kg_per_serving": 0.1, "ingredients": {"Raw Rice (Kg)": 0.1}},
    {"id": 12, "name": "Chapati", "pop": 7, "compulsory": "Yes", "meal": "Dinner", "kg_per_serving": 0.06, "ingredients": {"Wheat Flour (Kg)": 0.06}},
    {"id": 13, "name": "Dal Tadka", "pop": 8, "compulsory": "Yes", "meal": "Dinner", "kg_per_serving": 0.05, "ingredients": {"Toor Dal (Kg)": 0.04, "Spices/Ghee (Kg)": 0.01}},
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/menu", methods=["GET"])
def get_menu():
    # Return tomorrow's menu grouped by meal type
    date_str = request.args.get("date")
    if not date_str:
        date_obj = datetime.now() + timedelta(days=1)
    else:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")

    menu = {"Breakfast": [], "Lunch": [], "Dinner": []}
    for d in dishes:
        menu[d["meal"]].append({
            "id": d["id"],
            "name": d["name"],
            "meal": d["meal"]
        })
    
    return jsonify({"date": date_obj.strftime("%Y-%m-%d"), "menu": menu})

@app.route("/api/predict", methods=["POST"])
def predict():
    if model is None:
        return jsonify({"error": "Model not loaded"}), 500

    data = request.json
    dish_id = data.get("dish_id")
    date_str = data.get("date")
    
    # Get Dish Info
    dish_info = next((d for d in dishes if d["id"] == dish_id), None)
    if not dish_info:
        return jsonify({"error": "Invalid dish ID"}), 400
        
    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    day_of_week = date_obj.strftime("%A")
    is_weekend = "Yes" if day_of_week in ["Saturday", "Sunday"] else "No"
    
    # These would normally come from an admin input or DB. For now, we mock.
    is_festival = data.get("is_festival", "No")
    is_holiday = data.get("is_holiday", "No")
    is_exam_day = data.get("is_exam_day", "No")
    total_students = 400
    leave_count = data.get("leave_count", 0)
    event_impact = 0
    effective_students = total_students - leave_count + event_impact
    
    # Mock prior data (you could query this from an actual DB)
    prev_consumption = effective_students * 0.8 * dish_info["kg_per_serving"]
    prev_wastage = effective_students * 0.1 * dish_info["kg_per_serving"]

    # Construct feature set matching the model
    feature_dict = {
        "DayOfWeek": [day_of_week],
        "IsWeekend": [is_weekend],
        "IsFestival": [is_festival],
        "IsHoliday": [is_holiday],
        "IsExamDay": [is_exam_day],
        "MealType": [dish_info["meal"]],
        "EffectiveStudents": [effective_students],
        "DishID": [dish_info["id"]],
        "PopularityScore": [dish_info["pop"]],
        "IsCompulsory": [dish_info["compulsory"]],
        "PrevDishConsumption": [prev_consumption],
        "PrevDishWastage": [prev_wastage]
    }
    
    input_df = pd.DataFrame(feature_dict)
    
    # Predict DishRequiredKg
    predicted_kg = model.predict(input_df)[0]
    predicted_kg = max(0, predicted_kg) # Prevent negative values
    
    # Convert to servings
    predicted_servings = int(predicted_kg / dish_info["kg_per_serving"])
    
    # Calculate exact ingredients
    calculated_ingredients = {}
    for ingredient, proportion in dish_info["ingredients"].items():
        calculated_ingredients[ingredient] = round(predicted_servings * proportion, 2)
        
    return jsonify({
        "dish_name": dish_info["name"],
        "predicted_kg": round(predicted_kg, 2),
        "predicted_servings": predicted_servings,
        "ingredients": calculated_ingredients,
        "effective_students": effective_students,
        "meal": dish_info["meal"]
    })

if __name__ == "__main__":
    # Ensure static and template folders exist although error will be thrown earlier if they don't
    app.run(debug=True, port=5000)
