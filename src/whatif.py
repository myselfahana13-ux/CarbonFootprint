import pandas as pd

AIR_ORDER = ["never", "rarely", "frequently", "very frequently"]
DIET_ORDER = ["omnivore", "pescatarian", "vegetarian", "vegan"]


def get_candidates(user):
    """List the realistic changes that apply to THIS user."""
    options = []   # each item: (habit, description, {column: new value})

    if user["Vehicle Monthly Distance Km"] > 0:
        options.append(("Driving", "Drive 25% less",
                        {"Vehicle Monthly Distance Km": user["Vehicle Monthly Distance Km"] * 0.75}))

    i = AIR_ORDER.index(user["Frequency of Traveling by Air"])
    if i > 0:
        options.append(("Flying", f"Fly less ('{AIR_ORDER[i]}' to '{AIR_ORDER[i-1]}')",
                        {"Frequency of Traveling by Air": AIR_ORDER[i - 1]}))

    veh = user["Vehicle Type"]
    if veh in ["petrol", "diesel", "lpg"]:
        for new in ["hybrid", "electric"]:
            options.append(("Vehicle type", f"Switch to a {new} vehicle", {"Vehicle Type": new}))
    elif veh == "hybrid":
        options.append(("Vehicle type", "Switch to an electric vehicle", {"Vehicle Type": "electric"}))

    for new in DIET_ORDER[DIET_ORDER.index(user["Diet"]) + 1:]:
        options.append(("Diet", f"Change diet to {new}", {"Diet": new}))

    if user["How Many New Clothes Monthly"] > 1:
        options.append(("Clothes", "Buy half as many new clothes",
                        {"How Many New Clothes Monthly": round(user["How Many New Clothes Monthly"] / 2)}))

    if user["Waste Bag Weekly Count"] > 1:
        options.append(("Waste", "Use one fewer waste bag per week",
                        {"Waste Bag Weekly Count": user["Waste Bag Weekly Count"] - 1}))

    return options


def suggest_changes(pipe, user, top_n=3):
    """Return (baseline footprint, top_n best changes) for one user."""
    base = pipe.predict(pd.DataFrame([user]))[0]

    best = {}   # best option for each habit
    for habit, text, change in get_candidates(user):
        new_pred = pipe.predict(pd.DataFrame([{**user, **change}]))[0]
        saving = base - new_pred
        if saving > 0 and (habit not in best or saving > best[habit]["saving"]):
            best[habit] = {"habit": habit, "text": text, "saving": saving}

    ranked = sorted(best.values(), key=lambda d: d["saving"], reverse=True)
    return base, ranked[:top_n]