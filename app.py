import pandas as pd
import streamlit as st
import joblib
from pathlib import Path

from src.whatif import suggest_changes

st.set_page_config(page_title="Carbon Footprint Simulator", page_icon="🌍", layout="wide")

BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "models" / "model.pkl"
IMPORTANCE_PATH = BASE_DIR / "models" / "feature_importance.csv"

# Reference values from the training data (CarbonEmission, kg CO2 per month)
DATASET_AVG = 2269
LOW_LIMIT = 1538     # 25th percentile
HIGH_LIMIT = 2768    # 75th percentile

AIR_OPTIONS = ["never", "rarely", "frequently", "very frequently"]
VEHICLE_OPTIONS = ["none", "petrol", "diesel", "hybrid", "lpg", "electric"]
TRANSPORT_OPTIONS = ["private", "public", "walk/bicycle"]
BAG_SIZE_OPTIONS = ["small", "medium", "large", "extra large"]
HEATING_OPTIONS = ["electricity", "natural gas", "wood", "coal"]
DIET_OPTIONS = ["omnivore", "pescatarian", "vegetarian", "vegan"]

# Eco-friendly tips, grouped by habit. Keys for the first six match the habits in src/whatif.py
TIPS = {
    "Driving": [
        "Combine errands into one trip instead of several short ones.",
        "Carpool or use public transport for your regular commute.",
        "Keep tyres inflated and the vehicle serviced; it cuts fuel use.",
        "Walk or cycle for short trips, and work from home when you can.",
    ],
    "Flying": [
        "Take a train or bus for shorter routes.",
        "Prefer direct flights, and combine trips instead of flying often.",
        "Use video calls instead of travelling for meetings.",
    ],
    "Vehicle type": [
        "When replacing a vehicle, consider a hybrid or electric one.",
        "If you rarely drive, car-share or rent instead of owning.",
    ],
    "Diet": [
        "Try meat-free days and swap red meat for plant proteins.",
        "Buy local and seasonal produce where possible.",
        "Plan meals to reduce food waste.",
    ],
    "Clothes": [
        "Buy second-hand or swap clothes with friends.",
        "Repair and reuse before replacing.",
        "Choose durable pieces over fast fashion.",
    ],
    "Waste": [
        "Compost kitchen waste and recycle properly.",
        "Carry a reusable bag and bottle.",
        "Avoid single-use plastics and over-packaged products.",
    ],
    "Heating": [
        "Improve insulation and seal draughts.",
        "Lower the thermostat by 1°C and use timers.",
        "Move to a cleaner heating source when you can.",
    ],
}

ICONS = {
    "Driving": "🚗", "Flying": "✈️", "Vehicle type": "🔋", "Diet": "🥗",
    "Clothes": "👕", "Waste": "♻️", "Heating": "🔥",
}


@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)


def footprint_level(value):
    if value < LOW_LIMIT:
        return "Low", "#2e7d32"
    if value <= HIGH_LIMIT:
        return "Average", "#f9a825"
    return "High", "#c62828"


model = load_model()

