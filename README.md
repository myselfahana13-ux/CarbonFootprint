
# 🌍 Personal Carbon Footprint Simulator

# CarbonFootprint
This is a Carbon Footprint measurement tool.
An interactive web app that uses machine learning to estimate a person's monthly carbon footprint from everyday habits, then ranks the lifestyle changes that would reduce it the most.

**Live demo:** https://carbonfootprint-hqk4.onrender.com/

<img width="1430" height="816" alt="Screenshot 2026-12-14 at 12 35 04 PM" src="https://github.com/user-attachments/assets/940b5949-7a36-4bfe-a624-fc2cf03394c4" />
<img width="1437" height="746" alt="Screenshot 2026-12-14 at 12 36 07 PM" src="https://github.com/user-attachments/assets/405b2695-1edc-4aa8-857c-903df6281f0e" />
<img width="1434" height="807" alt="Screenshot 2026-12-14 at 12 35 48 PM" src="https://github.com/user-attachments/assets/c1247282-b49b-4e5f-8136-6c7e248b8546" />
<img width="1413" height="781" alt="Screenshot 2026-12-14 at 12 35 36 PM" src="https://github.com/user-attachments/assets/8a8594c2-808c-4dca-90d1-928ca8d4f25f" />
<img width="1087" height="802" alt="Screenshot 2026-12-14 at 12 35 22 PM" src="https://github.com/user-attachments/assets/3ad37c26-eb1a-4934-baec-fefc80971d54" />


## Problem Statement
Most people have no idea how much their everyday choices (commuting, flying, diet, shopping, waste) contribute to their carbon footprint, or which change would matter most. This project predicts an individual's monthly emissions from lifestyle inputs and lets users test "what-if" changes to see the effect instantly.

## Features
- **Footprint prediction:** enter your habits and get an estimate in kg CO₂ per month and tonnes per year, with a Low / Average / High label relative to the dataset.
- **Top changes:** a what-if engine tests realistic changes (drive 25% less, fly less, switch vehicle type, change diet, buy fewer clothes, reduce waste) and ranks them by the savings the model predicts for that specific person.
- **What-if lab:** change several habits at once and see the new footprint and yearly saving.
- **Eco-friendly tips:** practical, sustainable alternatives for each habit.
- **Model insight:** feature importance chart showing what drives emissions.
- **No external APIs:** everything runs from a saved model file.

## Dataset
- **Source:** Kaggle, "Individual Carbon Footprint Calculation" (`Carbon_Emission.csv`)
- **Size:** 10,000 rows, 20 columns
- **Target:** `CarbonEmission` (kg CO₂ per month)
- **Note:** the data appears synthetic (near-perfectly balanced categories, some unrealistic ranges), so predictions are estimates for learning and awareness, not official carbon accounting.

### Features used
Vehicle monthly distance (km), air travel frequency, vehicle type (missing values filled with `none`), new clothes per month, waste bags per week, waste bag size, heating energy source, monthly grocery bill, diet, main transport.

### Columns dropped
- **Body Type, Sex:** personal traits, not changeable habits.
- **How Often Shower, Social Activity, Energy efficiency, TV/PC hours, Internet hours:** very low importance and/or unrealistic ranges.
- **Recycling, Cooking_With:** stored as text lists; planned for a future version.

## Methodology
1. **EDA and cleaning:** checked distributions, missing values and duplicates; the target is right-skewed.
2. **Preprocessing:** `ColumnTransformer` with `StandardScaler` for numeric columns and `OneHotEncoder` for categorical columns, wrapped in a scikit-learn `Pipeline` with the model.
3. **Models compared:** Linear Regression (baseline), Random Forest, Gradient Boosting (scikit-learn `HistGradientBoostingRegressor`), evaluated on an 80/20 hold-out split.
4. **Validation:** 5-fold cross-validation for the best model.
5. **Explainability:** permutation importance on the full pipeline.
6. **What-if engine:** for one user, change a single habit to a realistic value, re-predict, and rank the savings (one best option per habit).

## Results
| Model | R² | MAE (kg) | RMSE (kg) |
|---|---|---|---|
| Linear Regression | 0.845 | 301 | 400.6 |
| Random Forest | 0.863 | 288 | 377.0 |
| **Gradient Boosting** | **0.882** | **266** | **348.8** |

Gradient Boosting was selected as the final model. Cross-validated R² stayed stable across folds (about 0.87 to 0.89), with mild overfitting (train R² about 0.93).

**Key finding:** vehicle distance, air travel frequency and vehicle type dominate the footprint, so travel choices matter far more than diet or shopping in this data.

## Tech Stack
Python, pandas, NumPy, scikit-learn, joblib, Streamlit (HTML/CSS for styling), deployed on Render.

## Project Structure
```
carbon-footprint-simulator/
├── data/                       # Carbon_Emission.csv (optional to commit)
├── models/
│   ├── model.pkl               # trained pipeline (preprocessing + model)
│   └── feature_importance.csv
├── src/
│   └── whatif.py               # what-if suggestion engine
├── preprocess.ipynb            # EDA, preprocessing, model comparison
├── app.py                      # Streamlit app
├── requirements.txt
└── README.md
```

## Run Locally
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deployment
Deployed as a web service on Render.
- **Build command:** `pip install -r requirements.txt`
- **Start command:** `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`
- The scikit-learn version in `requirements.txt` must match the version used to train `model.pkl`.

## Limitations
- The dataset looks synthetic, so results are estimates, not measured emissions.
- Input ranges are limited to the ranges seen in training; tree models cannot extrapolate beyond them.
- Each suggested saving is estimated on its own; combined changes do not add up exactly.
- Emission factors vary by country and change over time.

## Future Scope
- Add Recycling and Cooking_With features after cleaning the list columns.
- SHAP explanations for individual predictions.
- Monthly tracking and goal setting.
- Localize suggestions for Indian lifestyles and energy sources.
- Retrain on real survey data.

## Author
Ahana, B.Sc. Data Science
