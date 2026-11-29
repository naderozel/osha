import random

import streamlit as st


st.set_page_config(page_title="Little Kitchen", page_icon="🍳", layout="wide")

RECIPES = {
    "Garden Omelet": {
        "emoji": "🍳",
        "time": 8,
        "ingredients": {"Egg": 2, "Tomato": 1, "Spinach": 1},
        "steps": ["Chop", "Whisk", "Pan-fry"],
        "hint": "Prepare the vegetables, whisk the eggs, then cook gently.",
    },
    "Berry Pancakes": {
        "emoji": "🥞",
        "time": 12,
        "ingredients": {"Flour": 2, "Milk": 1, "Egg": 1, "Berry": 1},
        "steps": ["Mix", "Whisk", "Pan-fry"],
        "hint": "Make a smooth batter before adding the berries.",
    },
    "Cozy Tomato Soup": {
        "emoji": "🍲",
        "time": 15,
        "ingredients": {"Tomato": 2, "Onion": 1, "Carrot": 1},
        "steps": ["Chop", "Sauté", "Simmer"],
        "hint": "Chop the vegetables, sauté, and let everything simmer.",
    },
    "Rainbow Salad": {
        "emoji": "🥗",
        "time": 6,
        "ingredients": {"Lettuce": 2, "Tomato": 1, "Carrot": 1, "Berry": 1},
        "steps": ["Wash", "Chop", "Toss"],
        "hint": "Wash fresh produce, chop it evenly, then toss it together.",
    },
    "Mushroom Pasta": {
        "emoji": "🍝",
        "time": 14,
        "ingredients": {"Pasta": 2, "Mushroom": 2, "Onion": 1},
        "steps": ["Boil", "Chop", "Sauté"],
        "hint": "Boil the pasta while you prepare and sauté the mushrooms.",
    },
}

PRICES = {
    "Egg": 2, "Tomato": 2, "Spinach": 3, "Flour": 2, "Milk": 2,
    "Berry": 3, "Onion": 2, "Carrot": 2, "Lettuce": 2, "Pasta": 3,
    "Mushroom": 3,
}
METHODS = ["Wash", "Chop", "Whisk", "Mix", "Boil", "Sauté", "Pan-fry", "Simmer", "Toss"]


def start_game():
    """Create a fresh save when the app is first opened."""
    st.session_state.update(
        inventory={"Egg": 2, "Tomato": 1, "Spinach": 1},
        coins=18,
        reputation=0,
        cooked=0,
        best_score=0,
        history=[],
    )


def cook(recipe_name, chosen_steps):
    """Spend the recipe ingredients and return its score."""
    recipe = RECIPES[recipe_name]
    missing = [
        f"{amount - st.session_state.inventory.get(item, 0)} {item}"
        for item, amount in recipe["ingredients"].items()
        if st.session_state.inventory.get(item, 0) < amount
    ]
    if missing:
        return None, "You need " + ", ".join(missing) + " before cooking."

    for item, amount in recipe["ingredients"].items():
        st.session_state.inventory[item] -= amount

    correct = sum(
        1 for index, step in enumerate(recipe["steps"])
        if index < len(chosen_steps) and chosen_steps[index] == step
    )
    score = round(100 * correct / len(recipe["steps"]))
    bonus = random.randint(0, 5)
    score = min(100, score + bonus)
    st.session_state.reputation += score
    st.session_state.cooked += 1
    st.session_state.best_score = max(st.session_state.best_score, score)
    st.session_state.coins += 5 + score // 20
    st.session_state.history.insert(0, (recipe_name, score))
    return score, None


if "inventory" not in st.session_state:
    start_game()

