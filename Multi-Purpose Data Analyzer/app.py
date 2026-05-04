from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Lucky Sharma | Multi-Purpose Data Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

def normalize_name(name: str) -> str:
    return str(name).strip().lower().replace("_", " ").replace("-", " ")


def to_number(series: pd.Series) -> pd.Series:
    return pd.to_numeric(
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("₹", "", regex=False)
        .str.replace("$", "", regex=False)
        .str.strip(),
        errors="coerce",
    )


def format_inr(value: float) -> str:
    return f"₹{value:,.0f}"


def safe_read_csv(uploaded_file):
    try:
        return pd.read_csv(uploaded_file, encoding="utf-8")
    except UnicodeDecodeError:
        uploaded_file.seek(0)
        return pd.read_csv(uploaded_file, encoding="latin1")
    except Exception:
        uploaded_file.seek(0)
        return pd.read_csv(uploaded_file)


def detect_best_date_column(df: pd.DataFrame):
    best_col = None
    best_score = -1
    for col in df.columns:
        parsed = pd.to_datetime(df[col], errors="coerce", dayfirst=True)
        score = parsed.notna().sum()
        if score > best_score:
            best_score = score
            best_col = col
    return best_col if best_score > 0 else None


def detect_best_numeric_column(df: pd.DataFrame, exclude=None):
    exclude = exclude or []
    best_col = None
    best_score = -1
    for col in df.columns:
        if col in exclude:
            continue
        parsed = to_number(df[col])
        score = parsed.notna().sum()
        if score > best_score:
            best_score = score
            best_col = col
    return best_col if best_score > 0 else None


logo_path = Path(__file__).parent / "logo.png"


def show_logo(width=120):
    if logo_path.exists():
        st.image(str(logo_path), width=width)
        return True
    return False


