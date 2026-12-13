# streamlit_app.py
# Vibrant, modern Streamlit web interface for the AI Shopping Cart application.
# Reuses business logic from cart_operations.py and Gemini helpers from ai_assistant.py.

import html

import altair as alt
import pandas as pd
import streamlit as st

import ai_assistant
from ai_assistant import (
    analyze_cart,
    budget_recommendation,
    compare_products,
    shopping_advice,
    suggest_shopping_list,
)
from cart_operations import (
    add_product,
    apply_coupon,
    average_product_price,
    calculate_bill,
    calculate_subtotal,
    clear_cart,
    count_products,
    count_total_quantity,
    delete_product,
    export_cart_text,
    find_cheapest_product,
    find_expensive_product,
    generate_bill,
    low_quantity_products,
    search_product,
    search_product_by_name,
    sort_by_name,
    sort_by_price,
    update_price,
    update_quantity,
)

# ======================================
# FORMAL DESIGN TOKENS & PALETTES
# ======================================
THEME = {
    "navy": "#1E3A8A",
    "royal": "#1E40AF",
    "cobalt": "#2563EB",
    "sky_tint": "#EFF6FF",
    "slate_dark": "#0F172A",
    "slate_body": "#334155",
    "slate_muted": "#64748B",
    "border": "#CBD5E1",
    "emerald": "#065F46",
    "emerald_accent": "#047857",
    "emerald_tint": "#ECFDF5",
    "amber": "#B45309",
    "amber_tint": "#FFFBEB",
    "crimson": "#9F1239",
    "crimson_tint": "#FFF1F2",
}

NAV_OPTIONS = [
    "🏠 Dashboard",
    "➕ Add Product",
    "🛍️ Manage Cart",
    "💳 Billing & Coupons",
    "📊 Cart Analytics",
    "🤖 AI Assistant",
]

DEMO_CATALOG = [
    (101, "Laptop Bag", 1499.00, 1, "💼"),
    (102, "Wireless Mouse", 799.00, 1, "🖱️"),
    (103, "Mechanical Keyboard", 2899.00, 1, "⌨️"),
    (104, "USB-C Multiport Hub", 1250.00, 1, "🔌"),
    (105, "Insulated Coffee Mug", 499.00, 2, "☕"),
    (106, "Studio Headphones", 3499.00, 1, "🎧"),
]

CHART_PALETTE = [
    "#1E3A8A",
    "#1D4ED8",
    "#2563EB",
    "#0F766E",
    "#0284C7",
    "#3B82F6",
    "#475569",
    "#64748B",
]


# ======================================
# PAGE CONFIGURATION
# ======================================
st.set_page_config(
    page_title="SmartCart Studio • AI Shopping Cart",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ======================================
# SESSION STATE & CALLBACKS
# ======================================
def init_session_state():
    """Initialize all Streamlit session state keys with safe defaults."""
    defaults = {
        "cart": [],
        "coupon_code": "",
        "coupon_input": "",
        "nav_menu": NAV_OPTIONS[0],
        "ai_outputs": {},
        "confirm_clear": False,
        "last_receipt": "",
        "add_pid": 101,
        "add_name": "",
        "add_price": 499.0,
        "add_qty": 1,
        "reset_add_form": False,
        "add_feedback": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def navigate_to(page):
    """Switch active sidebar page via callback."""
    st.session_state.nav_menu = page


def set_coupon(code):
    """Apply a coupon code to session state and sync input text."""
    cleaned = code.strip().upper()
    st.session_state.coupon_code = cleaned
    st.session_state.coupon_input = cleaned


def clear_coupon():
    """Clear both active coupon code and input box."""
    st.session_state.coupon_code = ""
    st.session_state.coupon_input = ""


def load_sample_cart():
    """Populate the cart with sample items for quick exploration."""
    cart = st.session_state.cart
    for prod_id, name, price, qty, *_ in DEMO_CATALOG[:5]:
        existing = search_product(cart, prod_id)
        if existing is None:
            add_product(cart, prod_id, name, price, qty)
    st.session_state.reset_add_form = True


def confirm_and_clear_cart():
    """Clear cart and reset coupon/receipt state."""
    clear_cart(st.session_state.cart)
    clear_coupon()
    st.session_state.last_receipt = ""
    st.session_state.confirm_clear = False
    st.session_state.ai_outputs = {}
    st.session_state.reset_add_form = True


def next_suggested_id(cart):
    """Return the next unused positive integer product ID."""
    used_ids = {item[0] for item in cart}
    candidate = max(used_ids, default=100) + 1
    while candidate in used_ids:
        candidate += 1
    return candidate


def adjust_item_quantity(product_id, delta):
    """Increment or decrement product quantity cleanly while keeping qty >= 1."""
    cart = st.session_state.cart
    item = search_product(cart, product_id)
    if item is None:
        return
    new_qty = item[3] + delta
    if new_qty >= 1:
        update_quantity(cart, product_id, new_qty)


def remove_cart_item(product_id):
    """Delete a product from the cart by ID."""
    delete_product(st.session_state.cart, product_id)


def quick_add_catalog_item(prod_id, name, price, qty):
    """Add a catalog item, falling back to a fresh ID if the preset ID is taken."""
    cart = st.session_state.cart
    existing = search_product(cart, prod_id)
    target_id = prod_id
    if existing is not None and (
        existing[1] != name or round(existing[2], 2) != round(price, 2)
    ):
        target_id = next_suggested_id(cart)
    res = add_product(cart, target_id, name, price, qty)
    st.session_state.reset_add_form = True
    return res


# ======================================
# STYLING & HTML COMPONENTS
# ======================================
def inject_custom_css():
    """Inject global CSS styles for a cohesive, formal, executive interface."""
    st.html(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
}}

.stApp {{
    background: linear-gradient(180deg, #F8FAFC 0%, #F1F5F9 100%);
}}

[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #EDF2F7 0%, #F8FAFC 100%);
    border-right: 1px solid {THEME['border']};
}}

[data-testid="stSidebar"] [data-testid="stRadio"] label {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 0.45rem 0.75rem;
    margin-bottom: 0.35rem;
    transition: all 0.16s ease;
}}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
    background: {THEME['sky_tint']};
    border-color: {THEME['royal']};
    transform: translateX(2px);
}}

