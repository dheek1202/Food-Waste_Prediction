import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Configuration
NUM_DAYS = 365
START_DATE = datetime(2023, 1, 1)
TOTAL_STUDENTS = 400

dishes = {
    "Breakfast": [
        {"id": 1, "name": "Idli", "pop": 8, "compulsory": "No", "kg_per_serving": 0.1},
        {"id": 2, "name": "Dosa", "pop": 9, "compulsory": "No", "kg_per_serving": 0.12},
        {"id": 3, "name": "Poha", "pop": 6, "compulsory": "No", "kg_per_serving": 0.08},
        {"id": 4, "name": "Tea/Coffee", "pop": 10, "compulsory": "Yes", "kg_per_serving": 0.015}, # Powder weight
    ],
    "Lunch": [
        {"id": 5, "name": "Rice", "pop": 7, "compulsory": "Yes", "kg_per_serving": 0.1},
        {"id": 6, "name": "Dal", "pop": 8, "compulsory": "Yes", "kg_per_serving": 0.05},
        {"id": 7, "name": "Chapati", "pop": 7, "compulsory": "Yes", "kg_per_serving": 0.06},
        {"id": 8, "name": "Mix Veg", "pop": 5, "compulsory": "No", "kg_per_serving": 0.15},
    ],
    "Dinner": [
        {"id": 9, "name": "Chicken Curry", "pop": 10, "compulsory": "No", "kg_per_serving": 0.15},
        {"id": 10, "name": "Paneer Masala", "pop": 9, "compulsory": "No", "kg_per_serving": 0.15},
        {"id": 11, "name": "Rice", "pop": 7, "compulsory": "Yes", "kg_per_serving": 0.1},
        {"id": 12, "name": "Chapati", "pop": 7, "compulsory": "Yes", "kg_per_serving": 0.06},
        {"id": 13, "name": "Dal Tadka", "pop": 8, "compulsory": "Yes", "kg_per_serving": 0.05},
    ]
}

data = []

for i in range(NUM_DAYS):
    current_date = START_DATE + timedelta(days=i)
    day_name = current_date.strftime("%A")
    is_weekend = "Yes" if day_name in ["Saturday", "Sunday"] else "No"
    
    # Randomly assign festival, holiday, exam days
    is_festival = "Yes" if random.random() < 0.03 else "No"
    is_holiday = "Yes" if random.random() < 0.05 else "No"
    is_exam_day = "Yes" if random.random() < 0.05 else "No"
    
    # Calculate absences and extra students
    base_leave = random.randint(10, 50)
    leave_count = base_leave
    if is_holiday == "Yes" or is_festival == "Yes":
        leave_count += random.randint(50, 150)
    
    event_impact = 0
    if is_festival == "Yes":
        event_impact = random.randint(50, 100) # Guests might come
        
    effective_students = TOTAL_STUDENTS - leave_count + event_impact
    
    for meal_type, meal_dishes in dishes.items():
        # Let's say we serve 2-3 random dishes per meal from the list, or all of them.
        # For simplicity, we serve all dishes for that meal type.
        for dish in meal_dishes:
            # Expected Servings Logic
            if dish["compulsory"] == "Yes":
                expected_servings = effective_students
            else:
                expected_servings = int(effective_students * (dish["pop"] / 10.0))
            
            # Add some randomness to servings
            actual_servings = max(0, expected_servings + random.randint(-20, 20))
            
            # Dish Required Kg Target
            target_kg = actual_servings * dish["kg_per_serving"]
            
            # Prev wastage and consumption (simulated)
            prev_consumption = actual_servings * 0.9 + random.randint(-5, 5) # Past consumption is approx same
            prev_wastage = max(0, actual_servings - prev_consumption) * dish["kg_per_serving"]

            data.append({
                "Date": current_date.strftime("%Y-%m-%d"),
                "DayOfWeek": day_name,
                "IsWeekend": is_weekend,
                "IsFestival": is_festival,
                "IsHoliday": is_holiday,
                "IsExamDay": is_exam_day,
                "MealType": meal_type,
                "LeaveCount": leave_count,
                "EventImpactStudents": event_impact,
                "EffectiveStudents": effective_students,
                "DishID": dish["id"],
                "DishName": dish["name"],
                "PopularityScore": dish["pop"],
                "IsCompulsory": dish["compulsory"],
                "PrevDishConsumption": round(prev_consumption * dish["kg_per_serving"], 2),
                "PrevDishWastage": round(prev_wastage, 2),
                "DishRequiredKg": round(target_kg, 2)
            })

df = pd.DataFrame(data)
df.to_csv("dataset.csv", index=False)
print("Synthetic dataset generated: dataset.csv")
