

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from db_connection import get_connection

st.set_page_config(
    page_title="UrbanPulse NYC",
    page_icon="🏙️",
    layout="wide"
)

st.title("UrbanPulse NYC")
st.subheader("311 Service Request Analysis")

# Connect to MySQL


try:
    conn = get_connection()
    cursor = conn.cursor()

except Exception:
    st.error("Unable to connect to MySQL database.")
    st.stop()

query = """
SELECT *
FROM urbanpulse_cleaned;
"""

cursor.execute(query)

result = cursor.fetchall()

columns = [column[0] for column in cursor.description]

df = pd.DataFrame(result, columns=columns)

cursor.close()
conn.close()

# Display dataset information
st.write("Total Records:", len(df))

st.dataframe(df.head())

st.subheader("Dataset Information")
st.write("Number of Rows:", df.shape[0])
st.write("Number of Columns:", df.shape[1])

data_info = pd.DataFrame({
    "Features": df.columns,
    "Data Types": df.dtypes.astype(str).values
})

st.dataframe(data_info)


st.subheader("Filter Service Requests")

# Date Filter
start_date = st.date_input(
    "Select Start Date",
    value=df["created_date"].min().date()
)

end_date = st.date_input(
    "Select End Date",
    value=df["created_date"].max().date()
)

# Borough Filter
borough_list = ["All"] + sorted(df["borough"].dropna().unique().tolist())

selected_borough = st.selectbox(
    "Select Borough",
    borough_list
)

# Complaint Type Filter
complaint_list = ["All"] + sorted(df["complaint_type"].dropna().unique().tolist())

selected_complaint = st.selectbox(
    "Select Complaint Type",
    complaint_list
)

# Create a copy of the original dataset
filtered_df = df.copy()

# Apply Date Filter
filtered_df = filtered_df[
    (filtered_df["created_date"].dt.date >= start_date) &
    (filtered_df["created_date"].dt.date <= end_date)
]

# Apply Borough Filter
if selected_borough != "All":
    filtered_df = filtered_df[
        filtered_df["borough"] == selected_borough
    ]

# Apply Complaint Type Filter
if selected_complaint != "All":
    filtered_df = filtered_df[
        filtered_df["complaint_type"] == selected_complaint
    ]

# Display filtered records count
st.subheader("Filtered Results")

st.write("Total Filtered Records:", len(filtered_df))
st.subheader("Filtered Records Preview")


if len(filtered_df) > 0:
    st.dataframe(filtered_df.head(20))
else:
    st.warning("No records found for the selected filters.")
import statistics



  # KPI Calculations

  # 1. Total Requests
total_requests = filtered_df["unique_key"].nunique()

  # 2. Recorded Closure
recorded_closure = (
    filtered_df["is_closed"].sum() / len(filtered_df) * 100
    if len(filtered_df) > 0 else 0
  )

  # 3. Open Requests
open_requests = (filtered_df["is_closed"] == 0).sum()

  # 4. Median Resolution
valid_resolution = filtered_df["resolution_hours"].dropna()

median_resolution = (
    statistics.median(valid_resolution)
    if len(valid_resolution) > 0 else 0
 )

  # 5. Over 72 Hours
over_72_hours = (
    (valid_resolution > 72).sum() / len(valid_resolution) * 100
    if len(valid_resolution) > 0 else 0
 )

st.subheader("UrbanPulse NYC - Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Total Requests",
    f"{total_requests:,}"
 )

col2.metric(
    "Recorded Closure",
    f"{recorded_closure:.2f}%"
 )

col3.metric(
    "Open Requests",
    f"{open_requests:,}"
 )

col4.metric(
    "Median Resolution (Hours)",
    f"{median_resolution:.2f}"
 )

col5.metric(
    "Over 72 Hours",
    f"{over_72_hours:.2f}%"
 )

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "Dashboard",
        "Complaint Analysis",
        "Agency Analysis",
        "Borough Analysis",
        "Time Analysis",
        "Resolution Analysis"
    ]
 )

if page == "Dashboard":

    st.subheader("Dashboard Overview")
    st.write("Welcome to UrbanPulse NYC Dashboard")

elif page == "Complaint Analysis":

    st.subheader("Top 10 Complaint Categories")

    complaint_counts = (
        filtered_df["complaint_type"]
        .value_counts()
        .head(10)
    )

    st.bar_chart(complaint_counts)

    st.subheader("Complaint Count Table")

    st.dataframe(
        complaint_counts.reset_index()
    )

elif page == "Agency Analysis":

    st.subheader("Agency Workload Distribution")

    agency_counts = (
        filtered_df["agency"]
        .value_counts()
        .head(10)
    )

    st.bar_chart(agency_counts)

    st.subheader("Agency Count Table")

    st.dataframe(
        agency_counts.reset_index()
    )

elif page == "Borough Analysis":

    st.subheader("Request Volume by Borough")

    borough_counts = (
        filtered_df["borough"]
        .value_counts()
    )

    st.bar_chart(borough_counts)

    st.subheader("Borough Count Table")

    st.dataframe(
        borough_counts.reset_index()
    )

elif page == "Time Analysis":

    st.subheader("Request Trends Over Time")

    # 1. Monthly Request Trend
    st.write("Monthly Request Trend")

    monthly_counts = filtered_df["month"].value_counts().sort_index()

    st.bar_chart(monthly_counts)

    # 2. Weekday Request Distribution
    st.write("Requests by Weekday")

    weekday_counts = filtered_df["weekday"].value_counts()

    st.bar_chart(weekday_counts)

    # 3. Hourly Request Distribution
    st.write("Requests by Hour")

    hourly_counts = filtered_df["hour"].value_counts().sort_index()

    st.bar_chart(hourly_counts)

elif page == "Resolution Analysis":

    st.subheader("Resolution Time Analysis")

    # Keep only valid resolution values
resolution_df = filtered_df[
        filtered_df["resolution_hours"].notna()
    ]

    # 1. Resolution Time Distribution
st.write("Resolution Time Distribution")

import matplotlib.pyplot as plt

fig, ax = plt.subplots()

ax.hist(
    resolution_df["resolution_hours"],
    bins=10
)

ax.set_xlabel("Resolution Hours")
ax.set_ylabel("Number of Complaints")
ax.set_title("Resolution Time Distribution")

st.pyplot(fig)

plt.close(fig)

# 2. Median Resolution by Complaint Category
st.write("Median Resolution by Complaint Category")

category_median = (
        resolution_df.groupby("complaint_type")["resolution_hours"]
        .median()
        .sort_values(ascending=False)
        .head(10)
    )

st.bar_chart(category_median)



    # 3. Long-Duration Complaints
st.write("Complaints Taking More Than 72 Hours")

long_duration = resolution_df[
        resolution_df["resolution_hours"] > 72
    ]

st.dataframe(
        long_duration[
            ["unique_key", "complaint_type", "agency",
             "borough", "resolution_hours"]
        ].head(20)
    )