.stButton > button, .stDownloadButton > button, [data-testid="stPopover"] > button {{
    border-radius: 10px;
    font-weight: 600;
    transition: transform 0.14s ease, box-shadow 0.14s ease;
}}

.stButton > button:hover, .stDownloadButton > button:hover {{
    transform: translateY(-1px);
    box-shadow: 0 4px 12px rgba(30, 58, 138, 0.14);
}}

[data-testid="stVerticalBlockBorderWrapper"] {{
    background: #FFFFFF;
    border-radius: 14px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
}}

.hero-banner {{
    background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #1D4ED8 100%);
    border-radius: 18px;
    padding: 1.45rem 1.75rem;
    color: #FFFFFF;
    box-shadow: 0 10px 26px rgba(15, 23, 42, 0.16);
    margin-bottom: 1.25rem;
}}

.hero-top {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 1rem;
}}

.hero-title {{
    margin: 0;
    font-size: 1.8rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #FFFFFF;
}}

.hero-subtitle {{
    margin: 0.3rem 0 0 0;
    font-size: 0.94rem;
    color: rgba(255, 255, 255, 0.88);
}}

.hero-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem;
}}

.hero-pill {{
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.28);
    padding: 0.42rem 0.85rem;
    border-radius: 999px;
    font-size: 0.84rem;
    font-weight: 700;
    color: #FFFFFF;
}}

.kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 0.9rem;
    margin: 0.4rem 0 1rem 0;
}}

.kpi-card {{
    background: #FFFFFF;
    border-radius: 14px;
    padding: 1rem 1.15rem;
    border: 1px solid #E2E8F0;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
}}

.kpi-label {{
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: {THEME['slate_muted']};
    margin-bottom: 0.25rem;
}}

.kpi-value {{
    font-size: 1.5rem;
    font-weight: 800;
    color: {THEME['slate_dark']};
    line-height: 1.2;
}}

.kpi-sub {{
    font-size: 0.8rem;
    margin-top: 0.35rem;
    font-weight: 600;
}}

.coupon-card {{
    background: #FFFFFF;
    border: 1px solid {THEME['border']};
    border-left: 5px solid {THEME['royal']};
    border-radius: 14px;
    padding: 0.95rem 1.15rem;
    margin-bottom: 1rem;
}}

.progress-track {{
    width: 100%;
    height: 10px;
    border-radius: 999px;
    background: #E2E8F0;
    overflow: hidden;
    margin-top: 0.55rem;
}}

.progress-fill {{
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, {THEME['navy']} 0%, {THEME['cobalt']} 65%, {THEME['emerald_accent']} 100%);
}}

.section-header {{
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin: 0.35rem 0 0.9rem 0;
}}

.section-title {{
    margin: 0;
    font-size: 1.32rem;
    font-weight: 800;
    color: {THEME['slate_dark']};
}}

.badge-chip {{
    display: inline-block;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 700;
}}

.receipt-box {{
    background: #FFFFFF;
    border: 1px solid {THEME['border']};
    border-top: 5px solid {THEME['navy']};
    border-radius: 16px;
    padding: 1.25rem 1.35rem;
    box-shadow: 0 8px 22px rgba(15, 23, 42, 0.06);
}}

.receipt-total {{
    background: linear-gradient(135deg, {THEME['navy']} 0%, {THEME['emerald']} 100%);
    color: #FFFFFF;
    border-radius: 12px;
    padding: 0.95rem 1.15rem;
    margin-top: 0.85rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 800;
    font-size: 1.12rem;
}}
</style>
        """
    )


def render_hero_banner(cart):
    """Render the colorful top hero banner with live cart metrics."""
    unique_count = count_products(cart)
    total_qty = count_total_quantity(cart)
    subtotal = calculate_subtotal(cart)
    st.html(
        f"""
<div class="hero-banner">
  <div class="hero-top">
    <div>
      <h1 class="hero-title">🛒 SmartCart Studio</h1>
      <p class="hero-subtitle">Smart Shopping Cart Manager • Visual Analytics • Google Gemini AI</p>
    </div>
    <div class="hero-pills">
      <span class="hero-pill">📦 {unique_count} Products</span>
      <span class="hero-pill">🔢 {total_qty} Units</span>
      <span class="hero-pill">💰 Rs. {subtotal:,.2f}</span>
    </div>
  </div>
