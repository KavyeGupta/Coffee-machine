import copy
import time
import streamlit as st
from menu import Menu, resources as INITIAL_RESOURCES

st.set_page_config(
    page_title="BrewLab — Coffee Machine",
    page_icon="☕",
    layout="wide",
)

# Initialize session state
if "resources" not in st.session_state:
    st.session_state.resources = copy.deepcopy(INITIAL_RESOURCES)
if "machine_on" not in st.session_state:
    st.session_state.machine_on = True
if "selected_drink" not in st.session_state:
    st.session_state.selected_drink = "espresso"
if "cash_inserted" not in st.session_state:
    st.session_state.cash_inserted = 0.0
if st.session_state.pop("reset_cash", False):
    st.session_state.cash_inserted = 0.0
if "status_msg" not in st.session_state:
    st.session_state.status_msg = ("info", "Welcome! Choose a drink, insert money, and brew.")
if "orders" not in st.session_state:
    st.session_state.orders = []

RESOURCE_MAX = {"water": 300, "milk": 200, "coffee": 100}
RESOURCE_UNIT = {"water": "ml", "milk": "ml", "coffee": "g"}
DRINK_ICONS = {"espresso": "☕", "latte": "🥛", "cappuccino": "🤎"}


def missing_ingredients(drink_name: str) -> list[str]:
    """Return any ingredients that do not have enough stock for the drink."""
    needed = Menu[drink_name]["ingredients"]
    return [
        item for item, amount in needed.items()
        if st.session_state.resources.get(item, 0) < amount
    ]


def brew_drink(drink_name: str, money_given: float) -> None:
    """Validate payment, deduct ingredients, update money, and record order."""
    drink = Menu[drink_name]
    cost = drink["cost"]
    missing = missing_ingredients(drink_name)

    if missing:
        st.session_state.status_msg = (
            "error",
            f"Sorry, not enough {', '.join(missing)}. Please refill the machine.",
        )
        return

    if money_given < cost:
        st.session_state.status_msg = (
            "warning",
            f"You gave ${money_given:.2f}, but {drink_name.title()} costs ${cost:.2f}. Please add more!",
        )
        return

    with st.spinner(f"Brewing your {drink_name}..."):
        time.sleep(1.0)

    for item, amount in drink["ingredients"].items():
        st.session_state.resources[item] -= amount
    st.session_state.resources["money"] += cost

    change = money_given - cost
    change_text = f" Here is your change of ${change:.2f}!" if change > 0 else ""
    st.session_state.status_msg = (
        "success",
        f"Here is your {drink_name}! ☕ Enjoy!{change_text} Have a good day :)",
    )
    st.session_state.orders.insert(0, f"{DRINK_ICONS.get(drink_name, '☕')} {drink_name.title()} — ${cost:.2f}")
    st.session_state.reset_cash = True


# --- Header & Controls ---
top_left, top_right = st.columns([3, 2])
with top_left:
    st.title("☕ BrewLab Coffee Machine")
    st.caption("100% Python + Streamlit powered by your `menu.py`")

with top_right:
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("🔄 Refill", use_container_width=True, disabled=not st.session_state.machine_on):
            for k in ("water", "milk", "coffee"):
                st.session_state.resources[k] = INITIAL_RESOURCES[k]
            st.session_state.status_msg = ("info", "Water, milk, and coffee tanks refilled to 100%!")
            st.rerun()
    with c2:
        power_label = "🟢 ON" if st.session_state.machine_on else "🔴 OFF"
        if st.button(f"Power: {power_label}", use_container_width=True):
            st.session_state.machine_on = not st.session_state.machine_on
            msg = "Machine is online!" if st.session_state.machine_on else "Shutting down the machine..."
            kind = "info" if st.session_state.machine_on else "warning"
            st.session_state.status_msg = (kind, msg)
            st.rerun()
    with c3:
        if st.button("🧹 Reset All", use_container_width=True):
            st.session_state.resources = copy.deepcopy(INITIAL_RESOURCES)
            st.session_state.orders = []
            st.session_state.reset_cash = True
            st.session_state.status_msg = ("info", "Machine reset to factory defaults.")
            st.rerun()

# Status Banner
msg_kind, msg_text = st.session_state.status_msg
getattr(st, msg_kind)(msg_text)

if not st.session_state.machine_on:
    st.stop()

# --- Main Layout ---
left_col, right_col = st.columns([1.25, 1], gap="large")

with left_col:
    st.subheader("1. Choose Your Drink")
    drink_cols = st.columns(len(Menu))
    for idx, (name, info) in enumerate(Menu.items()):
        missing = missing_ingredients(name)
        is_selected = st.session_state.selected_drink == name
        with drink_cols[idx]:
            with st.container(border=True):
                st.markdown(f"### {DRINK_ICONS.get(name, '☕')} {name.title()}")
                st.markdown(f"**${info['cost']:.2f}**")
                ing_lines = " · ".join(
                    f"{k}: {v}{RESOURCE_UNIT[k]}" for k, v in info["ingredients"].items()
                )
                st.caption(ing_lines)
                if missing:
                    st.error(f"Out of {', '.join(missing)}")
                if st.button(
                    "Selected ✓" if is_selected else "Select",
                    key=f"select_{name}",
                    type="primary" if is_selected else "secondary",
                    use_container_width=True,
                    disabled=bool(missing),
                ):
                    st.session_state.selected_drink = name
                    st.rerun()

    st.divider()
    selected = st.session_state.selected_drink
    selected_cost = Menu[selected]["cost"]
    st.subheader(f"2. Insert Payment — {selected.title()} (${selected_cost:.2f})")

    qc1, qc2, qc3, qc4, qc5 = st.columns(5)
    for col, amt in zip((qc1, qc2, qc3, qc4), (0.5, 1.0, 2.0, 5.0)):
        with col:
            if st.button(f"+${amt:.2f}", use_container_width=True):
                st.session_state.cash_inserted = round(st.session_state.cash_inserted + amt, 2)
                st.rerun()
    with qc5:
        if st.button("Clear", use_container_width=True):
            st.session_state.cash_inserted = 0.0
            st.rerun()

    cash_input = st.number_input(
        "Amount inserted ($)",
        min_value=0.0,
        step=0.25,
        format="%.2f",
        key="cash_inserted",
    )

    if st.button("☕ Pay & Brew Coffee", type="primary", use_container_width=True):
        brew_drink(selected, cash_input)
        st.rerun()

with right_col:
    st.subheader("📊 Machine Report & Resources")
    res = st.session_state.resources

    st.metric("Money Earned", f"${res['money']:.2f}")

    for item in ("water", "milk", "coffee"):
        current = res[item]
        maximum = RESOURCE_MAX[item]
        pct = max(0.0, min(1.0, current / maximum))
        st.write(f"**{item.title()}**: {current}{RESOURCE_UNIT[item]} / {maximum}{RESOURCE_UNIT[item]}")
        st.progress(pct)

    with st.expander("🧾 Recent Orders", expanded=True):
        if st.session_state.orders:
            for order in st.session_state.orders[:5]:
                st.write(f"- {order}")
        else:
            st.caption("No drinks brewed yet.")