st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(135deg, #fff8ed 0%, #fff1e2 100%); }
    .stApp, .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp span, .stApp li, .stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricLabel"], .stApp [data-testid="stCaptionContainer"], .stApp button, .stApp input, .stApp textarea { color: #30231d !important; }
    [data-testid="stMetric"] {
        background: #ffffffb8; padding: 14px; border-radius: 14px;
        border: 1px solid #f1dfcc;
    }
    .welcome {
        padding: 22px 26px; border-radius: 18px; color: #633d2c;
        background: linear-gradient(120deg, #ffe2b8, #ffe9db);
        margin-bottom: 16px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    "<div class='welcome'><h1>🍳 Little Kitchen</h1>"
    "<p>Cook lovely dishes, keep your pantry stocked, and become the "
    "neighborhood's favorite chef!</p></div>",
    unsafe_allow_html=True,
)

top = st.columns(4)
top[0].metric("🪙 Coins", st.session_state.coins)
top[1].metric("⭐ Reputation", st.session_state.reputation)
top[2].metric("🍽️ Dishes served", st.session_state.cooked)
top[3].metric("🏆 Best dish", f"{st.session_state.best_score}%")

RANKS = [
    (0, "New Cook"),
    (100, "Kitchen Helper"),
    (300, "Skilled Chef"),
    (600, "Master Chef"),
]
rank_floor, rank_title = RANKS[0]
for threshold, title in RANKS:
    if st.session_state.reputation >= threshold:
        rank_floor, rank_title = threshold, title
next_rank = next((entry for entry in RANKS if entry[0] > rank_floor), None)
st.markdown(f"### 👩‍🍳 Chef rank: {rank_title}")
if next_rank:
    progress = (st.session_state.reputation - rank_floor) / (next_rank[0] - rank_floor)
    st.progress(progress)
    st.caption(f"{next_rank[0] - st.session_state.reputation} reputation to {next_rank[1]}")
else:
    st.progress(1.0)
    st.caption("You've reached the highest rank. What a kitchen superstar!")

with st.sidebar:
    st.header("🧺 Pantry")
    st.caption("Your ingredients")
    for ingredient, quantity in sorted(st.session_state.inventory.items()):
        if quantity:
            st.write(f"**{ingredient}** · {quantity}")
    st.divider()
    st.subheader("Market")
    selected_ingredient = st.selectbox("Ingredient", sorted(PRICES))
    amount = st.number_input("How many?", min_value=1, max_value=5, value=1)
    total_cost = PRICES[selected_ingredient] * amount
    st.caption(f"Price: {total_cost} coins")
    if st.button("Buy ingredients", use_container_width=True):
        if st.session_state.coins >= total_cost:
            st.session_state.coins -= total_cost
            st.session_state.inventory[selected_ingredient] = (
                st.session_state.inventory.get(selected_ingredient, 0) + amount
            )
            st.success(f"Added {amount} {selected_ingredient} to your pantry!")
            st.rerun()
        else:
            st.error("Not enough coins. Cook a dish to earn more!")
    st.divider()
    if st.button("Start a fresh kitchen", use_container_width=True):
        start_game()
        st.rerun()

left, right = st.columns([1.5, 1])
with left:
    st.subheader("📖 Today's menu")
    recipe_name = st.selectbox("Choose a dish to cook", list(RECIPES))
    recipe = RECIPES[recipe_name]
    st.markdown(f"### {recipe['emoji']} {recipe_name}")
    st.write(recipe["hint"])
    details = st.columns(2)
    details[0].write(f"⏱️ About **{recipe['time']} minutes**")
    details[1].write("🌟 Earn coins and reputation")
    st.write("**Recipe ingredients**")
    ingredient_text = " · ".join(
        f"{amount} × {item}" for item, amount in recipe["ingredients"].items()
    )
    st.info(ingredient_text)
    available = all(
        st.session_state.inventory.get(item, 0) >= amount
        for item, amount in recipe["ingredients"].items()
    )
    if not available:
        missing_items = [
            item for item, amount in recipe["ingredients"].items()
            if st.session_state.inventory.get(item, 0) < amount
        ]
        st.warning("Missing: " + ", ".join(missing_items) + ". Visit the market!")

with right:
    st.subheader("👩‍🍳 Cooking station")
    st.write("Put the recipe steps in the correct order.")
    chosen_steps = []
    for index in range(len(recipe["steps"])):
        chosen_steps.append(
            st.selectbox(
                f"Step {index + 1}",
                METHODS,
                key=f"step_{recipe_name}_{index}",
                index=METHODS.index(recipe["steps"][index]),
            )
        )
    if st.button("Serve my dish ✨", type="primary", use_container_width=True):
        score, error = cook(recipe_name, chosen_steps)
        if error:
            st.error(error)
        else:
            st.session_state.last_result = (recipe_name, score)
            st.rerun()

if "last_result" in st.session_state:
    dish, score = st.session_state.last_result
    st.success(f"{RECIPES[dish]['emoji']} {dish} served! The neighbors rated it {score}%.")
    if score == 100:
        st.balloons()
    del st.session_state.last_result

st.divider()
history_col, tip_col = st.columns([1.2, 1])
with history_col:
    st.subheader("🧾 Recent orders")
    if st.session_state.history:
        for dish, score in st.session_state.history[:5]:
            st.write(f"{RECIPES[dish]['emoji']} **{dish}** — {score}%")
    else:
        st.caption("Your first customer is waiting. Pick a recipe and get cooking!")
with tip_col:
    st.subheader("💡 Kitchen tip")
    if st.session_state.history:
        last_dish, last_score = st.session_state.history[0]
        if last_score == 100:
            st.write(f"Perfect work on {last_dish}! You're a natural.")
        else:
            st.write(f"Try following each step in order for a higher score on {last_dish}.")
    else:
        st.write("Follow each recipe's steps in order to earn a top rating.")
    st.caption("Every meal earns at least 5 coins. Keep experimenting!")