</div>
        """
    )


def render_kpi_cards(cards):
    """Render a responsive row of color-accented KPI cards."""
    items_html = []
    for label, value, subtitle, border_color, bg_color, text_color in cards:
        items_html.append(
            f"""
<div class="kpi-card" style="border-top: 5px solid {border_color}; background: linear-gradient(180deg, {bg_color} 0%, #FFFFFF 55%);">
  <div class="kpi-label">{html.escape(label)}</div>
  <div class="kpi-value">{html.escape(str(value))}</div>
  <div class="kpi-sub" style="color: {text_color};">{html.escape(subtitle)}</div>
</div>
            """
        )
    st.html(f'<div class="kpi-grid">{"".join(items_html)}</div>')


def render_coupon_progress(subtotal):
    """Show progress toward SAVE10 (Rs. 1,000) and SAVE20 (Rs. 5,000) coupons."""
    if subtotal >= 5000:
        pct = 100
        status = "🎉 Maximum Tier Unlocked! Use SAVE20 for 20% OFF"
    elif subtotal >= 1000:
        pct = min(100, int((subtotal / 5000) * 100))
        remaining = 5000 - subtotal
        status = (
            f"✅ SAVE10 (10% OFF) unlocked! Add Rs. {remaining:,.2f} more for SAVE20 (20% OFF)"
        )
    else:
        pct = min(100, int((subtotal / 1000) * 100))
        remaining = 1000 - subtotal
        status = f"💡 Add Rs. {remaining:,.2f} more to unlock SAVE10 (10% OFF)"

    st.html(
        f"""
<div class="coupon-card">
  <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
    <span style="font-weight:700; color:{THEME['slate_dark']};">🎟️ Coupon Eligibility Progress</span>
    <span style="font-size:0.86rem; font-weight:700; color:{THEME['royal']};">{html.escape(status)}</span>
  </div>
  <div class="progress-track">
    <div class="progress-fill" style="width:{pct}%;"></div>
  </div>
</div>
        """
    )


def render_section_header(
    title,
    badge_text,
    badge_bg=THEME["sky_tint"],
    badge_fg=THEME["royal"],
):
    """Render a consistent section header with a formal pill badge."""
    st.html(
        f"""
<div class="section-header">
  <h2 class="section-title">{html.escape(title)}</h2>
  <span class="badge-chip" style="background:{badge_bg}; color:{badge_fg};">{html.escape(badge_text)}</span>
</div>
        """
    )


def build_cart_dataframe(cart):
    """Build a structured pandas DataFrame with line totals and cart share."""
    subtotal = calculate_subtotal(cart)
    rows = []
    for item in cart:
        line_total = item[2] * item[3]
        share = (line_total / subtotal * 100) if subtotal > 0 else 0.0
        rows.append(
            {
                "ID": item[0],
                "Product": item[1],
                "Unit Price (Rs.)": float(item[2]),
                "Quantity": int(item[3]),
                "Line Total (Rs.)": float(line_total),
                "Budget Share (%)": round(share, 1),
            }
        )
    return pd.DataFrame(rows)


def render_sidebar(cart):
    """Render sidebar navigation, live cart snapshot, and safe clear control."""
    with st.sidebar:
        st.html(
            f"""
<div style="background:linear-gradient(135deg, {THEME['slate_dark']}, {THEME['navy']}); padding:0.95rem 1rem; border-radius:14px; color:#FFFFFF; margin-bottom:0.8rem; box-shadow:0 6px 16px rgba(15,23,42,0.14);">
  <div style="font-size:1.02rem; font-weight:800;">✨ SmartCart Menu</div>
  <div style="font-size:0.79rem; opacity:0.88;">Workspace Navigation</div>
</div>
            """
        )

        selected_page = st.radio(
            "Navigation",
            NAV_OPTIONS,
            key="nav_menu",
            label_visibility="collapsed",
        )

        st.divider()

        subtotal = calculate_subtotal(cart)
        active_coupon = st.session_state.coupon_code or "None"
        st.html(
            f"""
<div style="background:#FFFFFF; border:1px solid {THEME['border']}; border-left:4px solid {THEME['royal']}; border-radius:12px; padding:0.85rem 0.95rem; margin-bottom:0.75rem;">
  <div style="font-size:0.74rem; font-weight:700; text-transform:uppercase; letter-spacing:0.04em; color:{THEME['slate_muted']};">Live Cart Summary</div>
  <div style="font-size:1.28rem; font-weight:800; color:{THEME['navy']}; margin:0.2rem 0;">Rs. {subtotal:,.2f}</div>
  <div style="font-size:0.82rem; color:{THEME['slate_body']};">Items: <b>{count_products(cart)}</b> • Qty: <b>{count_total_quantity(cart)}</b></div>
  <div style="font-size:0.8rem; color:{THEME['emerald']}; margin-top:0.2rem;">Coupon: <b>{html.escape(active_coupon)}</b></div>
