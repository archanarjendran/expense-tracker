import html
import json
import os
from datetime import date

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ----------------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------------
st.set_page_config(page_title="Expense Tracker", page_icon="💰", layout="wide",
                   initial_sidebar_state="expanded")

DATA_FILE = "expenses.csv"
BUDGET_FILE = "budget.json"
COLUMNS = ["Date", "Category", "Description", "Amount"]
CATEGORIES = ["Food", "Travel", "Shopping", "Education",
              "Entertainment", "Bills", "Other"]

# Fixed colour per category (blue / purple / orange like the reference)
COLOR_MAP = {
    "Food": "#FF9F1C",
    "Travel": "#FF6B6B",
    "Shopping": "#6C5CE7",
    "Education": "#38A9F5",
    "Entertainment": "#A29BFE",
    "Bills": "#74B9FF",
    "Other": "#9AA5B8",
}
PALETTE = list(COLOR_MAP.values())

FONT = "Inter, 'Segoe UI', sans-serif"

# ----------------------------------------------------------------------------
# Styling
# ----------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stApp { font-family: 'Inter', sans-serif; }
.stApp { background: #F7F8FC; }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding: 1.5rem 2.5rem 3rem 2.5rem; max-width: 1400px; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #ECEEF4;
}
section[data-testid="stSidebar"] > div { padding-top: 1.2rem; }
.brand { display:flex; align-items:center; gap:10px; font-size:20px;
         font-weight:700; color:#111827; margin-bottom:1.6rem; }
.brand .logo { width:34px; height:34px; border-radius:50%;
               background:linear-gradient(135deg,#FF5E62,#E11D48);
               display:flex; align-items:center; justify-content:center;
               color:#fff; font-size:16px; }

/* radio -> menu items */
section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px; }
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    padding: 10px 14px; border-radius: 10px; width: 100%;
    color: #4B5563; font-weight: 500; cursor: pointer; transition: background .15s;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover { background:#F3F4F8; }
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child { display:none; }
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background:#F1F2F7; color:#111827; font-weight:600;
}
.side-foot { color:#9CA3AF; font-size:12px; margin-top:2rem; }

/* ---------- Page header ---------- */
.crumb { color:#9CA3AF; font-size:13px; margin-bottom:2px; }
.page-title { font-size:24px; font-weight:700; color:#111827; margin-bottom:1.2rem; }

/* ---------- Cards ---------- */
.card { background:#fff; border:1px solid #ECEEF4; border-radius:18px;
        padding:20px 22px; }
.kpi { display:flex; align-items:center; gap:16px; }
.kpi .ico { width:48px; height:48px; border-radius:12px; background:#F5F6FA;
            display:flex; align-items:center; justify-content:center; font-size:22px; }
.kpi .lbl { color:#6B7280; font-size:13px; margin-bottom:2px; }
.kpi .val { color:#111827; font-size:26px; font-weight:700; letter-spacing:-.5px; }
.badge { display:inline-block; font-size:12px; font-weight:600; padding:3px 10px;
         border-radius:999px; margin-left:8px; vertical-align:middle; border:1px solid; }
.badge.up   { color:#DC2626; border-color:#FCA5A5; background:#FEF2F2; }
.badge.down { color:#059669; border-color:#86EFAC; background:#F0FDF4; }
.badge.flat { color:#6B7280; border-color:#E5E7EB; background:#F9FAFB; }
.card-title { font-size:17px; font-weight:700; color:#111827; margin-bottom:6px; }

[class*="st-key-card_"] { background:#fff; border:1px solid #ECEEF4;
                          border-radius:18px; padding:20px 22px; }

.budget-top { display:flex; justify-content:space-between; align-items:flex-end;
              flex-wrap:wrap; gap:8px; margin-bottom:14px; }
.budget-top .lbl { color:#6B7280; font-size:13px; margin-bottom:2px; }
.budget-top .val { color:#111827; font-size:26px; font-weight:700; letter-spacing:-.5px; }
.budget-top .meta { color:#6B7280; font-size:13px; }
.bar { height:10px; background:#EEF0F6; border-radius:999px; overflow:hidden; }
.bar .fill { height:100%; border-radius:999px; }
.side-label { color:#6B7280; font-size:12px; font-weight:600; margin:1.4rem 0 .3rem; }

/* ---------- Table ---------- */
table.tx { width:100%; border-collapse:collapse; font-size:14px; }
table.tx th { text-align:left; color:#9CA3AF; font-weight:500; font-size:12px;
              padding:8px 6px; border-bottom:1px solid #F0F1F6; }
table.tx td { padding:12px 6px; border-bottom:1px solid #F5F6FA; color:#111827; }
table.tx td.amt { font-weight:600; text-align:right; }
table.tx th.amt { text-align:right; }
.pill { padding:4px 10px; border-radius:999px; font-size:12px; font-weight:500;
        background:#EEF0FF; color:#4F46E5; }

/* ---------- Inputs / buttons ---------- */
div[data-baseweb="select"] > div, .stTextInput input, .stNumberInput input,
.stDateInput input { border-radius:10px !important; background:#fff !important; }
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
    background:linear-gradient(135deg,#6C5CE7,#4F8CFF); color:#fff; border:0;
    border-radius:10px; padding:.55rem 1.4rem; font-weight:600;
}
.stButton > button:hover, .stFormSubmitButton > button:hover { opacity:.92; color:#fff; }
.stButton > button:disabled { opacity:.45; }
div[data-testid="stForm"] { background:#fff; border:1px solid #ECEEF4;
                            border-radius:18px; padding:1.4rem; }
</style>
""",
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Data helpers
# ----------------------------------------------------------------------------
def load_data() -> pd.DataFrame:
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        for col in COLUMNS:
            if col not in df.columns:
                df[col] = ""
        df["Description"] = df["Description"].fillna("").astype(str)
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)
        return df[COLUMNS].dropna(subset=["Date"])
    return pd.DataFrame(columns=COLUMNS).astype({"Amount": float, "Date": "datetime64[ns]"})


def save_data(df: pd.DataFrame) -> None:
    out = df.copy()
    out["Date"] = pd.to_datetime(out["Date"]).dt.strftime("%Y-%m-%d")
    out.to_csv(DATA_FILE, index=False)


def delete_expense(idx) -> None:
    """Callback for the Delete button: removes one row and resets the confirm box."""
    save_data(load_data().drop(index=idx))
    st.session_state["delete_confirm"] = False
    st.session_state["flash"] = "Expense deleted."


def load_budget() -> float:
    try:
        with open(BUDGET_FILE) as f:
            return float(json.load(f).get("monthly", 0))
    except Exception:
        return 0.0


def save_budget() -> None:
    with open(BUDGET_FILE, "w") as f:
        json.dump({"monthly": float(st.session_state["budget_input"])}, f)


def money(x: float) -> str:
    return f"₹{x:,.2f}"


def kpi_card(icon, label, value, badge=""):
    return f"""
    <div class="card kpi">
      <div class="ico">{icon}</div>
      <div><div class="lbl">{label}</div>
      <div class="val">{value}{badge}</div></div>
    </div>"""


def header(crumb, title):
    st.markdown(f'<div class="crumb">{crumb}</div><div class="page-title">{title}</div>',
                unsafe_allow_html=True)


def style_fig(fig, height=340):
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color="#4B5563"),
        legend=dict(orientation="h", y=-0.12, x=0.5, xanchor="center"),
    )
    return fig


# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="brand"><div class="logo">💰</div>Expense Tracker</div>',
                unsafe_allow_html=True)
    page = st.radio(
        "Menu",
        ["▦   Dashboard", "＋   Add Expense", "☰   View Expenses"],
        key="page",
        label_visibility="collapsed",
    )
    st.markdown('<div class="side-label">Monthly budget (₹)</div>', unsafe_allow_html=True)
    budget = st.number_input("Monthly budget", min_value=0.0, step=500.0, format="%.0f",
                             value=load_budget(), key="budget_input", on_change=save_budget,
                             label_visibility="collapsed")
    st.markdown('<div class="side-foot">Personal Expense Tracker<br>Python Project</div>',
                unsafe_allow_html=True)

df = load_data()

# ----------------------------------------------------------------------------
# Dashboard
# ----------------------------------------------------------------------------
if "Dashboard" in page:
    header("Dashboard", "Dashboard Overview")

    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    months = sorted(df["Month"].unique(), reverse=True)
    choice = st.selectbox("Select month", ["All Months"] + months)

    view = df if choice == "All Months" else df[df["Month"] == choice]

    total = view["Amount"].sum()
    count = len(view)
    avg = total / count if count else 0
    top_cat = view.groupby("Category")["Amount"].sum().idxmax() if count else "—"

    # month-over-month badge (only when a single month is selected)
    badge = ""
    if choice != "All Months":
        prev_period = str(pd.Period(choice) - 1)
        prev_total = df.loc[df["Month"] == prev_period, "Amount"].sum()
        if prev_total > 0:
            chg = (total - prev_total) / prev_total * 100
            cls = "up" if chg > 0 else "down" if chg < 0 else "flat"
            arrow = "▲" if chg > 0 else "▼" if chg < 0 else "–"
            badge = f'<span class="badge {cls}">{arrow} {abs(chg):.1f}%</span>'

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi_card("💸", "Total Expenses", money(total), badge), unsafe_allow_html=True)
    c2.markdown(kpi_card("🧾", "Transactions", f"{count}"), unsafe_allow_html=True)
    c3.markdown(kpi_card("📊", "Average Expense", money(avg)), unsafe_allow_html=True)
    c4.markdown(kpi_card("🏷️", "Top Category", html.escape(str(top_cat))), unsafe_allow_html=True)

    st.write("")

    # Budget card: uses the selected month, or the current month for "All Months"
    budget_month = choice if choice != "All Months" else str(pd.Timestamp.today().to_period("M"))
    month_label = pd.Period(budget_month).strftime("%B %Y")
    if budget > 0:
        spent = df.loc[df["Month"] == budget_month, "Amount"].sum()
        pct = spent / budget * 100
        remaining = budget - spent
        color = "#10B981" if pct < 75 else "#F59E0B" if pct < 100 else "#EF4444"
        headline = money(remaining) if remaining >= 0 else f"Over by {money(-remaining)}"
        st.markdown(
            f"""<div class="card">
            <div class="budget-top">
              <div><div class="lbl">Budget Remaining · {month_label}</div>
              <div class="val" style="color:{'#111827' if remaining >= 0 else '#EF4444'}">{headline}</div></div>
              <div class="meta">{money(spent)} of {money(budget)} used · {pct:.0f}%</div>
            </div>
            <div class="bar"><div class="fill" style="width:{min(pct, 100):.1f}%;background:{color}"></div></div>
            </div>""",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="card"><div class="lbl" style="color:#6B7280">Budget Remaining</div>'
            '<div style="color:#111827;font-weight:600;margin-top:4px">'
            'Set a monthly budget in the sidebar to track how much you have left.</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")

    if view.empty:
        st.info("No expenses available. Add your first expense!")
        st.button("Add Your First Expense",
                  on_click=lambda: st.session_state.update(page="＋   Add Expense"))
    else:
        left, right = st.columns([1, 1.6])

        # Donut -------------------------------------------------------------
        with left, st.container(key="card_donut"):
            st.markdown('<div class="card-title">Category Breakdown</div>', unsafe_allow_html=True)
            by_cat = view.groupby("Category", as_index=False)["Amount"].sum()
            fig = go.Figure(go.Pie(
                labels=by_cat["Category"], values=by_cat["Amount"], hole=0.62,
                marker=dict(colors=[COLOR_MAP.get(c, "#9AA5B8") for c in by_cat["Category"]],
                            line=dict(color="#fff", width=3)),
                textinfo="percent", sort=True,
            ))
            fig.add_annotation(text=f"<b>{money(total)}</b><br><span style='font-size:11px;color:#9CA3AF'>Total</span>",
                               showarrow=False, font=dict(size=16, color="#111827"))
            st.plotly_chart(style_fig(fig, 360), use_container_width=True,
                            config={"displayModeBar": False})

        # Monthly trend -------------------------------------------------------
        with right, st.container(key="card_trend"):
            st.markdown('<div class="card-title">Expense Trends</div>', unsafe_allow_html=True)
            if choice == "All Months":
                trend = df.groupby("Month", as_index=False)["Amount"].sum()
                x = "Month"
            else:
                trend = view.groupby(view["Date"].dt.date, as_index=False)["Amount"].sum()
                trend.columns = ["Day", "Amount"]
                x = "Day"
            fig = px.area(trend, x=x, y="Amount", markers=True)
            fig.update_traces(line=dict(color="#6C5CE7", width=3),
                              fillcolor="rgba(108,92,231,0.12)",
                              marker=dict(size=8, color="#6C5CE7"),
                              hovertemplate="%{x}<br>₹%{y:,.2f}<extra></extra>")
            fig.update_xaxes(title=None, showgrid=False)
            fig.update_yaxes(title=None, gridcolor="#F0F1F6", tickprefix="₹")
            st.plotly_chart(style_fig(fig, 360), use_container_width=True,
                            config={"displayModeBar": False})

        st.write("")
        b1, b2 = st.columns([1, 1.6])

        # Category bars -------------------------------------------------------
        with b1, st.container(key="card_cat"):
            st.markdown('<div class="card-title">Expenses by Category</div>', unsafe_allow_html=True)
            bars = by_cat.sort_values("Amount")
            fig = px.bar(bars, x="Amount", y="Category", orientation="h",
                         color="Category", color_discrete_map=COLOR_MAP)
            fig.update_traces(marker_cornerradius=6,
                              hovertemplate="%{y}<br>₹%{x:,.2f}<extra></extra>")
            fig.update_layout(showlegend=False)
            fig.update_xaxes(title=None, gridcolor="#F0F1F6", tickprefix="₹")
            fig.update_yaxes(title=None)
            st.plotly_chart(style_fig(fig, 300), use_container_width=True,
                            config={"displayModeBar": False})

        # Recent transactions ---------------------------------------------------
        with b2:
            recent = view.sort_values("Date", ascending=False).head(6)
            rows = "".join(
                f"<tr><td>{r.Date:%d %b %Y}</td>"
                f"<td>{html.escape(str(r.Description)) or '—'}</td>"
                f"<td><span class='pill'>{html.escape(str(r.Category))}</span></td>"
                f"<td class='amt'>{money(r.Amount)}</td></tr>"
                for r in recent.itertuples()
            )
            st.markdown(
                f"""<div class="card"><div class="card-title">Recent Transactions</div>
                <table class="tx"><thead><tr><th>Date</th><th>Description</th>
                <th>Category</th><th class="amt">Amount</th></tr></thead>
                <tbody>{rows}</tbody></table></div>""",
                unsafe_allow_html=True,
            )

# ----------------------------------------------------------------------------
# Add expense
# ----------------------------------------------------------------------------
elif "Add" in page:
    header("Expenses", "Add Expense")
    with st.form("add_expense", clear_on_submit=True):
        c1, c2 = st.columns(2)
        d = c1.date_input("Date", value=date.today())
        cat = c2.selectbox("Category", CATEGORIES)
        desc = st.text_input("Description", placeholder="e.g. Lunch with friends")
        amt = st.number_input("Amount (₹)", min_value=0.01, step=10.0, format="%.2f")
        submitted = st.form_submit_button("➕ Add Expense")

    if submitted:
        if not desc.strip():
            st.error("Please enter an expense description.")
        else:
            new = pd.DataFrame([{"Date": pd.to_datetime(d), "Category": cat,
                                 "Description": desc.strip(), "Amount": amt}])
            save_data(pd.concat([df[COLUMNS], new], ignore_index=True))
            st.success("Expense added successfully!")

# ----------------------------------------------------------------------------
# View expenses
# ----------------------------------------------------------------------------
else:
    header("Expenses", "All Expenses")
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))
    if df.empty:
        st.info("No expenses yet. Use **Add Expense** to record your first one.")
    else:
        f1, f2 = st.columns(2)
        cats = f1.multiselect("Filter by category", sorted(df["Category"].unique()))
        search = f2.text_input("Search description")
        shown = df.copy()
        if cats:
            shown = shown[shown["Category"].isin(cats)]
        if search:
            # regex=False so characters like ( or [ are treated as plain text
            shown = shown[shown["Description"].astype(str).str.contains(search, case=False, regex=False)]
        shown = shown.sort_values("Date", ascending=False)

        st.dataframe(
            shown.assign(Date=shown["Date"].dt.strftime("%d %b %Y")),
            use_container_width=True, hide_index=True,
            column_config={"Amount": st.column_config.NumberColumn(format="₹%.2f")},
        )

        c1, c2 = st.columns([1, 3])
        c1.download_button("Download CSV", shown.to_csv(index=False), "expenses.csv", "text/csv")

        # ---------------------------- Edit ----------------------------------
        with st.expander("Edit an expense"):
            if shown.empty:
                st.caption("No expenses match the current filters.")
            else:
                edit_options = {
                    f"{row.Date:%d %b %Y} · {row.Category} · {money(row.Amount)} · {row.Description}": idx
                    for idx, row in shown.iterrows()
                }
                edit_pick = st.selectbox("Choose expense to edit", list(edit_options.keys()),
                                         key="edit_pick")
                eidx = edit_options[edit_pick]
                current = df.loc[eidx]
                cat_choices = CATEGORIES if current.Category in CATEGORIES \
                    else [current.Category] + CATEGORIES
                current_desc = "" if pd.isna(current.Description) else str(current.Description)

                # keys include the row id so the fields refresh when you pick another expense
                with st.form(f"edit_form_{eidx}"):
                    e1, e2 = st.columns(2)
                    new_date = e1.date_input("Date", value=current.Date.date(), key=f"e_date_{eidx}")
                    new_cat = e2.selectbox("Category", cat_choices,
                                           index=cat_choices.index(current.Category),
                                           key=f"e_cat_{eidx}")
                    new_desc = st.text_input("Description", value=current_desc, key=f"e_desc_{eidx}")
                    new_amt = st.number_input("Amount (₹)", min_value=0.01,
                                              value=float(max(current.Amount, 0.01)),
                                              step=10.0, format="%.2f", key=f"e_amt_{eidx}")
                    save_edit = st.form_submit_button("💾 Save changes")

                if save_edit:
                    if not new_desc.strip():
                        st.error("Please enter an expense description.")
                    else:
                        updated = df[COLUMNS].copy()
                        updated.loc[eidx, COLUMNS] = [pd.to_datetime(new_date), new_cat,
                                                      new_desc.strip(), new_amt]
                        save_data(updated)
                        st.session_state["flash"] = "Expense updated successfully!"
                        st.rerun()

        # --------------------------- Delete ---------------------------------
        with st.expander("Delete an expense"):
            if shown.empty:
                st.caption("No expenses match the current filters.")
            else:
                options = {
                    f"{row.Date:%d %b %Y} · {row.Category} · {money(row.Amount)} · {row.Description}": idx
                    for idx, row in shown.iterrows()
                }
                pick = st.selectbox("Choose expense", list(options.keys()), key="delete_pick")
                confirm = st.checkbox("Yes, delete this expense permanently", key="delete_confirm")
                st.button("Delete", disabled=not confirm,
                          on_click=delete_expense, args=(options[pick],))