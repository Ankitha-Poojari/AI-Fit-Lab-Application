# app.py
import streamlit as st
from dotenv import load_dotenv
import os
from fpdf import FPDF
from io import BytesIO
import matplotlib.pyplot as plt

from fitness_agent import (
    generate_nutrition_plan,
    generate_workout_plan,
    answer_fitness_question,
    calculate_ideal_weight,
    calculate_bmi,
    get_bmi_category,
    calculate_weight_to_lose,
    calculate_weekly_calorie_deficit,
    plot_weight_loss_projection,
    get_custom_food_analysis
)
from database import save_profile, get_profile

load_dotenv()
st.set_page_config(page_title="The AI FitLab App", layout="wide")
st.title("🌟 The AI FitLab – Train Smart. Eat Smarter.")

# ---------------------- Calorie & Nutrition Analyzer ----------------------

st.markdown("---")
st.markdown("### 🧪 Calorie and Nutrition Tracker !!")

user_food_input = st.text_input("🍔 Enter your favorite food:")
serving_size = st.slider("⚖️ Choose your portion ", 10, 200, 100, step=10)

if st.button("Count the Calories 🍔") and user_food_input:
    with st.spinner("🧪 Breaking down the calories..."):
        result = get_custom_food_analysis(user_food_input)

    st.markdown(f"### Serving Size: {serving_size}% of standard portion")
    st.markdown(result.replace("per serving", f"{serving_size}% serving"), unsafe_allow_html=True)

# ---------------------- AI CHATBOT ----------------------

st.markdown("---")
st.markdown("### 🔥 Curious About Fitness? Just Ask Me!")
user_question = st.text_input("💬 What's on your fitness mind today?")
if st.button("🤖 Unleash the AI Power!") and user_question:
    with st.spinner("Thinking..."):
        ai_answer = answer_fitness_question(user_question)
    st.success(ai_answer)

# ---------------------- PDF GENERATOR ----------------------
def create_pdf(profile, ideal_weight, bmi, bmi_category, weight_to_lose, nutrition_plan, workout_plan):
    def clean_text(text):
        return text.encode("latin-1", "ignore").decode("latin-1")

    nutrition_plan = clean_text(nutrition_plan)
    workout_plan = clean_text(workout_plan)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=10)

    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, "AI Assistant Fitness Report", ln=True, align='C')

    pdf.set_font("Arial", '', 12)
    pdf.ln(10)
    pdf.multi_cell(0, 10, clean_text(f"""User Profile Summary:

- Age: {profile['age']}
- Gender: {profile['gender']}
- Weight: {profile['weight']} kg
- Height: {profile['height']} cm
- Activity Level: {profile['activity_level']}
- Goal: {profile['goal']}
- Dietary Preference: {profile['diet'] or 'Not specified'}
- Medical Conditions: {profile['medical_conditions'] or 'None'}
- Target Ideal Body Weight (IBW): {ideal_weight} kg
- BMI: {bmi} — {bmi_category}
"""))

    if weight_to_lose > 0:
        pdf.multi_cell(0, 10, clean_text(f"You need to lose approximately {weight_to_lose} kg to reach your ideal weight."))
    elif bmi < 18.5:
        pdf.multi_cell(0, 10, "You are underweight. Consider a healthy weight gain strategy.")
    else:
        pdf.multi_cell(0, 10, "You're within a healthy weight range. Great job!")

    pdf.ln(5)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Nutrition Plan", ln=True)

    pdf.set_font("Arial", '', 11)
    pdf.multi_cell(0, 10, nutrition_plan)

    pdf.ln(5)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "7-Day Workout Plan", ln=True)

    pdf.set_font("Arial", '', 11)
    pdf.multi_cell(0, 10, workout_plan)

    pdf_bytes = pdf.output(dest='S').encode('latin-1')
    buffer = BytesIO(pdf_bytes)
    buffer.seek(0)
    return buffer

# ---------------------- EXISTING USER ----------------------

st.sidebar.header("🔁 Existing User")
existing_user = st.sidebar.text_input("Enter your username to reload your plan")