</div>
            """
        )

        if len(cart) > 0:
            if not st.session_state.confirm_clear:
                if st.button("🗑️ Clear Entire Cart", width="stretch"):
                    st.session_state.confirm_clear = True
                    st.rerun()
            else:
                st.warning("Remove all items from cart?")
                col1, col2 = st.columns(2)
                col1.button(
                    "Yes, Clear",
                    type="primary",
                    width="stretch",
                    on_click=confirm_and_clear_cart,
                )
                if col2.button("Cancel", width="stretch"):
                    st.session_state.confirm_clear = False
                    st.rerun()

    return selected_page


# ======================================
# PAGE 1: DASHBOARD
# ======================================
def render_dashboard_page(cart):
    render_section_header("Dashboard Overview", "Live Status")

    subtotal = calculate_subtotal(cart)
    avg_price = average_product_price(cart)
    render_kpi_cards(
        [
            ("Unique Products", count_products(cart), "Distinct SKUs in cart", THEME["navy"], THEME["sky_tint"], THEME["royal"]),
            ("Total Units", count_total_quantity(cart), "Combined item count", THEME["cobalt"], THEME["sky_tint"], THEME["royal"]),
            ("Cart Subtotal", f"Rs. {subtotal:,.2f}", "Before discount & tax", THEME["emerald_accent"], THEME["emerald_tint"], THEME["emerald"]),
            ("Avg. Unit Price", f"Rs. {avg_price:,.2f}", "Mean product price", THEME["slate_body"], "#F8FAFC", THEME["slate_muted"]),
        ]
    )

    render_coupon_progress(subtotal)

    if len(cart) == 0:
        st.html(
            f"""
<div style="background:#FFFFFF; border:2px dashed {THEME['border']}; border-radius:16px; padding:1.6rem; text-align:center; margin-top:0.5rem;">
  <div style="font-size:2.2rem; margin-bottom:0.4rem;">🛍️</div>
  <h3 style="margin:0; color:{THEME['slate_dark']};">Your SmartCart is empty</h3>
  <p style="color:{THEME['slate_muted']}; margin:0.4rem 0 0 0;">Add custom items or load a 5-item sample cart to explore analytics, billing, and Gemini AI guidance.</p>
</div>
            """
        )
        col1, col2, col3 = st.columns(3)
        col1.button(
            "✨ Load Sample Cart",
            type="primary",
            width="stretch",
            on_click=load_sample_cart,
        )
        col2.button(
            "➕ Add Custom Product",
            width="stretch",
            on_click=navigate_to,
            args=("➕ Add Product",),
        )
        col3.button(
            "🤖 Ask Gemini AI",
            width="stretch",
            on_click=navigate_to,
            args=("🤖 AI Assistant",),
        )
        return

    left, right = st.columns([1.45, 1])
    with left:
        with st.container(border=True):
            st.markdown("#### 🧾 Current Items Snapshot")
            df = build_cart_dataframe(cart)
            st.dataframe(
                df,
                hide_index=True,
                width="stretch",
                column_config={
                    "Unit Price (Rs.)": st.column_config.NumberColumn(format="Rs. %.2f"),
                    "Line Total (Rs.)": st.column_config.NumberColumn(format="Rs. %.2f"),
                    "Budget Share (%)": st.column_config.ProgressColumn(
                        min_value=0, max_value=100, format="%.1f%%"
                    ),
                },
            )

    with right:
        with st.container(border=True):
            st.markdown("#### 🌟 Cart Highlights")
            expensive = find_expensive_product(cart)
            cheapest = find_cheapest_product(cart)
            st.html(
                f"""
<div style="background:{THEME['crimson_tint']}; border-left:4px solid {THEME['crimson']}; border-radius:10px; padding:0.75rem 0.9rem; margin-bottom:0.65rem;">
  <div style="font-size:0.74rem; font-weight:700; color:{THEME['crimson']};">HIGHEST PRICED</div>
  <div style="font-weight:800; color:{THEME['slate_dark']};">{html.escape(expensive[1])}</div>
  <div style="font-size:0.86rem; color:{THEME['slate_body']};">Rs. {expensive[2]:,.2f} × {expensive[3]}</div>
</div>
<div style="background:{THEME['emerald_tint']}; border-left:4px solid {THEME['emerald_accent']}; border-radius:10px; padding:0.75rem 0.9rem; margin-bottom:0.75rem;">
  <div style="font-size:0.74rem; font-weight:700; color:{THEME['emerald']};">MOST ECONOMICAL</div>
  <div style="font-weight:800; color:{THEME['slate_dark']};">{html.escape(cheapest[1])}</div>
  <div style="font-size:0.86rem; color:{THEME['slate_body']};">Rs. {cheapest[2]:,.2f} × {cheapest[3]}</div>
