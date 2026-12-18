
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import requests
from matplotlib.ticker import FuncFormatter

API = "http://127.0.0.1:8000"

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="CafePulse",
    page_icon="☕",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

:root, html, body {
    color-scheme: light;
}

.stApp {
    background-color: #F5F0E8;
    color: #382820;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background-color: #382820;
}

[data-testid="stSidebar"] * {
    color: #FFF8F0 !important;
}

h1, h2, h3 {
    color: #493328 !important;
    font-family: 'Playfair Display', serif;
}

p, label, .stMarkdown {
    color: #493328;
}

.hero {
    background: #493328;
    padding: 25px 30px;
    border-radius: 14px;
    margin-bottom: 25px;
}

.hero h1 {
    color: #FFF8F0 !important;
    font-size: 36px;
    margin: 0;
}

div[data-testid="stMetric"] {
    background: #FFFCF7;
    border: 1px solid #E4D6C8;
    border-radius: 14px;
    padding: 20px;
}

div[data-testid="stMetricLabel"] {
    color: #654936 !important;
}

div[data-testid="stMetricValue"] {
    color: #382820 !important;
}

.stButton > button,
.stFormSubmitButton > button {
    background-color: #A45F43;
    color: white !important;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #75442F;
}

div[data-testid="stForm"] {
    background: #FFFCF7;
    border: 1px solid #E4D6C8;
    border-radius: 14px;
    padding: 22px;
}

.stNumberInput input,
.stTextInput input,
.stDateInput input,
.stTimeInput input,
.stTextArea textarea {
    background-color: #FFFAF5 !important;
    color: #382820 !important;
    -webkit-text-fill-color: #382820 !important;
    border: 1px solid #C9AD98 !important;
}

[data-testid="stSelectbox"] [role="group"] {
    background: #FFFFFF !important;
    border: 1px solid #C9AD98 !important;
    border-radius: 9px !important;
}

[data-testid="stSelectbox"] input[role="combobox"] {
    background: transparent !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
}

[data-testid="stSelectbox"] button {
    background: transparent !important;
    color: #000000 !important;
}

[data-testid="stSelectbox"] button svg {
    fill: currentColor !important;
}

[role="listbox"], [role="option"] {
    background: #FFFFFF !important;
    color: #000000 !important;
}

[role="option"] * {
    color: #000000 !important;
}

.stNumberInput label,
.stSelectbox label,
.stTextInput label {
    color: #382820 !important;
}

div[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) {
    background-color: #FFFFFF !important;
    color: #000000 !important;
}

div[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"])
[data-testid="stAlertContainer"] {
    background: #FFFFFF !important;
    color: #000000 !important;
}

div[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) * {
    color: #000000 !important;
}

[data-testid="stDataFrame"] {
    background: #FFFCF7;
}
</style>
""", unsafe_allow_html=True)


# ---------------- API FUNCTIONS ----------------

def api_get(endpoint):
    response = requests.get(
        f"{API}{endpoint}",
        timeout=20
    )
    response.raise_for_status()
    return response.json()


def get_sales():
    return api_get("/sales/summary")


def get_segments():
    return api_get("/customers/segments")


def get_forecast():
    return api_get("/sales/forecast")


# ---------------- SIDEBAR ----------------

with st.sidebar:
    st.markdown("# ☕ CafePulse")
    st.divider()

    page = st.radio(
        "Menu",
        ["Overview", "New Order", "Sales Insights"]
    )


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>☕ CafePulse</h1>
</div>
""", unsafe_allow_html=True)


# ---------------- OVERVIEW ----------------

if page == "Overview":

    st.header("Business Overview")

    try:
        data = get_sales()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Revenue",
            f"₹{float(data['total_revenue'] or 0):,.2f}"
        )

        col2.metric(
            "Total Orders",
            f"{data['total_orders']:,}"
        )

        col3.metric(
            "Items Sold",
            f"{data['items_sold']:,}"
        )

    except requests.RequestException as e:
        st.error(f"Unable to connect to API: {e}")

    st.divider()

    # st.subheader("Refresh Analytics")
    
    # if st.button("Refresh Analytics", type="primary"):

    #     with st.spinner("Updating data and training ML models..."):

    #         try:
    #             response = requests.post(
    #                 f"{API}/analytics/refresh",
    #                 timeout=330
    #             )

    #             response.raise_for_status()
    #             result = response.json()

    #             st.session_state["last_refresh"] = result["refreshed_at"]
    #             st.session_state["refresh_steps"] = result["completed_steps"]

    #             st.success("Analytics refreshed successfully!")

    #             for step in result["completed_steps"]:
    #                 st.write("✓", step)

    #             st.rerun()

    #         except requests.RequestException as e:
    #             st.error(f"Refresh failed: {e}")

    # if st.session_state.get("last_refresh"):
    #     st.caption(
    #         "Last successful refresh: "
    #         + st.session_state["last_refresh"]
    #     )


