import copy
import time
import streamlit as st
from menu import Menu, resources as INITIAL_RESOURCES

st.set_page_config(
    page_title="BrewLab — Coffee Vending Machine",
    page_icon="☕",
    layout="wide",
)

# --- Cute Rounded Vending Machine Styling ---
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 3.2rem;
        padding-bottom: 2rem;
        max-width: 1180px;
    }

    /* Cute pill-shaped tactile 3D buttons */
    .stButton > button {
        border-radius: 999px !important;
        font-weight: 600 !important;
        padding: 0.55rem 1.1rem !important;
        transition: transform 0.12s ease, box-shadow 0.15s ease, background-color 0.2s ease !important;
        border: 1.5px solid rgba(255, 224, 194, 0.2) !important;
        box-shadow: 0 3px 0 rgba(0, 0, 0, 0.45) !important;
    }
    .stButton > button:hover:not(:disabled) {
        transform: translateY(-1px);
        box-shadow: 0 5px 0 rgba(0, 0, 0, 0.5) !important;
    }
    .stButton > button:active:not(:disabled) {
        transform: translateY(2px) !important;
        box-shadow: 0 1px 0 rgba(0, 0, 0, 0.45) !important;
    }

    /* Warm caramel/crema primary buttons instead of harsh red */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #e29548, #c47228) !important;
        color: #1c1008 !important;
        border-color: #f4b775 !important;
    }
    .stButton > button[kind="primary"]:hover:not(:disabled) {
        background: linear-gradient(135deg, #eea458, #d47f32) !important;
    }

    /* Rounded drink cards */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 20px !important;
        transition: transform 0.15s ease, border-color 0.2s ease;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-2px);
    }

    /* Vending code badge */
    .vending-code {
        display: inline-block;
        font-family: 'Courier New', monospace;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 2px 10px;
        border-radius: 999px;
        background: rgba(240, 192, 109, 0.18);
        color: #f0c06d;
        border: 1px solid rgba(240, 192, 109, 0.35);
        margin-bottom: 4px;
    }

    /* OLED Vending Display */
    .oled-display {
        background: #07140f;
        border: 2.5px solid #253d34;
        border-radius: 18px;
        padding: 14px 20px;
        font-family: 'Courier New', monospace;
        color: #5ef2b6;
        box-shadow: inset 0 3px 14px rgba(0, 0, 0, 0.8);
        margin-bottom: 1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 16px;
        flex-wrap: wrap;
    }
    .oled-label {
        font-size: 0.72rem;
        letter-spacing: 0.12em;
        opacity: 0.7;
        text-transform: uppercase;
        margin-bottom: 3px;
    }
    .oled-text {
        font-size: 1rem;
        font-weight: 600;
    }
    .oled-credit {
        background: rgba(94, 242, 182, 0.1);
        border: 1px solid rgba(94, 242, 182, 0.3);
        border-radius: 12px;
        padding: 8px 14px;
        text-align: right;
    }

    /* Dispenser Window */
    .brew-stage {
        background: radial-gradient(circle at 50% 35%, #322620, #140f0c 85%);
        border: 2px solid rgba(255, 224, 194, 0.18);
        border-radius: 22px;
        padding: 22px 16px 14px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: flex-end;
        min-height: 230px;
        position: relative;
        overflow: hidden;
        margin-bottom: 0.8rem;
        box-shadow: inset 0 10px 30px rgba(0, 0, 0, 0.6);
    }
    .spout-head {
        width: 86px;
        height: 16px;
        background: linear-gradient(180deg, #75706d, #3a3533);
        border-radius: 0 0 12px 12px;
        margin-bottom: 6px;
    }
    .steam-row {
        display: flex;
        gap: 10px;
        height: 24px;
        margin-bottom: 4px;
    }
    .steam {
        width: 6px;
        height: 20px;
        border-radius: 999px;
        background: rgba(255, 245, 235, 0.45);
        filter: blur(2px);
        animation: rise 1.8s infinite ease-in-out;
    }
    .steam:nth-child(2) { animation-delay: 0.4s; }
    .steam:nth-child(3) { animation-delay: 0.8s; }
    @keyframes rise {
        0%, 100% { transform: translateY(4px) scaleX(0.9); opacity: 0.2; }
        50% { transform: translateY(-8px) scaleX(1.2); opacity: 0.75; }
    }
    .cup {
        width: 96px;
        height: 76px;
        background: #f7efe7;
        border-radius: 8px 8px 28px 28px;
        position: relative;
        overflow: hidden;
        box-shadow: inset -10px 0 16px rgba(0,0,0,0.14), 0 8px 18px rgba(0,0,0,0.45);
        display: flex;
        align-items: flex-end;
        justify-content: center;
    }
    .cup-fill {
        width: 100%;
        background: linear-gradient(180deg, #8b4a1e, #3a1c0a);
        transition: height 0.8s ease;
        position: relative;
    }
    .cup-crema {
        height: 7px;
        width: 100%;
        background: linear-gradient(90deg, #c97f39, #ebae67, #c97f39);
    }
    .cup-tag {
        position: absolute;
        bottom: 10px;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #fff6ed;
        text-shadow: 0 1px 3px rgba(0,0,0,0.75);
    }
    .saucer {
        width: 126px;
        height: 9px;
        background: linear-gradient(180deg, #e7ded3, #b8aba0);
        border-radius: 0 0 14px 14px;
        margin-top: 2px;
    }
    .change-tray {
        background: #1b1613;
        border: 1.5px dashed rgba(240, 192, 109, 0.35);
        border-radius: 14px;
        padding: 10px 14px;
        text-align: center;
        font-size: 0.88rem;
        color: #f0c06d;
        margin-bottom: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Session State ---
if "resources" not in st.session_state:
    st.session_state.resources = copy.deepcopy(INITIAL_RESOURCES)
if "machine_on" not in st.session_state:
    st.session_state.machine_on = True
if "selected_drink" not in st.session_state:
    st.session_state.selected_drink = "espresso"
if "cash_inserted" not in st.session_state:
    st.session_state.cash_inserted = 0.0
if "reset_cash" not in st.session_state:
    st.session_state.reset_cash = False
if st.session_state.pop("reset_cash", False):
    st.session_state.cash_inserted = 0.0
if "oled_state" not in st.session_state:
    st.session_state.oled_state = ("READY", "Pick a drink code (A1–A3), insert coins, and vend!")
if "last_brewed" not in st.session_state:
    st.session_state.last_brewed = None
if "last_change" not in st.session_state:
    st.session_state.last_change = 0.0
if "orders" not in st.session_state:
    st.session_state.orders = []

RESOURCE_MAX = {"water": 300, "milk": 200, "coffee": 100}
RESOURCE_UNIT = {"water": "ml", "milk": "ml", "coffee": "g"}
DRINK_META = {
    "espresso": {"code": "A1", "icon": "☕", "note": "Rich, bold single shot"},
    "latte": {"code": "A2", "icon": "🥛", "note": "Smooth espresso & steamed milk"},
    "cappuccino": {"code": "A3", "icon": "🤎", "note": "Balanced espresso, milk & foam"},
}


def missing_ingredients(drink_name: str) -> list[str]:
    needed = Menu[drink_name]["ingredients"]
    return [
        item for item, amount in needed.items()
        if st.session_state.resources.get(item, 0) < amount
    ]


def vend_drink(drink_name: str, money_given: float, sugar: str) -> None:
    drink = Menu[drink_name]
    cost = drink["cost"]
    missing = missing_ingredients(drink_name)

    if missing:
        st.session_state.oled_state = (
            "OUT OF STOCK",
            f"Not enough {', '.join(missing)}. Press Refill!",
        )
        st.toast(f"Out of {', '.join(missing)}!", icon="⚠️")
        return

    if money_given < cost:
        short_by = cost - money_given
        st.session_state.oled_state = (
            "INSERT COINS",
            f"Need ${short_by:.2f} more for {drink_name.title()}.",
        )
        st.toast(f"Insert ${short_by:.2f} more!", icon="🪙")
        return

    progress_bar = st.progress(0, text="Dropping cup...")
    steps = [
        (25, "Dropping cup into dispenser..."),
        (50, f"Grinding {drink['ingredients']['coffee']}g beans..."),
        (75, f"Brewing {drink_name} ({sugar})..."),
        (100, "Done! Grab your cup from the tray."),
    ]
    for pct, label in steps:
        progress_bar.progress(pct, text=label)
        time.sleep(0.3)
    progress_bar.empty()

    for item, amount in drink["ingredients"].items():
        st.session_state.resources[item] -= amount
    st.session_state.resources["money"] += cost

    change = round(money_given - cost, 2)
    st.session_state.last_brewed = drink_name
    st.session_state.last_change = change
    st.session_state.oled_state = (
        "VEND COMPLETE",
        f"Enjoy your {drink_name} ({sugar})! ☕ Have a great day :)",
    )
    st.session_state.orders.insert(
        0,
        {"drink": drink_name.title(), "sugar": sugar, "cost": cost, "change": change},
    )
    st.session_state.reset_cash = True
    st.toast(f"{drink_name.title()} vended! ☕", icon="✅")


# --- Header ---
head_l, head_r = st.columns([2.8, 2.2])
with head_l:
    st.title("☕ BrewLab Vending Machine")
    st.caption("100% Python + Streamlit • Cute Interactive Coffee Bar")

with head_r:
    b1, b2, b3 = st.columns(3)
    with b1:
        if st.button("🔄 Refill", use_container_width=True, disabled=not st.session_state.machine_on):
            for k in ("water", "milk", "coffee"):
                st.session_state.resources[k] = INITIAL_RESOURCES[k]
            st.session_state.oled_state = ("REFILLED", "All ingredient tanks are full!")
            st.toast("Tanks refilled!", icon="🔄")
            st.rerun()
    with b2:
        power_text = "🟢 ON" if st.session_state.machine_on else "🔴 OFF"
        if st.button(power_text, use_container_width=True):
            st.session_state.machine_on = not st.session_state.machine_on
            st.session_state.oled_state = (
                ("READY", "Machine online! Pick a drink code.")
                if st.session_state.machine_on
                else ("POWER OFF", "Shutting down the machine...")
            )
            st.rerun()
    with b3:
        if st.button("🧹 Reset", use_container_width=True):
            st.session_state.resources = copy.deepcopy(INITIAL_RESOURCES)
            st.session_state.orders = []
            st.session_state.last_brewed = None
            st.session_state.last_change = 0.0
            st.session_state.reset_cash = True
            st.session_state.oled_state = ("READY", "Machine reset to factory defaults.")
            st.rerun()

# OLED Display with live Credit counter
oled_title, oled_msg = st.session_state.oled_state
st.markdown(
    f"""
    <div class="oled-display">
      <div>
        <div class="oled-label">STATUS // {oled_title}</div>
        <div class="oled-text">{oled_msg}</div>
      </div>
      <div class="oled-credit">
        <div class="oled-label">CREDIT</div>
        <div class="oled-text">${st.session_state.cash_inserted:.2f}</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.machine_on:
    st.warning("Machine is powered OFF. Click **🔴 OFF** above to turn it back on.")
    st.stop()

# --- Main Machine Body ---
left_col, right_col = st.columns([1.35, 1], gap="large")

with left_col:
    st.subheader("1. Select Beverage")
    drink_cols = st.columns(len(Menu))
    for idx, (name, info) in enumerate(Menu.items()):
        missing = missing_ingredients(name)
        is_selected = st.session_state.selected_drink == name
        meta = DRINK_META.get(name, {"code": f"A{idx+1}", "icon": "☕", "note": ""})

        with drink_cols[idx]:
            with st.container(border=True):
                st.markdown(f'<span class="vending-code">{meta["code"]}</span>', unsafe_allow_html=True)
                st.markdown(f"### {meta['icon']} {name.title()}")
                st.markdown(f"**${info['cost']:.2f}** · {meta['note']}")
                ing_text = " | ".join(
                    f"{k}: {v}{RESOURCE_UNIT[k]}" for k, v in info["ingredients"].items()
                )
                st.caption(ing_text)
                if missing:
                    st.error(f"Out of {', '.join(missing)}")
                if st.button(
                    "Selected ✓" if is_selected else f"Pick {meta['code']}",
                    key=f"pick_{name}",
                    type="primary" if is_selected else "secondary",
                    use_container_width=True,
                    disabled=bool(missing),
                ):
                    st.session_state.selected_drink = name
                    st.session_state.oled_state = (
                        f"CODE {meta['code']} // {name.upper()}",
                        f"Price: ${info['cost']:.2f}. Drop coins below!",
                    )
                    st.rerun()

    sugar_choice = st.radio(
        "Sugar Level",
        ["No Sugar", "1 Cube 🍬", "2 Cubes 🍬🍬"],
        horizontal=True,
    )

    st.divider()
    selected = st.session_state.selected_drink
    selected_cost = Menu[selected]["cost"]
    st.subheader(f"2. Coin & Cash Slot — {selected.title()} (${selected_cost:.2f})")

    c_cols = st.columns(6)
    coin_buttons = [
        ("🪙 25¢", 0.25),
        ("🪙 50¢", 0.50),
        ("💵 $1", 1.00),
        ("💵 $2", 2.00),
        ("💵 $5", 5.00),
    ]
    for col, (label, amt) in zip(c_cols[:5], coin_buttons):
        with col:
            if st.button(label, use_container_width=True):
                st.session_state.cash_inserted = round(st.session_state.cash_inserted + amt, 2)
                st.rerun()
    with c_cols[5]:
        if st.button("↩️ Return", use_container_width=True):
            if st.session_state.cash_inserted > 0:
                st.toast(f"Returned ${st.session_state.cash_inserted:.2f}!", icon="🪙")
            st.session_state.cash_inserted = 0.0
            st.rerun()

    cash_input = st.number_input(
        "Or type custom amount ($)",
        min_value=0.0,
        step=0.25,
        format="%.2f",
        key="cash_inserted",
    )

    if st.button("☕ Vend My Coffee!", type="primary", use_container_width=True):
        vend_drink(selected, cash_input, sugar_choice)
        st.rerun()

with right_col:
    # Visual Dispenser Window
    cup_fill_pct = "76%" if st.session_state.last_brewed else "0%"
    cup_tag = st.session_state.last_brewed or ""
    steam_html = (
        '<div class="steam-row"><span class="steam"></span><span class="steam"></span><span class="steam"></span></div>'
        if st.session_state.last_brewed
        else '<div class="steam-row"></div>'
    )
    st.markdown(
        f"""
        <div class="brew-stage">
          <div class="spout-head"></div>
          {steam_html}
          <div class="cup">
            <div class="cup-fill" style="height: {cup_fill_pct};">
              <div class="cup-crema"></div>
            </div>
            <span class="cup-tag">{cup_tag}</span>
          </div>
          <div class="saucer"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.last_change > 0:
        st.markdown(
            f'<div class="change-tray">🪙 Change Tray: <b>${st.session_state.last_change:.2f}</b> ready to collect!</div>',
            unsafe_allow_html=True,
        )

    if st.session_state.last_brewed:
        if st.button("🖐️ Take Your Coffee", use_container_width=True):
            st.toast(f"Enjoy your {st.session_state.last_brewed}!", icon="☕")
            st.session_state.last_brewed = None
            st.session_state.last_change = 0.0
            st.session_state.oled_state = ("READY", "Pick a drink code (A1–A3), insert coins, and vend!")
            st.rerun()

    tab_tanks, tab_orders = st.tabs(["📊 Resource Report", "🧾 Order History"])

    with tab_tanks:
        res = st.session_state.resources
        m1, m2 = st.columns(2)
        m1.metric("Money Earned", f"${res['money']:.2f}")
        m2.metric("Drinks Vended", len(st.session_state.orders))

        for item in ("water", "milk", "coffee"):
            current = res[item]
            maximum = RESOURCE_MAX[item]
            pct = max(0.0, min(1.0, current / maximum))
            st.write(f"**{item.title()}**: {current}{RESOURCE_UNIT[item]} / {maximum}{RESOURCE_UNIT[item]}")
            st.progress(pct)

    with tab_orders:
        if st.session_state.orders:
            for idx, order in enumerate(st.session_state.orders[:10], start=1):
                change_str = f" · change ${order['change']:.2f}" if order["change"] > 0 else ""
                st.write(f"{idx}. **{order['drink']}** ({order['sugar']}) — ${order['cost']:.2f}{change_str}")
        else:
            st.caption("No drinks vended yet.")