</div>
                """
            )
            c1, c2 = st.columns(2)
            c1.button(
                "💳 Go to Billing",
                type="primary",
                width="stretch",
                on_click=navigate_to,
                args=("💳 Billing & Coupons",),
            )
            c2.button(
                "📊 View Charts",
                width="stretch",
                on_click=navigate_to,
                args=("📊 Cart Analytics",),
            )


# ======================================
# PAGE 2: ADD PRODUCT
# ======================================
def render_add_product_page(cart):
    render_section_header("Add Products", "Custom & Quick-Pick")

    if st.session_state.reset_add_form:
        st.session_state.add_pid = next_suggested_id(cart)
        st.session_state.add_name = ""
        st.session_state.add_price = 499.0
        st.session_state.add_qty = 1
        st.session_state.reset_add_form = False

    left, right = st.columns([1.05, 1.2])
    with left:
        with st.container(border=True):
            st.markdown("#### ✍️ Add Custom Product")
            with st.form("add_product_form", clear_on_submit=False):
                product_id = st.number_input("Product ID", min_value=1, step=1, key="add_pid")
                name = st.text_input(
                    "Product Name", placeholder="e.g., Bluetooth Speaker", key="add_name"
                )
                c1, c2 = st.columns(2)
                price = c1.number_input(
                    "Unit Price (Rs.)", min_value=0.01, step=10.0, format="%.2f", key="add_price"
                )
                quantity = c2.number_input("Quantity", min_value=1, step=1, key="add_qty")
                submitted = st.form_submit_button(
                    "➕ Add To Cart", type="primary", width="stretch"
                )

            if st.session_state.add_feedback:
                kind, msg = st.session_state.add_feedback
                st.session_state.add_feedback = None
                if kind == "success":
                    st.success(msg)
                else:
                    st.error(msg)

            if submitted:
                existing = search_product(cart, int(product_id))
                if existing is not None and (
                    existing[1] != name.strip()
                    or round(existing[2], 2) != round(float(price), 2)
                ):
                    st.error(
                        "This ID belongs to a different product. Use another ID or edit the existing product in Manage Cart."
                    )
                else:
                    message = add_product(
                        cart, int(product_id), name, float(price), int(quantity)
                    )
                    if "successfully" in message or "updated" in message:
                        st.session_state.add_feedback = ("success", message)
                        st.session_state.reset_add_form = True
                        st.toast(f"{name.strip()} added to cart!", icon="🛒")
                        st.rerun()
                    else:
                        st.error(message)

    with right:
        with st.container(border=True):
            st.markdown("#### ⚡ Quick-Add Catalog")
            st.caption("Click any catalog item below to add it in one tap.")
            cols = st.columns(2)
            for idx, (pid, pname, pprice, pqty, icon) in enumerate(DEMO_CATALOG):
                with cols[idx % 2]:
                    st.html(
                        f"""
<div style="background:{THEME['sky_tint']}; border:1px solid {THEME['border']}; border-left:4px solid {THEME['royal']}; border-radius:12px; padding:0.7rem 0.85rem; margin-bottom:0.35rem;">
  <div style="font-weight:800; color:{THEME['slate_dark']}; font-size:0.94rem;">{icon} {html.escape(pname)}</div>
  <div style="font-size:0.82rem; color:{THEME['royal']}; font-weight:700; margin-top:0.15rem;">Rs. {pprice:,.2f} • Default Qty: {pqty}</div>
</div>
                        """
                    )
                    if st.button(
                        f"+ Add {pname.split()[0]}",
                        key=f"quick_add_{pid}",
                        width="stretch",
                    ):
                        msg = quick_add_catalog_item(pid, pname, pprice, pqty)
                        st.toast(f"{pname}: {msg}", icon="✨")
                        st.rerun()


# ======================================
# PAGE 3: MANAGE CART
# ======================================
def render_manage_cart_page(cart):
    render_section_header("Manage Cart", f"{count_products(cart)} Products", THEME["emerald_tint"], THEME["emerald"])

    if len(cart) == 0:
        st.info("Your cart is empty. Head to Add Product or load sample items on the Dashboard.")
        st.button(
            "➕ Go to Add Product",
            type="primary",
            on_click=navigate_to,
            args=("➕ Add Product",),
        )
        return

    c1, c2, c3, c4 = st.columns([2, 1.3, 1.1, 1.1])
    search_query = c1.text_input(
        "🔍 Search products", placeholder="Type product name..."
    )
    sort_choice = c2.selectbox(
        "Sort Cart",
        ["Current Order", "Price: Low → High", "Name: A → Z"],
    )
    view_mode = c3.segmented_control(
        "View Mode", ["Cards", "Table"], default="Cards"
    )
    with c4:
        st.write("")
        st.download_button(
            "⬇️ Export .txt",
            data=export_cart_text(cart),
            file_name="shopping_cart_report.txt",
            mime="text/plain",
            width="stretch",
        )

    if sort_choice == "Price: Low → High":
        sort_by_price(cart)
    elif sort_choice == "Name: A → Z":
        sort_by_name(cart)

    displayed = (
        search_product_by_name(cart, search_query.strip())
        if search_query.strip()
        else cart
    )

    if len(displayed) == 0:
        st.warning(f"No products matched '{search_query}'.")
        return

    if view_mode == "Table":
        df = build_cart_dataframe(displayed)
        st.dataframe(
            df,
            hide_index=True,
            width="stretch",
            column_config={
                "Unit Price (Rs.)": st.column_config.NumberColumn(format="Rs. %.2f"),
                "Line Total (Rs.)": st.column_config.NumberColumn(format="Rs. %.2f"),
                "Budget Share (%)": st.column_config.ProgressColumn(
                    min_value=0, max_value=100, format="%.1f%%"
                ),
            },
        )
        return

    for idx, item in enumerate(displayed):
        pid, pname, pprice, pqty = item[0], item[1], item[2], item[3]
        line_total = pprice * pqty

        with st.container(border=True):
            st.html(
                f"""