# ---------------- NEW ORDER ----------------

elif page == "New Order":

    st.header("New Order")
    st.write("Enter the order details below.")

    with st.form("new_order_form"):

        col1, col2 = st.columns(2)

        with col1:
            customer_id = st.number_input(
                "Customer ID",
                min_value=1,
                step=1
            )

            product_id = st.number_input(
                "Product ID",
                min_value=1,
                step=1
            )

        with col2:
            quantity = st.number_input(
                "Quantity",
                min_value=1,
                value=1
            )

            payment = st.selectbox(
                "Payment Method",
                ["UPI", "Cash", "Card"]
            )

        order_type = st.selectbox(
            "Order Type",
            ["Dine-in", "Takeaway"]
        )

        submitted = st.form_submit_button(
            "Save Order",
            use_container_width=True
        )

        if submitted:

            payload = {
                "customer_id": customer_id,
                "product_id": product_id,
                "quantity": quantity,
                "payment_method": payment,
                "order_type": order_type
            }

            try:
                response = requests.post(
                    f"{API}/orders/add",
                    json=payload,
                    timeout=15
                )

                response.raise_for_status()
                result = response.json()

                st.success(
                    f"Order #{result['order_id']} saved successfully!"
                )

                st.metric(
                    "Order Revenue",
                    f"₹{float(result['revenue']):,.2f}"
                )

                

            except requests.RequestException as e:
                st.error(f"Unable to save order: {e}")


# ---------------- SALES INSIGHTS ----------------