st.markdown("""
<style>
.main {
    background: linear-gradient(180deg, #f8fbff 0%, #eef4ff 100%);
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #dbe7ff;
    padding: 14px;
    border-radius: 16px;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.08);
}
.custom-hero {
    background: linear-gradient(135deg, #1d4ed8 0%, #2563eb 45%, #60a5fa 100%);
    padding: 28px;
    border-radius: 22px;
    color: white;
    box-shadow: 0 12px 30px rgba(37, 99, 235, 0.22);
    margin-bottom: 18px;
}
.hero-content h1 {
    margin: 0;
    font-size: 34px;
}
.hero-content p {
    margin-top: 10px;
    font-size: 16px;
    line-height: 1.6;
}
.owner-badge {
    display: inline-block;
    background: rgba(255,255,255,0.18);
    padding: 8px 14px;
    border-radius: 999px;
    margin-top: 14px;
    font-weight: 600;
}
.custom-card {
    background: white;
    border: 1px solid #dbe7ff;
    padding: 16px;
    border-radius: 18px;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.06);
}
.footer-box {
    margin-top: 28px;
    padding: 18px;
    border-radius: 16px;
    background: #0f172a;
    color: white;
    text-align: center;
}
.info-box {
    background: #ffffff;
    border: 1px solid #dbe7ff;
    padding: 14px;
    border-radius: 16px;
    box-shadow: 0 6px 18px rgba(37, 99, 235, 0.05);
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)


SAMPLE_SALES_DATA = [
    {"date": "2025-01-05", "region": "North", "category": "Electronics", "product": "Laptop", "customer": "Aarav Sharma", "units": 4, "unitPrice": 52000},
    {"date": "2025-01-08", "region": "South", "category": "Fashion", "product": "Jacket", "customer": "Priya Verma", "units": 7, "unitPrice": 2400},
    {"date": "2025-01-10", "region": "West", "category": "Home", "product": "Mixer", "customer": "Rohit Jain", "units": 6, "unitPrice": 3800},
    {"date": "2025-01-12", "region": "East", "category": "Electronics", "product": "Phone", "customer": "Neha Singh", "units": 10, "unitPrice": 18000},
    {"date": "2025-01-14", "region": "North", "category": "Beauty", "product": "Skincare Kit", "customer": "Ananya Gupta", "units": 8, "unitPrice": 1600},
    {"date": "2025-02-01", "region": "South", "category": "Electronics", "product": "Tablet", "customer": "Riya Sharma", "units": 5, "unitPrice": 25000},
]

SAMPLE_HR_DATA = [
    {"CustomerID": "C101", "Name": "Aman Sharma", "Age": 25, "Gender": "Male", "City": "Jaipur", "WorkExperience": 2, "JoinDate": "2023-01-15", "Salary": 32000, "Department": "Sales", "Email": "aman@example.com", "Phone": "9000000001", "Status": "Active"},
    {"CustomerID": "C102", "Name": "Pooja Verma", "Age": 28, "Gender": "Female", "City": "Delhi", "WorkExperience": 4, "JoinDate": "2022-05-10", "Salary": 45000, "Department": "HR", "Email": "pooja@example.com", "Phone": "9000000002", "Status": "Active"},
    {"CustomerID": "C103", "Name": "Rohit Jain", "Age": 31, "Gender": "Male", "City": "Mumbai", "WorkExperience": 6, "JoinDate": "2021-03-22", "Salary": 58000, "Department": "IT", "Email": "rohit@example.com", "Phone": "9000000003", "Status": "Inactive"},
    {"CustomerID": "C104", "Name": "Neha Singh", "Age": 27, "Gender": "Female", "City": "Pune", "WorkExperience": 3, "JoinDate": "2024-02-01", "Salary": 39000, "Department": "Finance", "Email": "neha@example.com", "Phone": "9000000004", "Status": "Active"},
]

MONTH_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def detect_dataset_type(df: pd.DataFrame):
    cols = [normalize_name(c) for c in df.columns]

    sales_keywords = [
        "date", "order date", "sales date", "transaction date", "region", "category",
        "product", "customer", "units", "quantity", "qty", "price", "revenue", "sales", "amount"
    ]
    hr_keywords = [
        "customerid", "employeeid", "name", "age", "gender", "city", "workexperience",
        "join date", "joindate", "salary", "department", "email", "phone", "status"
    ]

    sales_score = 0
    hr_score = 0

    for col in cols:
        if any(k in col for k in sales_keywords):
            sales_score += 1
        if any(k in col for k in hr_keywords):
            hr_score += 1

    if sales_score >= hr_score and sales_score >= 3:
        return "sales"
    if hr_score >= 3:
        return "hr"
    return "generic"


SALES_ALIASES = {
    "date": ["date", "order date", "sales date", "transaction date", "invoice date", "bill date", "created date", "order_date", "sales_date"],
    "region": ["region", "area", "zone", "location", "state", "territory", "city"],
    "category": ["category", "product category", "segment", "type", "group"],
    "product": ["product", "item", "product name", "item name", "product_name", "item_name", "name"],
    "customer": ["customer", "customer name", "client", "buyer", "consumer", "customer_name", "client name"],
    "units": ["units", "quantity", "qty", "items sold", "volume", "unit sold", "sold qty", "pieces"],
    "unitPrice": ["unitprice", "unit price", "price", "selling price", "rate", "unit_price", "mrp"],
    "revenue": ["revenue", "sales", "amount", "total sales", "sale amount", "income", "total", "net sales", "sales amount"],
}

def find_column(df_columns, aliases):
    normalized_map = {normalize_name(col): col for col in df_columns}
    for alias in aliases:
        alias_norm = normalize_name(alias)
        if alias_norm in normalized_map:
            return normalized_map[alias_norm]
    return None

def smart_map_columns(df: pd.DataFrame, alias_dict: dict):
    mapped = {}
    for target, aliases in alias_dict.items():
        found = find_column(df.columns, aliases)
        if found:
            mapped[target] = found
    return mapped

def clean_sales_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    df = df.dropna(axis=0, how="all").dropna(axis=1, how="all")

    if df.empty:
        return pd.DataFrame()

    column_map = smart_map_columns(df, SALES_ALIASES)

    if "date" not in column_map:
        auto_date = detect_best_date_column(df)
        if auto_date:
            column_map["date"] = auto_date

    if "revenue" not in column_map and "unitPrice" not in column_map:
        auto_numeric = detect_best_numeric_column(df, exclude=[column_map.get("units", "")])
        if auto_numeric:
            column_map["revenue"] = auto_numeric

    cleaned = pd.DataFrame()
    cleaned["date"] = df[column_map["date"]] if "date" in column_map else None
    cleaned["region"] = df[column_map["region"]] if "region" in column_map else "Unknown"
    cleaned["category"] = df[column_map["category"]] if "category" in column_map else "General"
    cleaned["product"] = df[column_map["product"]] if "product" in column_map else "Unknown Product"
    cleaned["customer"] = df[column_map["customer"]] if "customer" in column_map else "Unknown Customer"
    cleaned["units"] = df[column_map["units"]] if "units" in column_map else 1
    cleaned["unitPrice"] = df[column_map["unitPrice"]] if "unitPrice" in column_map else None
    cleaned["revenue"] = df[column_map["revenue"]] if "revenue" in column_map else None

    cleaned["date"] = pd.to_datetime(cleaned["date"], errors="coerce", dayfirst=True)
    cleaned["units"] = to_number(cleaned["units"]).fillna(1)
    cleaned["unitPrice"] = to_number(cleaned["unitPrice"])
    cleaned["revenue"] = to_number(cleaned["revenue"])

    if cleaned["revenue"].isna().all():
        cleaned["unitPrice"] = cleaned["unitPrice"].fillna(0)
        cleaned["revenue"] = cleaned["units"] * cleaned["unitPrice"]
    else:
        cleaned["revenue"] = cleaned["revenue"].fillna(cleaned["units"] * cleaned["unitPrice"].fillna(0))

    cleaned = cleaned.dropna(subset=["date"]).copy()
    if cleaned.empty:
        return pd.DataFrame()

    cleaned["region"] = cleaned["region"].astype(str).str.strip()
    cleaned["category"] = cleaned["category"].astype(str).str.strip()
    cleaned["product"] = cleaned["product"].astype(str).str.strip()
    cleaned["customer"] = cleaned["customer"].astype(str).str.strip()

    cleaned = cleaned[(cleaned["units"] >= 0) & (cleaned["revenue"] >= 0)].copy()
    if cleaned.empty:
        return pd.DataFrame()

    cleaned["month"] = cleaned["date"].dt.strftime("%b")
    cleaned["date"] = cleaned["date"].dt.strftime("%Y-%m-%d")
    return cleaned


def clean_hr_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]

    rename_map = {}
    for col in df.columns:
        n = normalize_name(col)

        if "customerid" in n or "employeeid" in n or n == "id":
            rename_map[col] = "CustomerID"
        elif n == "name" or "employee name" in n or "customer name" in n:
            rename_map[col] = "Name"
        elif "age" in n:
            rename_map[col] = "Age"
        elif "gender" in n:
            rename_map[col] = "Gender"
        elif "city" in n:
            rename_map[col] = "City"
        elif "workexperience" in n or "experience" in n:
            rename_map[col] = "WorkExperience"
        elif "joindate" in n or "join date" in n:
            rename_map[col] = "JoinDate"
        elif "salary" in n:
            rename_map[col] = "Salary"
        elif "department" in n:
            rename_map[col] = "Department"
        elif "email" in n:
            rename_map[col] = "Email"
        elif "phone" in n or "mobile" in n or "contact" in n:
            rename_map[col] = "Phone"
        elif "status" in n:
            rename_map[col] = "Status"

    df = df.rename(columns=rename_map)

    final_cols = [
        "CustomerID", "Name", "Age", "Gender", "City", "WorkExperience",
        "JoinDate", "Salary", "Department", "Email", "Phone", "Status"
    ]

    for col in final_cols:
        if col not in df.columns:
            df[col] = ""

    df["Age"] = to_number(df["Age"])
    df["WorkExperience"] = to_number(df["WorkExperience"])
    df["Salary"] = to_number(df["Salary"])
    df["JoinDate"] = pd.to_datetime(df["JoinDate"], errors="coerce", dayfirst=True)

    return df[final_cols]



def sales_summary(df: pd.DataFrame):
    if df.empty:
        return "No summary available."
    total_revenue = df["revenue"].sum()
    total_orders = len(df)
    top_region = df.groupby("region")["revenue"].sum().idxmax() if "region" in df.columns else "N/A"
    top_product = df.groupby("product")["revenue"].sum().idxmax() if "product" in df.columns else "N/A"
    return f"Total revenue is {format_inr(total_revenue)} from {total_orders} orders. Top region is {top_region} and top product is {top_product}."

def hr_summary(df: pd.DataFrame):
    if df.empty:
        return "No summary available."
    total_people = len(df)
    avg_salary = df["Salary"].dropna().mean() if "Salary" in df.columns else 0
    top_department = "N/A"
    if "Department" in df.columns and df["Department"].astype(str).str.strip().ne("").any():
        top_department = df["Department"].astype(str).value_counts().idxmax()
    return f"Total records are {total_people}. Average salary is {format_inr(avg_salary) if pd.notna(avg_salary) else '₹0'}. Largest department is {top_department}."

def generic_summary(df: pd.DataFrame):
    if df.empty:
        return "No summary available."
    return f"The uploaded file has {len(df)} rows and {len(df.columns)} columns. Use the preview and download options to inspect the dataset."



show_logo(120)

st.markdown('''
<div class="custom-hero">
    <div class="hero-content">
        <h1>Multi-Purpose Data Analyzer</h1>
        <p>
            Tools: Python, Pandas, Power BI<br>
            Upload sales, employee, customer, or generic CSV files and get instant analysis,
            charts, filters, summaries, and downloadable cleaned data.
        </p>
        <div class="owner-badge">Developed by Lucky Sharma</div>
    </div>
</div>
''', unsafe_allow_html=True)


raw_df = None
dataset_type = "sales"
search_text = ""
selected_filter = "All"

with st.sidebar:
    if logo_path.exists():
        st.image(str(logo_path), width=140)
    else:
        st.warning("logo.png not found")

    st.header("Upload & Filters")
    st.markdown("**Owner:** Lucky Sharma")
    uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])

    if uploaded_file is not None:
        raw_df = safe_read_csv(uploaded_file)
        dataset_type = detect_dataset_type(raw_df)

        st.markdown(
            '<div class="info-box"><b>Detected Dataset Type:</b><br>' + dataset_type.upper() + '</div>',
            unsafe_allow_html=True
        )
        st.markdown(
            '<div class="info-box"><b>Detected Columns:</b><br>' + ", ".join([str(c) for c in raw_df.columns]) + '</div>',
            unsafe_allow_html=True
        )
    else:
        raw_df = pd.DataFrame(SAMPLE_SALES_DATA)
        dataset_type = "sales"
        st.info("Sample sales data loaded.")

if dataset_type == "sales":
    df = clean_sales_dataframe(raw_df)
    if df.empty:
        st.warning("Uploaded file could not be analyzed as sales data. Sample sales data is loaded instead.")
        df = clean_sales_dataframe(pd.DataFrame(SAMPLE_SALES_DATA))

    with st.sidebar:
        search_text = st.text_input("Search product, category, customer, region")
        region_options = ["All"] + sorted(df["region"].dropna().unique().tolist())
        selected_filter = st.selectbox("Select Region", region_options)

    filtered_df = df.copy()

    if search_text:
        mask = (
            filtered_df["product"].str.lower().str.contains(search_text.lower(), na=False) |
            filtered_df["category"].str.lower().str.contains(search_text.lower(), na=False) |
            filtered_df["customer"].str.lower().str.contains(search_text.lower(), na=False) |
            filtered_df["region"].str.lower().str.contains(search_text.lower(), na=False)
        )
        filtered_df = filtered_df[mask]

    if selected_filter != "All":
        filtered_df = filtered_df[filtered_df["region"] == selected_filter]

    total_revenue = filtered_df["revenue"].sum() if not filtered_df.empty else 0
    total_orders = len(filtered_df)
    total_units = filtered_df["units"].sum() if not filtered_df.empty else 0
    avg_order_value = total_revenue / total_orders if total_orders else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Revenue", format_inr(total_revenue))
    c2.metric("Total Orders", f"{total_orders}")
    c3.metric("Units Sold", f"{int(total_units)}")
    c4.metric("Avg Order Value", format_inr(avg_order_value))

    l1, l2 = st.columns([2, 1])
    with l1:
        st.subheader("Auto Business Summary")
        st.markdown(f'<div class="info-box">{sales_summary(filtered_df)}</div>', unsafe_allow_html=True)
    with l2:
        st.subheader("Dataset Info")
        st.markdown(
            f'<div class="info-box"><b>Rows:</b> {len(filtered_df)}<br><b>Columns:</b> {len(filtered_df.columns)}</div>',
            unsafe_allow_html=True
        )

    if not filtered_df.empty:
        monthly_revenue = filtered_df.groupby("month", as_index=False)["revenue"].sum()
        monthly_revenue["month"] = pd.Categorical(monthly_revenue["month"], categories=MONTH_ORDER, ordered=True)
        monthly_revenue = monthly_revenue.sort_values("month")

        category_revenue = filtered_df.groupby("category", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
        region_revenue = filtered_df.groupby("region", as_index=False)["revenue"].sum().sort_values("revenue", ascending=False)
        top_products = (
            filtered_df.groupby("product", as_index=False)
            .agg({"revenue": "sum", "units": "sum"})
            .sort_values("revenue", ascending=False)
            .head(5)
        )

        top_region = region_revenue.iloc[0]["region"] if not region_revenue.empty else "-"
        best_category = category_revenue.iloc[0]["category"] if not category_revenue.empty else "-"
        best_product = top_products.iloc[0]["product"] if not top_products.empty else "-"

        a, b, c = st.columns(3)
        a.markdown(f'<div class="custom-card"><b>Top Region</b><br>{top_region}</div>', unsafe_allow_html=True)
        b.markdown(f'<div class="custom-card"><b>Best Category</b><br>{best_category}</div>', unsafe_allow_html=True)
        c.markdown(f'<div class="custom-card"><b>Top Product</b><br>{best_product}</div>', unsafe_allow_html=True)

        p1, p2 = st.columns(2)
        with p1:
            fig_line = px.line(monthly_revenue, x="month", y="revenue", title="Monthly Revenue Trend", markers=True)
            st.plotly_chart(fig_line, use_container_width=True)
        with p2:
            fig_pie = px.pie(region_revenue, names="region", values="revenue", title="Revenue by Region")
            st.plotly_chart(fig_pie, use_container_width=True)

        p3, p4 = st.columns(2)
        with p3:
            fig_bar = px.bar(category_revenue, x="category", y="revenue", title="Category Revenue")
            st.plotly_chart(fig_bar, use_container_width=True)
        with p4:
            st.subheader("Top Performing Products")
            show_top = top_products.copy()
            show_top["revenue"] = show_top["revenue"].map(format_inr)
            st.dataframe(show_top, use_container_width=True, hide_index=True)

        st.subheader("Sales Transactions")
        display_df = filtered_df.copy()
        display_df["unitPrice"] = display_df["unitPrice"].map(lambda x: format_inr(x) if pd.notna(x) else "₹0")
        display_df["revenue"] = display_df["revenue"].map(format_inr)
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Analyzed Data CSV",
            data=csv_data,
            file_name="sales_analysis_report.csv",
            mime="text/csv",
        )

elif dataset_type == "hr":
    df = clean_hr_dataframe(raw_df)
    if df.empty:
        st.warning("Uploaded file could not be analyzed as HR data. Sample HR data is loaded instead.")
        df = clean_hr_dataframe(pd.DataFrame(SAMPLE_HR_DATA))

    with st.sidebar:
        search_text = st.text_input("Search name, department, city, status")
        dept_options = ["All"] + sorted([x for x in df["Department"].astype(str).unique().tolist() if str(x).strip() != ""])
        selected_filter = st.selectbox("Select Department", dept_options)

    filtered_df = df.copy()

    if search_text:
        mask = (
            filtered_df["Name"].astype(str).str.lower().str.contains(search_text.lower(), na=False) |
            filtered_df["Department"].astype(str).str.lower().str.contains(search_text.lower(), na=False) |
            filtered_df["City"].astype(str).str.lower().str.contains(search_text.lower(), na=False) |
            filtered_df["Status"].astype(str).str.lower().str.contains(search_text.lower(), na=False)
        )
        filtered_df = filtered_df[mask]

    if selected_filter != "All":
        filtered_df = filtered_df[filtered_df["Department"] == selected_filter]

    total_people = len(filtered_df)
    avg_salary = filtered_df["Salary"].dropna().mean() if "Salary" in filtered_df.columns else 0
    avg_age = filtered_df["Age"].dropna().mean() if "Age" in filtered_df.columns else 0
    avg_exp = filtered_df["WorkExperience"].dropna().mean() if "WorkExperience" in filtered_df.columns else 0

    h1, h2, h3, h4 = st.columns(4)
    h1.metric("Total Records", f"{total_people}")
    h2.metric("Average Salary", format_inr(avg_salary) if pd.notna(avg_salary) else "₹0")
    h3.metric("Average Age", f"{avg_age:.1f}" if pd.notna(avg_age) else "0")
    h4.metric("Avg Experience", f"{avg_exp:.1f} yrs" if pd.notna(avg_exp) else "0 yrs")

    x1, x2 = st.columns([2, 1])
    with x1:
        st.subheader("Auto HR Summary")
        st.markdown(f'<div class="info-box">{hr_summary(filtered_df)}</div>', unsafe_allow_html=True)
    with x2:
        st.subheader("Dataset Info")
        st.markdown(
            f'<div class="info-box"><b>Rows:</b> {len(filtered_df)}<br><b>Columns:</b> {len(filtered_df.columns)}</div>',
            unsafe_allow_html=True
        )

    if not filtered_df.empty:
        dept_count = filtered_df["Department"].astype(str).value_counts().reset_index()
        dept_count.columns = ["Department", "Count"]
        # line 561 (ADD THIS)
        filtered_df = filtered_df.loc[:, ~filtered_df.columns.duplicated()]

        status_count = filtered_df["Status"].astype(str).value_counts().reset_index()


        status_count = filtered_df["Status"].astype(str).value_counts().reset_index()
        status_count.columns = ["Status", "Count"]

        city_count = filtered_df["City"].astype(str).value_counts().reset_index().head(10)
        city_count.columns = ["City", "Count"]

        salary_df = filtered_df.dropna(subset=["Salary"]).copy()

        y1, y2 = st.columns(2)
        with y1:
            fig_bar = px.bar(dept_count, x="Department", y="Count", title="Department-wise Count")
            st.plotly_chart(fig_bar, use_container_width=True)
        with y2:
            fig_pie = px.pie(status_count, names="Status", values="Count", title="Status Distribution")
            st.plotly_chart(fig_pie, use_container_width=True)

        y3, y4 = st.columns(2)
        with y3:
            fig_city = px.bar(city_count, x="City", y="Count", title="Top Cities")
            st.plotly_chart(fig_city, use_container_width=True)
        with y4:
            if not salary_df.empty:
                fig_salary = px.histogram(salary_df, x="Salary", nbins=10, title="Salary Distribution")
                st.plotly_chart(fig_salary, use_container_width=True)
            else:
                st.info("Salary data not available for chart.")

        st.subheader("Employee / Customer Records")
        display_df = filtered_df.copy()
        if "Salary" in display_df.columns:
            display_df["Salary"] = display_df["Salary"].map(lambda x: format_inr(x) if pd.notna(x) else "")
        if "JoinDate" in display_df.columns:
            display_df["JoinDate"] = display_df["JoinDate"].dt.strftime("%Y-%m-%d")
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Analyzed Data CSV",
            data=csv_data,
            file_name="hr_customer_analysis_report.csv",
            mime="text/csv",
        )

else:
    df = raw_df.copy()

    with st.sidebar:
        search_text = st.text_input("Search any value")

    filtered_df = df.copy()

    if search_text:
        mask = filtered_df.astype(str).apply(
            lambda col: col.str.lower().str.contains(search_text.lower(), na=False)
        )
        filtered_df = filtered_df[mask.any(axis=1)]

    g1, g2, g3 = st.columns(3)
    g1.metric("Rows", f"{len(filtered_df)}")
    g2.metric("Columns", f"{len(filtered_df.columns)}")
    g3.metric("Missing Values", f"{int(filtered_df.isna().sum().sum())}")

    st.subheader("Auto Dataset Summary")
    st.markdown(f'<div class="info-box">{generic_summary(filtered_df)}</div>', unsafe_allow_html=True)

    st.subheader("Generic Data Preview")
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

    numeric_cols = filtered_df.select_dtypes(include="number").columns.tolist()
    if numeric_cols:
        chosen_numeric = st.selectbox("Select numeric column for chart", numeric_cols)
        fig_generic = px.histogram(filtered_df, x=chosen_numeric, nbins=15, title=f"{chosen_numeric} Distribution")
        st.plotly_chart(fig_generic, use_container_width=True)

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Data CSV",
        data=csv_data,
        file_name="generic_analysis_report.csv",
        mime="text/csv",
    )


if raw_df is not None:
    with st.expander("Preview Original Uploaded Data"):
        st.dataframe(raw_df.head(20), use_container_width=True)


st.markdown("""
<div class="footer-box">
    <b>Lucky Sharma</b><br>
    © 2026 Lucky Sharma. All rights reserved.<br>
    Multi-Purpose Data Analyzer | Python • Pandas • Power BI
</div>
""", unsafe_allow_html=True)