if st.sidebar.button("Load My Plan"):
    profile = get_profile(existing_user)
    if profile:
        with st.spinner("Loading your saved plan..."):
            ideal_weight = calculate_ideal_weight(profile['gender'], profile['height'])
            bmi = calculate_bmi(profile['weight'], profile['height'])
            bmi_category = get_bmi_category(bmi)
            weight_to_lose = calculate_weight_to_lose(profile['weight'], ideal_weight)
            nutrition_plan = generate_nutrition_plan(profile)
            workout_plan = generate_workout_plan(profile)

        st.markdown("### 🧠 OpenAI Regenerated Fitness Plan")
        st.markdown(f"<h2 style='color:#2E8B57; font-size: 38px;'>🏋️ Ideal Weight: <b>{ideal_weight} kg</b></h2>", unsafe_allow_html=True)
        st.markdown(f"<h2 style='color:#DC143C; font-size: 32px;'>📊 BMI: <b>{bmi}</b> — <i>{bmi_category}</i></h2>", unsafe_allow_html=True)

        if weight_to_lose > 0:
            st.markdown(f"<h3 style='color:#B22222; font-size: 26px;'>You need to lose <b>{weight_to_lose} kg</b> to reach your ideal weight.</h3>", unsafe_allow_html=True)
            weekly_deficit = calculate_weekly_calorie_deficit(profile['weight'], ideal_weight)
            st.markdown(f"<h2 style='color:#FF8C00;'>🔥 Maintain a weekly deficit of <b>{weekly_deficit} kcal</b> to reach your goal in 12 weeks.</h2>", unsafe_allow_html=True)
            chart = plot_weight_loss_projection(profile['weight'], ideal_weight)
            if chart: st.pyplot(chart)
        elif bmi < 18.5:
            st.markdown(f"<h3 style='color:#1E90FF; font-size: 26px;'>You are underweight. Consider a healthy weight gain strategy.</h3>", unsafe_allow_html=True)
        else:
            st.markdown(f"<h3 style='color:#228B22; font-size: 26px;'>✅ You're within a healthy weight range.</h3>", unsafe_allow_html=True)

        st.markdown("### 🧍 Meet Your Health Stats ")
        st.markdown(f"""
- Age: {profile['age']}  
- Gender: {profile['gender']}  
- Weight: {profile['weight']} kg  
- Height: {profile['height']} cm  
- Activity Level: {profile['activity_level']}  
- Goal: {profile['goal']}  
- Dietary Preference: {profile['diet'] or 'Not specified'}  
- Medical Conditions: {profile['medical_conditions'] or 'None'}  
- Target Ideal Body Weight (IBW): {ideal_weight} kg
""")

        st.subheader("🍽️ Your Power-Packed Meal Plan")
        st.write(nutrition_plan)

        st.subheader("💥 7 Days of Power Moves!")
        st.write(workout_plan)

        if nutrition_plan and workout_plan:
            pdf_buffer = create_pdf(profile, ideal_weight, bmi, bmi_category, weight_to_lose, nutrition_plan, workout_plan)
            st.download_button("📥 Download My Full Fitness Plan (PDF)", data=pdf_buffer, file_name=f"{existing_user}_fitness_plan.pdf", mime="application/pdf", key="download_existing_user")
    else:
        st.error("User not found. Please create your profile first.")

# ---------------------- NEW USER ----------------------

st.sidebar.markdown("---")
st.sidebar.header("📝 New User - Create Your Profile")
username = st.sidebar.text_input("New Username")
age = st.sidebar.number_input("Age", 10, 100)
gender = st.sidebar.selectbox("Gender", ["Male", "Female", "Other"])
weight = st.sidebar.number_input("Weight (kg)", 30, 200)
height = st.sidebar.number_input("Height (cm)", 100, 250)
activity_level = st.sidebar.selectbox("Activity Level", ["Sedentary", "Lightly Active", "Moderately Active", "Very Active", "Extra Active"])
goal = st.sidebar.selectbox("Goal", ["Weight Loss", "Muscle Gain", "Fitness Maintenance"])

