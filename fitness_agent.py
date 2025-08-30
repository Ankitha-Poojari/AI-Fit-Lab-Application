# fitness_agent.py
import os
import openai
import numpy as np
import matplotlib.pyplot as plt
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv('OPENAI_API_KEY')

# ---------------- BMI + Weight Calculations ---------------- #

def calculate_ideal_weight(gender, height_cm):
    target_bmi = 22.5
    height_m = height_cm / 100
    return round(target_bmi * height_m ** 2, 1)

def calculate_bmi(weight, height_cm):
    height_m = height_cm / 100
    return round(weight / (height_m ** 2), 1)

def get_bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal weight"
    elif bmi < 30:
        return "Overweight"
    elif bmi < 35:
        return "Moderately Obese"
    else:
        return "Severely Obese"

def calculate_weight_to_lose(current_weight, ideal_weight):
    return round(max(current_weight - ideal_weight, 0), 1)

def calculate_weekly_calorie_deficit(current_weight, ideal_weight, weeks=12):
    weight_to_lose = current_weight - ideal_weight
    if weight_to_lose <= 0:
        return 0
    total_deficit = weight_to_lose * 7700
    return round(total_deficit / weeks)

# ---------------- Weight Loss Projection Chart ---------------- #

def plot_weight_loss_projection(start_weight, ideal_weight, weeks=12):
    weight_to_lose = start_weight - ideal_weight
    if weight_to_lose <= 0:
        return None

    MAX_WEEKLY_LOSS = 0.9
    weekly_loss = min(weight_to_lose / weeks, MAX_WEEKLY_LOSS)

    weeks_arr = np.arange(1, weeks + 1)
    variations = np.random.uniform(-0.2, 0.2, size=len(weeks_arr))
    plateau_factor = 1 - (weeks_arr / (weeks * 2))
    weekly_losses = weekly_loss * plateau_factor

    cumulative_loss = np.cumsum(weekly_losses) + variations
    weight_arr = start_weight - cumulative_loss
    weight_arr = np.maximum(weight_arr, ideal_weight)

    fig, ax = plt.subplots(figsize=(6, 4))  # Compact size
    ax.plot(weeks_arr, weight_arr, marker='o', color='orange', label='Projected Weight')
    ax.axhline(y=ideal_weight, color='green', linestyle='--', alpha=0.5, label='Goal Weight')
    ax.set_title("📉 Weight Loss Over 12 Weeks", pad=12)
    ax.set_xlabel("Week")
    ax.set_ylabel("Weight (kg)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    ax.text(0.02, 0.98, f"Max weekly loss: {MAX_WEEKLY_LOSS}kg",
            transform=ax.transAxes, fontsize=7, alpha=0.6,
            verticalalignment='top')

    return fig

# ---------------- OpenAI Plan Generation ---------------- #

def ask_openai(prompt):
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=1024,
    )
    return response.choices[0].message["content"].strip()

def generate_nutrition_plan(profile):
    ideal_weight = calculate_ideal_weight(profile['gender'], profile['height'])
    is_veg = "non" not in profile['diet'].lower()

    prompt = f"""Create a 7-day personalized Indian meal plan with 4 meals/day (Breakfast, Lunch, Snack, Dinner).
Age: {profile['age']}, Gender: {profile['gender']}, Weight: {profile['weight']} kg, Height: {profile['height']} cm,
Activity Level: {profile['activity_level']}, Goal: {profile['goal']}, Dietary Preference: {profile['diet']},
Medical Conditions: {profile['medical_conditions']}, Ideal Weight: {ideal_weight} kg.

Use home-style Indian foods and portion sizes like 2 rotis, 1 bowl dal, etc.
{"Exclude all non-veg food." if is_veg else "Include chicken, fish, eggs occasionally in meals."}
"""

    return ask_openai(prompt)

def generate_workout_plan(profile):
    prompt = f"""Create a 7-day home workout plan for:
- Goal: {profile['goal']}
- Activity Level: {profile['activity_level']}
- Medical Conditions: {profile['medical_conditions']}
Include beginner-friendly daily routines and rest days.
"""
    return ask_openai(prompt)

def answer_fitness_question(question):
    return ask_openai(f"Answer this fitness question in detail: {question}")

# ---------------- AI-Powered Food Analyzer ---------------- #

def get_custom_food_analysis(food_description):
    prompt = f"""
I want you to act as a food nutritionist and weight loss coach.

User Input: "{food_description}"

Your tasks:
1. Analyze the food:
   - Estimate total calories, proteins, fats, carbohydrates, fiber, vitamins, and minerals.
   - List the main nutritional benefits.
   - Mention if it lacks any major nutrients.

2. Improve the Recipe:
   - Suggest 1–3 ingredients that would improve both taste and nutrition.

3. Weight Loss Guidance:
   - If user mentions weight loss, suggest a suitable serving size and explain why.

Display the nutrient breakdown as a table with columns: Nutrient, Amount, Unit, Main Sources.
Then, give bullet-point tips in simple, clear language.
    """
    return ask_openai(prompt)