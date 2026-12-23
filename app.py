from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

PRICE = 7.46
DATA = Path(__file__).parent / "data"

# From our Excel model, FY27 to FY31, NZ$ millions
sales = np.array([2073.2, 2320.9, 2423.9, 2506.9, 2580.3])
cash = np.array([68.9, 196.5, 249.2, 265.0, 274.1])


# ---------- The valuation ----------

def share_value(sales_change=0, margin_change=0, nzd_move=0, discount_rate=0.09, long_term_growth=0.025):
    extra_profit = sales * sales_change * 0.30
    extra_profit += sales * margin_change
    extra_profit += sales * 0.57 * (1 / (1 + nzd_move) - 1)
    new_cash = cash + extra_profit * 0.7

    years = np.arange(1, 6)
    first_5_years = (new_cash / (1 + discount_rate) ** years).sum()
    after_2031 = new_cash[-1] * (1 + long_term_growth) / (discount_rate - long_term_growth) / (1 + discount_rate) ** 5
    return (first_5_years + after_2031 + 471.1) / 733.6


@st.cache_data
def run_scenarios():
    rng = np.random.default_rng(42)
    values = []
    for i in range(10000):
        value = share_value(
            sales_change=rng.normal(0, 0.05),
            margin_change=rng.normal(0, 0.02),
            nzd_move=rng.normal(0, 0.05),
            discount_rate=rng.normal(0.09, 0.0075),
            long_term_growth=rng.normal(0.025, 0.004),
        )
        values.append(value)
    return np.array(values)


# ---------- The data ----------

@st.cache_data
def load_data():
    exports = pd.read_csv(DATA / "nz_formula_exports_monthly.csv", parse_dates=["month"])
    a2 = pd.read_csv(DATA / "a2_formula_sales_half_year.csv", parse_dates=["half_start"])
    births = pd.read_csv(DATA / "china_births_yearly.csv")

    half_exports = exports.resample("6MS", on="month")["china_nzd_m"].sum().reset_index()
    both = a2.merge(half_exports, left_on="half_start", right_on="month")

    births["young_children_m"] = births["births_m"].rolling(3).sum()
    births["fy"] = births["year"] + 1
    a2["fy"] = 2000 + a2["half"].str[-2:].astype(int)
    yearly = a2.groupby("fy")["a2_formula_nzd_m"].sum().reset_index()
    yearly = yearly.merge(births[["fy", "young_children_m"]], on="fy")
    yearly["sales_per_child"] = yearly["a2_formula_nzd_m"] / yearly["young_children_m"]
    return both, yearly


# ---------- The page ----------

st.title("What is a2 Milk worth?")
st.write("A student valuation of The a2 Milk Company (NZX: ATM, ASX: A2M).")

tab_value, tab_range, tab_exports, tab_births = st.tabs(
    ["Share value", "10,000 scenarios", "NZ exports", "Births in China"]
)

with tab_value:
    st.write("Move the sliders to see how the value of one share changes.")

    sales_change = st.slider("Sales compared with our forecast (%)", -10, 10, 0) / 100
    margin_change = st.slider("Profit margin compared with our forecast (points)", -4.0, 4.0, 0.0, 0.5) / 100
    nzd_move = st.slider("NZ dollar move (%)", -10, 10, 0) / 100
    discount_rate = st.slider("Discount rate (%)", 7.0, 11.0, 9.0, 0.25) / 100
    long_term_growth = st.slider("Growth after 2031 (%)", 1.0, 4.0, 2.5, 0.25) / 100

    value = share_value(sales_change, margin_change, nzd_move, discount_rate, long_term_growth)

    left, right = st.columns(2)
    left.metric("Our value per share", f"NZ${value:.2f}")
    right.metric("Share price, December 2026", f"NZ${PRICE:.2f}")

    gap = (value / PRICE - 1) * 100
    if gap < 0:
        st.write(f"Our value is {abs(gap):.0f}% below the share price.")
    else:
        st.write(f"Our value is {gap:.0f}% above the share price.")

with tab_range:
    values = run_scenarios()
    low, middle, high = np.percentile(values, [10, 50, 90])
    chance = (values > PRICE).mean() * 100

    st.write("We changed sales, margins, the NZ dollar, the discount rate and long-term growth at random, 10,000 times.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Middle value", f"NZ${middle:.2f}")
    col2.metric("80% of scenarios", f"{low:.2f} to {high:.2f}")
    col3.metric("Above the share price", f"{chance:.0f}%")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(values, bins=60, color="lightsteelblue")
    ax.axvline(middle, color="navy", linewidth=2, label="Our middle value")
    ax.axvline(low, color="navy", linestyle="--", label="80% range")
    ax.axvline(high, color="navy", linestyle="--")
    ax.axvline(PRICE, color="darkorange", linewidth=2, label=f"Share price NZ\\${PRICE}")
    ax.set_xlabel("Value per share, NZ\\$")
    ax.set_ylabel("Number of scenarios")
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)

    st.write("This starts from our main forecast, so it doesn't change when you move the sliders on the first tab.")

both, yearly = load_data()

with tab_exports:
    st.write("Do a2's formula sales follow NZ's formula exports to China? Only loosely.")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(both["half"], both["a2_formula_nzd_m"], color="navy", marker="o", label="a2 formula sales")
    ax.plot(both["half"], both["china_nzd_m"], color="darkorange", marker="o", label="All NZ formula exports to China")
    ax.set_ylabel("NZ\\$ million per half year")
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylim(bottom=0)
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)

    st.caption("1H is July to December, 2H is January to June. a2 sales cover all countries. Sources: Stats NZ, a2 results, NZ Herald, Forsyth Barr.")

with tab_births:
    st.write("There are half as many young children in China as ten years ago, but a2 sells far more formula per child.")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    ax1.bar(yearly["fy"], yearly["young_children_m"], color="lightsteelblue")
    ax1.set_title("Children under about 3 in China (millions)")
    ax2.bar(yearly["fy"], yearly["sales_per_child"], color="navy")
    ax2.set_title("a2 formula sales per child (NZ\\$)")
    st.pyplot(fig)
    plt.close(fig)

    st.caption("Years end in June. Children are the births in the three calendar years before. a2 also sells outside China, so sales per child is rough. Sources: China's National Bureau of Statistics, a2 results.")

st.caption("Student project, not financial advice.")