<div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:0.6rem; background:{THEME['sky_tint']}; border-left:5px solid {THEME['royal']}; border-radius:10px; padding:0.75rem 1rem; margin-bottom:0.55rem;">
  <div>
    <span class="badge-chip" style="background:#FFFFFF; color:{THEME['navy']}; border:1px solid {THEME['border']};">ID #{pid}</span>
    <span style="font-size:1.05rem; font-weight:800; color:{THEME['slate_dark']}; margin-left:0.45rem;">{html.escape(pname)}</span>
  </div>
  <div style="display:flex; flex-wrap:wrap; gap:0.55rem; align-items:center;">
    <span class="badge-chip" style="background:#FFFFFF; color:{THEME['slate_body']}; border:1px solid #E2E8F0;">Unit: Rs. {pprice:,.2f}</span>
    <span class="badge-chip" style="background:#FFFFFF; color:{THEME['royal']}; border:1px solid #E2E8F0;">Qty: {pqty}</span>
    <span class="badge-chip" style="background:{THEME['navy']}; color:#FFFFFF;">Total: Rs. {line_total:,.2f}</span>
  </div>
</div>
                """
            )
            b1, b2, b3, b4 = st.columns([0.8, 0.8, 1.3, 1.1])
            b1.button(
                "➖ Qty",
                key=f"dec_{idx}_{pid}",
                disabled=pqty <= 1,
                width="stretch",
                on_click=adjust_item_quantity,
                args=(pid, -1),
            )
            b2.button(
                "➕ Qty",
                key=f"inc_{idx}_{pid}",
                width="stretch",
                on_click=adjust_item_quantity,
                args=(pid, 1),
            )
            with b3:
                with st.popover("✏️ Edit Qty / Price", width="stretch"):
                    new_qty = st.number_input(
                        "Quantity",
                        min_value=1,
                        value=int(pqty),
                        step=1,
                        key=f"edit_qty_{idx}_{pid}",
                    )
                    new_price = st.number_input(
                        "Price (Rs.)",
                        min_value=0.01,
                        value=float(pprice),
                        step=10.0,
                        format="%.2f",
                        key=f"edit_price_{idx}_{pid}",
                    )
                    if st.button(
                        "Save Changes",
                        key=f"save_{idx}_{pid}",
                        type="primary",
                        width="stretch",
                    ):
                        update_quantity(cart, pid, int(new_qty))
                        update_price(cart, pid, float(new_price))
                        st.toast(f"Updated {pname}!", icon="✅")
                        st.rerun()
            b4.button(
                "🗑️ Remove",
                key=f"del_{idx}_{pid}",
                width="stretch",
                on_click=remove_cart_item,
                args=(pid,),
            )


# ======================================
# PAGE 4: BILLING & COUPONS
# ======================================
def render_billing_page(cart):
    render_section_header("Billing & Coupons", "Checkout Preview", THEME["amber_tint"], THEME["amber"])

    if len(cart) == 0:
        st.warning("Your cart is empty. Add products before generating a bill.")
        return

    subtotal = calculate_subtotal(cart)
    render_coupon_progress(subtotal)

    left, right = st.columns([1.05, 1.15])
    with left:
        with st.container(border=True):
            st.markdown("#### 🎟️ Apply Promo Coupon")
            st.caption("Available codes: **SAVE10** (10% off ≥ Rs. 1,000) • **SAVE20** (20% off ≥ Rs. 5,000)")

            q1, q2 = st.columns(2)
            q1.button(
                "Apply SAVE10 (10%)",
                width="stretch",
                on_click=set_coupon,
                args=("SAVE10",),
            )
            q2.button(
                "Apply SAVE20 (20%)",
                width="stretch",
                on_click=set_coupon,
                args=("SAVE20",),
            )

            coupon_text = st.text_input(
                "Or enter custom coupon code",
                key="coupon_input",
                placeholder="SAVE10 / SAVE20",
            )
            c1, c2 = st.columns(2)
            c1.button(
                "Apply Code",
                type="primary",
                width="stretch",
                on_click=set_coupon,
                args=(coupon_text,),
            )
            c2.button(
                "Remove Coupon",
                width="stretch",
                on_click=clear_coupon,
            )

            discount = 0.0
            if st.session_state.coupon_code:
                discount, message = apply_coupon(cart, st.session_state.coupon_code)
                if discount > 0:
                    st.success(f"{message} ({st.session_state.coupon_code})")
                else:
                    st.warning(message)

            st.divider()
            tax_pct = st.slider("Tax Rate (%)", min_value=0, max_value=28, value=5, step=1)

    with right:
        bill_subtotal, bill_discount, tax_amount, final_amount = calculate_bill(
            cart, discount, tax_pct
        )
        rows_html = []
        for item in cart:
            amt = item[2] * item[3]
            rows_html.append(
                f"""
<div style="display:flex; justify-content:space-between; padding:0.35rem 0; border-bottom:1px solid #F1F5F9; font-size:0.9rem;">
  <span style="color:{THEME['slate_dark']}; font-weight:600;">{html.escape(item[1])} × {item[3]}</span>
  <span style="color:{THEME['slate_body']}; font-weight:700;">Rs. {amt:,.2f}</span>
</div>
                """
            )

        st.html(
            f"""