diet_option = st.sidebar.selectbox("Select Dietary Preference", ["🥗 Vegetarian", "🍗 Non-Vegetarian", "📝 Other"])
custom_diet = ""
if "Other" in diet_option:
    custom_diet = st.sidebar.text_input("Enter your custom dietary preference (e.g. Vegan, Keto, Jain, etc.)")
diet = custom_diet if "Other" in diet_option else diet_option.replace("🥗 ", "").replace("🍗 ", "")

medical_conditions = st.sidebar.text_input("Medical Conditions (optional)")

if st.sidebar.button("Submit & Generate Plan"):
    profile = {
        "age": age,
        "gender": gender,
        "weight": weight,
        "height": height,
        "activity_level": activity_level,
        "goal": goal,
        "diet": diet,
        "medical_conditions": medical_conditions
    }
    save_profile(username, profile)

    
    with st.spinner("💡 Crafting your smart fitness blueprint..."):
        ideal_weight = calculate_ideal_weight(gender, height)
        bmi = calculate_bmi(weight, height)
        bmi_category = get_bmi_category(bmi)
        weight_to_lose = calculate_weight_to_lose(weight, ideal_weight)
        nutrition_plan = generate_nutrition_plan(profile)
        workout_plan = generate_workout_plan(profile)

    st.markdown("### 🧠 OpenAI Generated Fitness Plan")
    st.markdown(f"<h2 style='color:#2E8B57; font-size: 38px;'>🏋️ Ideal Weight: <b>{ideal_weight} kg</b></h2>", unsafe_allow_html=True)
    st.markdown(f"<h2 style='color:#DC143C; font-size: 32px;'>📊 BMI: <b>{bmi}</b> — <i>{bmi_category}</i></h2>", unsafe_allow_html=True)

    if weight_to_lose > 0:
        st.markdown(f"<h3 style='color:#B22222; font-size: 26px;'>You need to lose <b>{weight_to_lose} kg</b> to reach your ideal weight.</h3>", unsafe_allow_html=True)
        weekly_deficit = calculate_weekly_calorie_deficit(weight, ideal_weight)
        st.markdown(f"<h4 style='color:#FF8C00;'>🔥 Maintain a weekly deficit of <b>{weekly_deficit} kcal</b> to reach your goal in 12 weeks (3months).</h4>", unsafe_allow_html=True)
        chart = plot_weight_loss_projection(weight, ideal_weight)
        if chart: st.pyplot(chart)
    elif bmi < 18.5:
        st.markdown(f"<h3 style='color:#1E90FF; font-size: 26px;'>You are underweight. Consider a healthy weight gain strategy.</h3>", unsafe_allow_html=True)
    else:
        st.markdown(f"<h3 style='color:#228B22; font-size: 26px;'>✅ You're within a healthy weight range.</h3>", unsafe_allow_html=True)

    st.markdown("### 👤 User Profile Summary")
    st.markdown(f"""
- Age: {profile['age']}  
- Gender: {profile['gender']}  
- Weight: {profile['weight']} kg  
- Height: {profile['height']} cm  
- Activity Level: {profile['activity_level']}  
- Goal: {profile['goal']}  
- Dietary Preference: {profile['diet'] or 'Not specified'}  
- Medical Conditions: {profile['medical_conditions'] or 'None'}  
- Target Ideal Body Weight (IBW): {ideal_weight} kg
""")

    st.subheader("🥗 Nutrition Plan")
    st.write(nutrition_plan)

    st.subheader("📆 7-Day Workout Plan")
    st.write(workout_plan)

    if nutrition_plan and workout_plan:
        pdf_buffer = create_pdf(profile, ideal_weight, bmi, bmi_category, weight_to_lose, nutrition_plan, workout_plan)
        st.download_button("📥 Download My Full Fitness Plan (PDF)", data=pdf_buffer, file_name=f"{username}_fitness_plan.pdf", mime="application/pdf", key="download_new_user")
