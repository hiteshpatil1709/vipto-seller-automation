import streamlit as st
import pandas as pd
from scraper import fetch_nearby_sellers
from crm_client import load_existing_records, flag_duplicates, save_to_crm_db, COLUMNS

# Page Configuration
st.set_page_config(
    page_title="Vipto Seller Automation",
    page_icon="📍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Vipto-inspired Dark Theme CSS
st.markdown("""
<style>
    .stApp {
        background-color: #0b0f19;
        color: #f1f5f9;
    }
    .hero-card {
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #4c1d95 100%);
        padding: 1.8rem 2rem;
        border-radius: 16px;
        border: 1px solid rgba(139, 92, 246, 0.35);
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }
    .hero-title {
        font-size: 1.9rem;
        font-weight: 700;
        color: #ffffff;
        margin: 0;
    }
    .hero-sub {
        color: #c7d2fe;
        font-size: 0.98rem;
        margin-top: 0.35rem;
    }
    .metric-box {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        text-align: center;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #9ca3af;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .metric-value {
        font-size: 1.7rem;
        font-weight: 700;
        margin-top: 0.25rem;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #4f46e5, #7c3aed);
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.6rem 1.4rem;
        transition: transform 0.15s ease;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-1px);
        background: linear-gradient(90deg, #4338ca, #6d28d9);
    }
    [data-testid="stSidebar"] {
        background-color: #0f172a;
        border-right: 1px solid #1e293b;
    }
</style>
""", unsafe_allow_html=True)

# Dropdown Options
VIPTO_LOCATIONS = [
    "Dhankawadi, Pune",
    "Bibwewadi, Pune",
    "Katraj, Pune",
    "Kothrud, Pune",
    "FC Road, Pune",
    "Hinjewadi, Pune",
    "Viman Nagar, Pune",
    "Hadapsar, Pune",
    "Koramangala, Bangalore",
    "Indiranagar, Bangalore",
    "Jayanagar, Bangalore",
    "HSR Layout, Bangalore",
    "Custom Locality..."
]

VIPTO_CATEGORIES = [
    "Fashion",
    "Footwear",
    "Electronics",
    "Mobile",
    "Sports",
    "Jewelry",
    "Home & Living",
    "Beauty & Personal Care",
    "Groceries",
    "Kitchen & Dining",
    "Books & Stationery",
    "Handicrafts"
]

# Hero Header
st.markdown("""
<div class="hero-card">
    <p class="hero-title">📍 Vipto Nearby Seller Discovery & CRM Engine</p>
    <p class="hero-sub">Automated Google Maps lead discovery with smart duplicate detection and one-click CSV export for <b>crm.vipto.in</b>.</p>
</div>
""", unsafe_allow_html=True)

# Sidebar Settings
with st.sidebar:
    st.markdown("### ⚙️ Automation Settings")
    created_by = st.text_input("Created By", value="Hitesh Patil")
    max_results = st.slider("Max Sellers to Fetch", min_value=5, max_value=25, value=15)
    st.divider()
    st.markdown("### 🛡️ Duplicate Guard")
    existing_upload = st.file_uploader(
        "Upload exported Vipto CRM CSV (optional)",
        type=["csv"],
        help="Upload 'Export All Sellers (CSV)' from crm.vipto.in to block existing records before importing."
    )
    st.divider()
    st.caption("Built for Vipto CRM • Cost: ₹0 (Open Source)")

# Search Controls
with st.container():
    col1, col2, col3 = st.columns([1.3, 1.3, 0.8])
    with col1:
        selected_location = st.selectbox("📌 Target Locality", VIPTO_LOCATIONS, index=0)
        if selected_location == "Custom Locality...":
            locality = st.text_input("Enter custom locality & city", placeholder="e.g., Wakad, Pune")
        else:
            locality = selected_location

    with col2:
        category = st.selectbox("🏷️ Business Category (Vipto CRM)", VIPTO_CATEGORIES, index=0)

    with col3:
        st.markdown("<div style='height: 1.7rem;'></div>", unsafe_allow_html=True)
        discover_clicked = st.button("🚀 Discover Sellers", type="primary", use_container_width=True)

# Discovery Execution
if discover_clicked:
    if not locality or not locality.strip():
        st.warning("Please enter a valid locality name.")
    else:
        with st.spinner(f"Scanning Google Maps for '{category}' in '{locality}'..."):
            data = fetch_nearby_sellers(
                locality.strip(),
                category,
                max_results=max_results,
                created_by=created_by
            )
            if not data:
                st.warning("No results found. Try a broader locality name or re-run.")
            else:
                new_df = pd.DataFrame(data)
                existing_df = (
                    pd.read_csv(existing_upload, dtype=str).fillna("")
                    if existing_upload
                    else load_existing_records()
                )
                new_df = flag_duplicates(new_df, existing_df)

                # Auto-uncheck rows with missing phone numbers to prevent Vipto CRM validation errors
                phone_series = new_df["WhatsApp/Phone Number"].astype(str).str.strip()
                has_valid_phone = (phone_series != "N/A") & (phone_series != "") & (phone_series.str.lower() != "nan")
                new_df.insert(0, "Select", (new_df["Duplicate?"] == "No") & has_valid_phone)

                st.session_state["results_df"] = new_df
                st.session_state["last_locality"] = locality.strip()
                st.session_state["last_category"] = category

# Results & Export Section
if "results_df" in st.session_state:
    df = st.session_state["results_df"]
    total_found = len(df)
    dup_count = int((df["Duplicate?"] != "No").sum())
    phone_series = df["WhatsApp/Phone Number"].astype(str).str.strip()
    missing_phone_count = int(((phone_series == "N/A") | (phone_series == "") | (phone_series.str.lower() == "nan")).sum())
    ready_count = int(df["Select"].sum())

    st.markdown("<br>", unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Total Discovered</div>
            <div class="metric-value" style="color: #818cf8;">{total_found}</div>
        </div>""", unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Ready to Import</div>
            <div class="metric-value" style="color: #34d399;">{ready_count}</div>
        </div>""", unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Duplicates Flagged</div>
            <div class="metric-value" style="color: #fbbf24;">{dup_count}</div>
        </div>""", unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-label">Missing Phone</div>
            <div class="metric-value" style="color: #f87171;">{missing_phone_count}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader(f"📋 Review Sellers — {st.session_state['last_category']} in {st.session_state['last_locality']}")

    edited_df = st.data_editor(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Google Maps Link": st.column_config.LinkColumn("Google Maps Link", display_text="Open Maps ↗"),
            "Select": st.column_config.CheckboxColumn("Include", default=True)
        }
    )

    approved = edited_df[edited_df["Select"] == True]
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button(f"✅ Save {len(approved)} Selected to Local CRM DB", use_container_width=True):
            save_to_crm_db(approved)
            st.success(f"Saved {len(approved)} verified sellers to data/crm_records.csv!")
    with c2:
        safe_loc = st.session_state["last_locality"].replace(",", "").replace(" ", "_")
        safe_cat = st.session_state["last_category"].replace("&", "and").replace(" ", "_")
        csv_data = approved[COLUMNS].to_csv(index=False).encode("utf-8")
        st.download_button(
            label=f"📥 Download CRM-Ready CSV ({len(approved)} rows)",
            data=csv_data,
            file_name=f"vipto_{safe_cat}_{safe_loc}.csv",
            mime="text/csv",
            use_container_width=True
        )