<div class="receipt-box">
  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.75rem;">
    <span style="font-size:1.08rem; font-weight:800; color:{THEME['navy']};">🧾 Digital Invoice</span>
    <span class="badge-chip" style="background:{THEME['sky_tint']}; color:{THEME['royal']};">{count_total_quantity(cart)} Items</span>
  </div>
  {"".join(rows_html)}
  <div style="margin-top:0.85rem; font-size:0.92rem; color:{THEME['slate_body']};">
    <div style="display:flex; justify-content:space-between; margin-bottom:0.3rem;">
      <span>Subtotal</span><b>Rs. {bill_subtotal:,.2f}</b>
    </div>
    <div style="display:flex; justify-content:space-between; margin-bottom:0.3rem; color:{THEME['emerald']};">
      <span>Coupon Discount</span><b>- Rs. {bill_discount:,.2f}</b>
    </div>
    <div style="display:flex; justify-content:space-between;">
      <span>Tax ({tax_pct}%)</span><b>Rs. {tax_amount:,.2f}</b>
    </div>
  </div>
  <div class="receipt-total">
    <span>Final Payable</span>
    <span>Rs. {final_amount:,.2f}</span>
  </div>
</div>
            """
        )

        receipt_text = generate_bill(cart, discount, tax_pct)
        st.write("")
        b1, b2 = st.columns(2)
        if b1.button("🎉 Confirm & Generate Bill", type="primary", width="stretch"):
            st.session_state.last_receipt = receipt_text
            st.toast("Bill generated successfully!", icon="🧾")
        b2.download_button(
            "⬇️ Download Receipt (.txt)",
            data=receipt_text,
            file_name="final_bill.txt",
            mime="text/plain",
            width="stretch",
        )
        if st.session_state.last_receipt:
            with st.expander("📄 Plain-Text Bill Preview", expanded=False):
                st.code(st.session_state.last_receipt, language="text")


# ======================================
# PAGE 5: CART ANALYTICS
# ======================================
def render_analytics_page(cart):
    render_section_header("Cart Analytics", "Visual Insights")

    if len(cart) == 0:
        st.info("Add products to your cart to unlock spend charts and analytics.")
        return

    subtotal = calculate_subtotal(cart)
    avg_price = average_product_price(cart)
    expensive = find_expensive_product(cart)
    cheapest = find_cheapest_product(cart)

    render_kpi_cards(
        [
            ("Total Spend", f"Rs. {subtotal:,.2f}", "Across all items", THEME["navy"], THEME["sky_tint"], THEME["royal"]),
            ("Average Unit Price", f"Rs. {avg_price:,.2f}", f"{count_products(cart)} unique products", THEME["cobalt"], THEME["sky_tint"], THEME["royal"]),
            ("Most Expensive", expensive[1], f"Rs. {expensive[2]:,.2f} / unit", THEME["crimson"], THEME["crimson_tint"], THEME["crimson"]),
            ("Best Value", cheapest[1], f"Rs. {cheapest[2]:,.2f} / unit", THEME["emerald_accent"], THEME["emerald_tint"], THEME["emerald"]),
        ]
    )

    low_qty = low_quantity_products(cart, limit=2)
    if low_qty:
        names = ", ".join(f"{item[1]} ({item[3]})" for item in low_qty)
        st.info(f"📦 **Low-Quantity Items (≤ 2 units):** {names}")

    df = build_cart_dataframe(cart)

    c1, c2 = st.columns([1.25, 1])
    with c1:
        with st.container(border=True):
            st.markdown("#### 📊 Spend Breakdown by Product")
            bar_chart = (
                alt.Chart(df)
                .mark_bar(cornerRadiusTopRight=8, cornerRadiusBottomRight=8)
                .encode(
                    x=alt.X("Line Total (Rs.):Q", title="Total Spend (Rs.)"),
                    y=alt.Y("Product:N", sort="-x", title=""),
                    color=alt.Color(
                        "Product:N",
                        scale=alt.Scale(range=CHART_PALETTE),
                        legend=None,
                    ),
                    tooltip=[
                        "Product",
                        alt.Tooltip("Unit Price (Rs.):Q", format=",.2f"),
                        "Quantity",
                        alt.Tooltip("Line Total (Rs.):Q", format=",.2f"),
                        alt.Tooltip("Budget Share (%):Q", format=".1f"),
                    ],
                )
                .properties(height=300)
            )
            st.altair_chart(bar_chart, width="stretch")

    with c2:
        with st.container(border=True):
            st.markdown("#### 🍩 Budget Share Distribution")
            donut_chart = (
                alt.Chart(df)
                .mark_arc(innerRadius=58, outerRadius=112, cornerRadius=5)
                .encode(
                    theta=alt.Theta("Line Total (Rs.):Q"),
                    color=alt.Color(
                        "Product:N",
                        scale=alt.Scale(range=CHART_PALETTE),
                        legend=alt.Legend(orient="bottom", columns=2),
                    ),
                    tooltip=[
                        "Product",
                        alt.Tooltip("Line Total (Rs.):Q", format=",.2f"),
                        alt.Tooltip("Budget Share (%):Q", format=".1f"),
                    ],
                )
                .properties(height=300)
            )
            st.altair_chart(donut_chart, width="stretch")

    b1, b2, _ = st.columns([1, 1, 2])
    if b1.button("⬆️ Sort Cart By Price", width="stretch"):
        st.toast(sort_by_price(cart), icon="📊")
        st.rerun()
    if b2.button("🔤 Sort Cart By Name", width="stretch"):
        st.toast(sort_by_name(cart), icon="🔤")
        st.rerun()


# ======================================
# PAGE 6: AI SHOPPING ASSISTANT
# ======================================
def render_ai_response_card(feature_key):
    """Display cached Gemini response cleanly inside a styled container."""
    output = st.session_state.ai_outputs.get(feature_key)
    if not output:
        return
    if output.startswith("Gemini API key is missing") or output.startswith("Gemini error:"):
        st.error(output)
        return
    st.html(
        f"""