elif page == "Sales Insights":

    st.title("Business Insights")
    

    # CUSTOMER SEGMENTATION

    st.header("Customer Segmentation")

    try:
        segments_data = get_segments()

        # API returns a dictionary containing customer records
        if isinstance(segments_data, dict):
            customer_records = segments_data.get("segments", [])
        else:
            customer_records = segments_data

        segments_df = pd.DataFrame(customer_records)

        if not segments_df.empty:

            segments_df.columns = (
                segments_df.columns.astype(str).str.strip().str.lower()
            )

            required = [
                "customer_id",
                "frequency",
                "monetary",
                "total_items",
                "recency",
                "cluster"
            ]

            missing = [
                column for column in required
                if column not in segments_df.columns
            ]

            if missing:
                st.error(
                    f"Customer data is missing: {missing}. "
                    "Check the segmentation CSV and API."
                )
                st.stop()

            # Summarise the four clusters
            summary = segments_df.groupby("cluster").agg(
                customers=("customer_id", "count"),
                avg_spend=("monetary", "mean"),
                avg_frequency=("frequency", "mean"),
                avg_recency=("recency", "mean")
            ).reset_index()

            # Assign business-friendly names
            highest_spend = summary.loc[
                summary["avg_spend"].idxmax(), "cluster"
            ]

            remaining = summary[
                summary["cluster"] != highest_spend
            ]

            at_risk = remaining.loc[
                remaining["avg_recency"].idxmax(), "cluster"
            ]

            remaining = remaining[
                remaining["cluster"] != at_risk
            ]

            labels = {
                highest_spend: "High-value customers",
                at_risk: "Needs attention"
            }

            if not remaining.empty:
                regular = remaining.loc[
                    remaining["avg_frequency"].idxmax(), "cluster"
                ]
                labels[regular] = "Regular customers"

            for cluster in summary["cluster"]:
                if cluster not in labels:
                    labels[cluster] = "Occasional customers"

            summary["segment"] = summary["cluster"].map(labels)

            # KPI CARDS

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Customers analysed",
                f"{len(segments_df):,}"
            )

            col2.metric(
                "Customer groups",
                len(summary)
            )

            col3.metric(
                "Highest average spend",
                f"₹{summary['avg_spend'].max():,.0f}"
            )

            # CUSTOMER DISTRIBUTION

            st.subheader("Who visits the café?")

            fig, ax = plt.subplots(figsize=(10, 4))
            fig.patch.set_facecolor("#FFFCF7")
            ax.set_facecolor("#FFFCF7")

            bars = ax.barh(
                summary["segment"],
                summary["customers"],
                color="#A85F42",
                height=0.55
            )

            for bar in bars:
                width = bar.get_width()
                ax.text(
                    width + 1,
                    bar.get_y() + bar.get_height() / 2,
                    f"{int(width)}",
                    va="center",
                    color="#493328",
                    fontweight="bold"
                )

            ax.set_xlabel("Number of customers", color="#493328")
            ax.set_ylabel("")
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_visible(False)
            ax.grid(axis="x", alpha=0.15)
            ax.set_axisbelow(True)

            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

            # AVERAGE SPENDING

            st.subheader("Average spending by customer group")

            fig, ax = plt.subplots(figsize=(10, 4))
            fig.patch.set_facecolor("#FFFCF7")
            ax.set_facecolor("#FFFCF7")

            bars = ax.bar(
                summary["segment"],
                summary["avg_spend"],
                color="#C58B65",
                width=0.55
            )

            for bar in bars:
                height = bar.get_height()
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    height,
                    f"₹{height:,.0f}",
                    ha="center",
                    va="bottom",
                    color="#493328",
                    fontweight="bold"
                )

            ax.set_ylabel("Average spending (₹)")
            ax.yaxis.set_major_formatter(
                FuncFormatter(lambda x, _: f"₹{x:,.0f}")
            )

            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.grid(axis="y", alpha=0.15)
            ax.set_axisbelow(True)
            plt.xticks(rotation=10, ha="right")

            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

        else:
            st.warning("No customer records found. Refresh analytics first.")

    except requests.RequestException as e:
        st.error(f"Could not load customer segmentation: {e}")

    # SALES FORECAST

    st.divider()
    st.header("Sales Forecast")
    st.caption("Estimated café revenue for the next 7 days")

    try:
        forecast_data = get_forecast()
        forecast_df = pd.DataFrame(forecast_data["predictions"])

        if not forecast_df.empty:

            forecast_df["sales_date"] = pd.to_datetime(
                forecast_df["sales_date"]
            )

            forecast_df["predicted_revenue"] = pd.to_numeric(
                forecast_df["predicted_revenue"]
            )

            highest_day = forecast_df.loc[
                forecast_df["predicted_revenue"].idxmax()
            ]

            # FORECAST KPIs

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Expected 7-day revenue",
                f"₹{forecast_df['predicted_revenue'].sum():,.0f}"
            )

            col2.metric(
                "Average daily revenue",
                f"₹{forecast_df['predicted_revenue'].mean():,.0f}"
            )

            col3.metric(
                "Highest predicted day",
                highest_day["sales_date"].strftime("%d %b")
            )

            # FORECAST CHART

            st.subheader("Expected revenue trend")

            fig, ax = plt.subplots(figsize=(11, 4))
            fig.patch.set_facecolor("#FFFCF7")
            ax.set_facecolor("#FFFCF7")

            ax.plot(
                forecast_df["sales_date"],
                forecast_df["predicted_revenue"],
                marker="o",
                markersize=7,
                linewidth=2.5,
                color="#A85F42"
            )

            ax.fill_between(
                forecast_df["sales_date"],
                forecast_df["predicted_revenue"],
                alpha=0.12,
                color="#C58B65"
            )

            ax.set_ylabel("Predicted revenue (₹)")
            ax.yaxis.set_major_formatter(
                FuncFormatter(lambda x, _: f"₹{x:,.0f}")
            )

            ax.set_xlabel("Date")
            ax.grid(axis="y", alpha=0.2)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

            fig.autofmt_xdate()
            fig.tight_layout()

            st.pyplot(fig)
            plt.close(fig)

            

        else:
            st.warning("Sales forecast is unavailable. Refresh analytics first.")

    except requests.RequestException as e:
        st.error(f"Could not load sales forecast: {e}")