# ---------- Styling ----------
st.markdown(
    """
    <style>
    .hero {text-align: center; padding: 0.5rem 0 1rem 0;}
    .hero h1 {font-size: 2.4rem; margin-bottom: 0.2rem;}
    .hero p {opacity: 0.75; margin: 0;}
    .result-card {
        padding: 1.6rem; border-radius: 18px; text-align: center;
        background: linear-gradient(135deg, rgba(46,125,50,0.18), rgba(33,150,243,0.14));
        border: 1px solid rgba(128,128,128,0.25);
    }
    .result-card .label {opacity: 0.75; margin: 0;}
    .result-card .number {font-size: 3.2rem; font-weight: 800; margin: 0.2rem 0;}
    .result-card .unit {font-size: 1.1rem; font-weight: 500; opacity: 0.7;}
    .badge {
        display: inline-block; padding: 0.25rem 1rem; border-radius: 999px;
        color: white; font-weight: 600;
    }
    .tip-card {
        padding: 1rem 1.2rem; border-radius: 12px; margin-bottom: 0.8rem;
        border-left: 6px solid #2e7d32; background: rgba(46,125,50,0.10);
    }
    .tip-card .small {opacity: 0.8; font-size: 0.92rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>🌍 Personal Carbon Footprint Simulator</h1>
        <p>Estimate your monthly footprint, then see which habits to change first.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Inputs (sidebar) ----------
st.sidebar.header("Your monthly habits")
st.sidebar.caption("Type a value in each box. Ranges match the data the model was trained on.")

distance = st.sidebar.number_input("Vehicle distance per month (km)", min_value=0, max_value=9999,
                                   value=800, step=10)
air = st.sidebar.selectbox("How often do you fly?", AIR_OPTIONS)
vehicle = st.sidebar.selectbox("Vehicle type", VEHICLE_OPTIONS)
transport = st.sidebar.selectbox("Main transport", TRANSPORT_OPTIONS)
clothes = st.sidebar.number_input("New clothes per month", min_value=0, max_value=50,
                                  value=5, step=1)
bags = st.sidebar.number_input("Waste bags per week", min_value=1, max_value=7,
                               value=3, step=1)
bag_size = st.sidebar.selectbox("Waste bag size", BAG_SIZE_OPTIONS)
heating = st.sidebar.selectbox("Heating energy source", HEATING_OPTIONS)
grocery = st.sidebar.number_input("Monthly grocery bill", min_value=50, max_value=299,
                                  value=170, step=5)
diet = st.sidebar.selectbox("Diet", DIET_OPTIONS)

# Same column names as in training
user = {
    "Vehicle Monthly Distance Km": int(distance),
    "Frequency of Traveling by Air": air,
    "Vehicle Type": vehicle,
    "How Many New Clothes Monthly": int(clothes),
    "Waste Bag Weekly Count": int(bags),
    "Waste Bag Size": bag_size,
    "Heating Energy Source": heating,
    "Monthly Grocery Bill": int(grocery),
    "Diet": diet,
    "Transport": transport,
}

base = model.predict(pd.DataFrame([user]))[0]

tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 My footprint", "💡 How to reduce it", "🧪 What-if lab", "📈 What drives it"]
)

# ---------- Tab 1: result ----------
with tab1:
    level, color = footprint_level(base)
    st.markdown(
        f"""
        <div class="result-card">
            <p class="label">Estimated monthly footprint</p>
            <p class="number">{base:,.0f} <span class="unit">kg CO₂</span></p>
            <span class="badge" style="background:{color};">{level} footprint</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

    diff = (base - DATASET_AVG) / DATASET_AVG * 100
    c1, c2, c3 = st.columns(3)
    c1.metric("Per year", f"{base * 12 / 1000:,.1f} tonnes CO₂")
    c2.metric("Dataset average", f"{DATASET_AVG:,} kg / month")
    c3.metric("You vs average", f"{base:,.0f} kg", delta=f"{diff:+.0f}%", delta_color="inverse")

    chart_df = pd.DataFrame(
        {"kg CO₂ per month": [base, DATASET_AVG]}, index=["You", "Dataset average"]
    )
    st.bar_chart(chart_df)
    st.caption(
        "Low, Average and High are relative to the training dataset "
        "(below the 25th percentile, in between, above the 75th percentile)."
    )

# ---------- Tab 2: suggestions and eco tips ----------
with tab2:
    st.subheader("Your biggest opportunities")
    _, top = suggest_changes(model, user)

    if not top:
        st.success("Nice! None of the changes we test would lower your footprint further.")
    for i, s in enumerate(top, 1):
        icon = ICONS.get(s["habit"], "🌱")
        tip = TIPS[s["habit"]][0]
        st.markdown(
            f"""
            <div class="tip-card">
                <b>#{i} {icon} {s['text']}</b><br>
                Saves about <b>{s['saving']:,.0f} kg CO₂</b> per month
                (about {s['saving'] * 12 / 1000:.1f} tonnes per year).<br>
                <span class="small">Tip: {tip}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    if top:
        st.caption(
            "Each saving is estimated on its own. Combining several changes will not "
            "add up exactly, so try them together in the What-if lab."
        )

    st.subheader("More ways to help the planet")
    for habit, tips in TIPS.items():
        with st.expander(f"{ICONS[habit]} {habit}"):
            for t in tips:
                st.markdown(f"- {t}")

# ---------- Tab 3: what-if lab ----------
with tab3:
    st.subheader("Try your own changes")
    st.write("Change the habits below and see the new footprint straight away.")

    col_a, col_b = st.columns(2)
    with col_a:
        cut = st.number_input("Reduce vehicle distance by (%)", min_value=0, max_value=100,
                              value=0, step=5)
        new_air = st.selectbox("Flying", AIR_OPTIONS, index=AIR_OPTIONS.index(air))
        new_vehicle = st.selectbox("Vehicle", VEHICLE_OPTIONS, index=VEHICLE_OPTIONS.index(vehicle))
        new_diet = st.selectbox("Diet ", DIET_OPTIONS, index=DIET_OPTIONS.index(diet))
    with col_b:
        new_heating = st.selectbox("Heating", HEATING_OPTIONS, index=HEATING_OPTIONS.index(heating))
        new_clothes = st.number_input("New clothes per month ", min_value=0, max_value=50,
                                      value=int(clothes), step=1)
        new_bags = st.number_input("Waste bags per week ", min_value=1, max_value=7,
                                   value=int(bags), step=1)

    new_user = {
        **user,
        "Vehicle Monthly Distance Km": int(round(distance * (1 - cut / 100))),
        "Frequency of Traveling by Air": new_air,
        "Vehicle Type": new_vehicle,
        "Diet": new_diet,
        "Heating Energy Source": new_heating,
        "How Many New Clothes Monthly": int(new_clothes),
        "Waste Bag Weekly Count": int(new_bags),
    }
    new_pred = model.predict(pd.DataFrame([new_user]))[0]
    saving = base - new_pred

    m1, m2, m3 = st.columns(3)
    m1.metric("Current", f"{base:,.0f} kg CO₂")
    m2.metric("With your changes", f"{new_pred:,.0f} kg CO₂",
              delta=f"{-saving:+,.0f} kg", delta_color="inverse")
    m3.metric("Saved per year", f"{saving * 12 / 1000:,.1f} tonnes")

# ---------- Tab 4: model insight ----------
with tab4:
    st.subheader("What drives the footprint?")
    if IMPORTANCE_PATH.exists():
        importance = pd.read_csv(IMPORTANCE_PATH, index_col=0).iloc[:, 0].sort_values(ascending=False)
        st.bar_chart(importance)
        st.caption("Permutation importance: how much the model's R² drops when a habit is shuffled.")
    else:
        st.info("Run the feature importance step in the notebook to create models/feature_importance.csv.")

    st.subheader("About the model")
    a1, a2, a3 = st.columns(3)
    a1.metric("Model", "Gradient Boosting")
    a2.metric("Test R²", "0.88")
    a3.metric("Average error", "about 267 kg")
    st.caption(
        "Trained on a Kaggle carbon-emission dataset that appears to be synthetic. "
        "Treat results as estimates for awareness, not official carbon accounting."
    )