<div style="margin-top:0.75rem; padding:0.55rem 0.9rem; border-radius:10px; background:{THEME['sky_tint']}; border-left:4px solid {THEME['royal']};">
  <span class="badge-chip" style="background:{THEME['navy']}; color:#FFFFFF;">✨ Gemini AI Insight</span>
</div>
        """
    )
    st.markdown(output)
    if st.button("Clear Response", key=f"clear_{feature_key}"):
        st.session_state.ai_outputs.pop(feature_key, None)
        st.rerun()


def render_ai_assistant_page(cart):
    render_section_header("Gemini AI Shopping Studio", "Smart Advisor")

    has_key = bool(ai_assistant.API_KEY)
    status_bg = THEME["emerald_tint"] if has_key else THEME["amber_tint"]
    status_fg = THEME["emerald"] if has_key else THEME["amber"]
    status_label = "🟢 Gemini Key Loaded" if has_key else "🟠 API Key Missing (.env)"
    st.html(
        f"""
<div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:0.6rem; background:#FFFFFF; border:1px solid {THEME['border']}; border-radius:12px; padding:0.75rem 1rem; margin-bottom:0.9rem;">
  <div style="font-size:0.9rem; color:{THEME['slate_body']};">
    <b>Advisory Mode:</b> Gemini gives insights & recommendations without modifying your cart.
  </div>
  <div style="display:flex; gap:0.5rem; align-items:center;">
    <span class="badge-chip" style="background:{status_bg}; color:{status_fg};">{status_label}</span>
    <span class="badge-chip" style="background:{THEME['sky_tint']}; color:{THEME['royal']};">Model: {html.escape(ai_assistant.MODEL_NAME)}</span>
  </div>
</div>
        """
    )

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "🔍 Analyze Cart",
            "💰 Budget Advisor",
            "⚖️ Compare Products",
            "💬 Ask Question",
            "📝 Shopping List",
        ]
    )

    with tab1:
        with st.container(border=True):
            st.write("Get a full breakdown of spending patterns, pricey picks, and saving tips.")
            if st.button("Analyze My Cart", type="primary", key="btn_analyze"):
                if len(cart) == 0:
                    st.warning("Add products to your cart first.")
                else:
                    with st.spinner("Gemini is analyzing your cart..."):
                        st.session_state.ai_outputs["analyze"] = analyze_cart(cart)
            render_ai_response_card("analyze")

    with tab2:
        with st.container(border=True):
            budget = st.number_input(
                "Your Shopping Budget (Rs.)", min_value=1.0, value=5000.0, step=100.0
            )
            if st.button("Get Budget Recommendation", type="primary", key="btn_budget"):
                with st.spinner("Gemini is evaluating your budget..."):
                    st.session_state.ai_outputs["budget"] = budget_recommendation(cart, budget)
            render_ai_response_card("budget")

    with tab3:
        with st.container(border=True):
            st.write("Compare unit prices, value, and relative cost across products in your cart.")
            if st.button("Compare My Products", type="primary", key="btn_compare"):
                if len(cart) < 2:
                    st.warning("Add at least two products to compare.")
                else:
                    with st.spinner("Gemini is comparing products..."):
                        st.session_state.ai_outputs["compare"] = compare_products(cart)
            render_ai_response_card("compare")

    with tab4:
        with st.container(border=True):
            question = st.text_area(
                "Ask a shopping question about your cart",
                placeholder="e.g., Which item should I cut first to save 20%?",
            )
            if st.button("Ask Gemini", type="primary", key="btn_qa"):
                if question.strip() == "":
                    st.warning("Please enter a question.")
                else:
                    with st.spinner("Gemini is generating an answer..."):
                        st.session_state.ai_outputs["qa"] = shopping_advice(cart, question)
            render_ai_response_card("qa")

    with tab5:
        with st.container(border=True):
            c1, c2 = st.columns(2)
            list_budget = c1.number_input(
                "Target Budget (Rs.)", min_value=1.0, value=3000.0, step=100.0, key="list_budget"
            )
            purpose = c2.text_input(
                "Shopping Purpose", placeholder="e.g., Home office setup / Weekend trip"
            )
            if st.button("Generate Shopping List", type="primary", key="btn_list"):
                if purpose.strip() == "":
                    st.warning("Please enter a shopping purpose.")
                else:
                    with st.spinner("Gemini is preparing your list..."):
                        st.session_state.ai_outputs["list"] = suggest_shopping_list(
                            list_budget, purpose
                        )
            render_ai_response_card("list")


# ======================================
# APP ENTRYPOINT
# ======================================
def main():
    init_session_state()
    inject_custom_css()

    cart = st.session_state.cart
    selected_page = render_sidebar(cart)
    render_hero_banner(cart)

    page_handlers = {
        "🏠 Dashboard": render_dashboard_page,
        "➕ Add Product": render_add_product_page,
        "🛍️ Manage Cart": render_manage_cart_page,
        "💳 Billing & Coupons": render_billing_page,
        "📊 Cart Analytics": render_analytics_page,
        "🤖 AI Assistant": render_ai_assistant_page,
    }
    page_handlers[selected_page](cart)


if __name__ == "__main__":
    main()
