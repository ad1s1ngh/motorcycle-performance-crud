import streamlit as st
import pandas as pd
from db_operations import (
    initialize_database,
    insert_motorcycle,
    fetch_motorcycles,
    fetch_motorcycle_by_id,
    update_motorcycle,
    delete_motorcycle,
    MYSQL_CONFIG
)

st.set_page_config(
    page_title="Motorcycle Performance Analysis",
    page_icon="🏍️",
    layout="wide"
)

# --- Header ---
st.title("🏍️ Motorcycle Performance Analysis System")
st.caption("Interactive CRUD Web Application using Python Streamlit & DB-API (SQLite / MySQL)")

# --- Database Selection Section ---
st.subheader("Database Selection")
col_db1, col_db2, col_db3 = st.columns([2, 2, 2])

with col_db1:
    db_type = st.radio(
        "Choose Database Backend:",
        options=["SQLite", "MySQL"],
        horizontal=True
    )

mysql_cfg = MYSQL_CONFIG.copy()
if db_type == "MySQL":
    with st.expander("MySQL Connection Settings", expanded=False):
        c1, c2, c3, c4 = st.columns(4)
        mysql_cfg["host"] = c1.text_input("Host", value=MYSQL_CONFIG["host"])
        mysql_cfg["user"] = c2.text_input("User", value=MYSQL_CONFIG["user"])
        mysql_cfg["password"] = c3.text_input("Password", value=MYSQL_CONFIG["password"], type="password")
        mysql_cfg["database"] = c4.text_input("Database", value=MYSQL_CONFIG["database"])

is_connected, status_msg = initialize_database(db_type, mysql_cfg)

with col_db2:
    st.metric(label="Active Database", value=db_type)

with col_db3:
    if is_connected:
        st.success("Status: Connected")
    else:
        st.error("Status: Disconnected")
        st.warning(status_msg)

st.divider()

# --- Navigation ---
st.subheader("Navigation")
operation = st.segmented_control(
    "Select CRUD Operation:",
    options=["Create", "Read", "Update", "Delete"],
    default="Read"
)

if not operation:
    operation = "Read"

st.divider()

# ==========================================
# 1. CREATE - Insert New Motorcycle Record
# ==========================================
if operation == "Create":
    st.subheader("Add New Motorcycle Performance Record")
    with st.form("create_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            brand = st.text_input("Brand *", placeholder="e.g., Royal Enfield, KTM, Yamaha")
            engine_cc = st.number_input("Engine Displacement (cc) *", min_value=50, max_value=2500, value=350, step=1)
            torque_nm = st.number_input("Peak Torque (Nm) *", min_value=1.0, max_value=300.0, value=27.0, step=0.5)
            zero_to_hundred = st.number_input("0-100 km/h Acceleration (seconds) *", min_value=1.5, max_value=30.0, value=8.5, step=0.1)

        with col2:
            model_name = st.text_input("Model Name *", placeholder="e.g., Classic 350, Duke 390")
            horsepower_bhp = st.number_input("Max Power (BHP) *", min_value=1.0, max_value=400.0, value=20.2, step=0.5)
            top_speed = st.number_input("Top Speed (km/h) *", min_value=40, max_value=450, value=120, step=1)
            mileage_kmpl = st.number_input("Mileage (km/l) *", min_value=5.0, max_value=100.0, value=35.0, step=0.5)

        submitted = st.form_submit_button("Insert Record", type="primary")

        if submitted:
            if not brand.strip() or not model_name.strip():
                st.error("Validation Error: Both Brand and Model Name are required.")
            elif not is_connected:
                st.error("Cannot insert record: Database is not connected.")
            else:
                record_data = (
                    brand.strip(),
                    model_name.strip(),
                    int(engine_cc),
                    round(float(horsepower_bhp), 2),
                    round(float(torque_nm), 2),
                    int(top_speed),
                    round(float(zero_to_hundred), 2),
                    round(float(mileage_kmpl), 2)
                )
                ok, msg = insert_motorcycle(db_type, record_data, mysql_cfg)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

# ==========================================
# 2. READ - Retrieve & Filter Records
# ==========================================
elif operation == "Read":
    st.subheader("View & Analyze Motorcycle Records")

    if not is_connected:
        st.error("Database connection unavailable.")
    else:
        _, _, all_rows = fetch_motorcycles(db_type, mysql_cfg=mysql_cfg)
        brands = ["All"] + sorted(list({row[1] for row in all_rows})) if isinstance(all_rows, list) else ["All"]

        f1, f2, f3 = st.columns([2, 1.5, 1.5])
        with f1:
            search_query = st.text_input("Search by Brand or Model", placeholder="Type model or brand name...")
        with f2:
            selected_brand = st.selectbox("Filter by Brand", options=brands)
        with f3:
            min_bhp = st.number_input("Minimum Power (BHP)", min_value=0.0, max_value=400.0, value=0.0, step=5.0)

        ok, cols, rows = fetch_motorcycles(
            db_type,
            search_term=search_query,
            brand_filter=selected_brand,
            min_hp=min_bhp,
            mysql_cfg=mysql_cfg
        )

        if not ok:
            st.error(rows)
        elif len(rows) == 0:
            st.info("No motorcycle performance records found matching your criteria.")
        else:
            df = pd.DataFrame(rows, columns=cols)
            df["BHP / 100cc"] = (df["Power (BHP)"] / (df["Engine (cc)"] / 100)).round(2)

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total Bikes", len(df))
            m2.metric("Highest Power", f"{df['Power (BHP)'].max()} BHP")
            m3.metric("Fastest Top Speed", f"{df['Top Speed (km/h)'].max()} km/h")
            m4.metric("Best 0-100 km/h", f"{df['0-100 km/h (s)'].min()} s")

            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("#### Power (BHP) & Top Speed Comparison")
            chart_df = df.set_index("Model Name")[["Power (BHP)", "Top Speed (km/h)"]]
            st.bar_chart(chart_df)

# ==========================================
# 3. UPDATE - Modify Existing Record
# ==========================================
elif operation == "Update":
    st.subheader("Update Motorcycle Performance Record")

    if not is_connected:
        st.error("Database connection unavailable.")
    else:
        ok, _, rows = fetch_motorcycles(db_type, mysql_cfg=mysql_cfg)
        if not ok or len(rows) == 0:
            st.info("No records available to update. Please add a record first.")
        else:
            id_options = {f"ID {r[0]} - {r[1]} {r[2]}": r[0] for r in rows}
            selected_label = st.selectbox("Select Motorcycle Record to Edit:", options=list(id_options.keys()))
            selected_id = id_options[selected_label]

            record = fetch_motorcycle_by_id(db_type, selected_id, mysql_cfg)
            if record:
                with st.form("update_form"):
                    col1, col2 = st.columns(2)
                    with col1:
                        brand = st.text_input("Brand *", value=record[1])
                        engine_cc = st.number_input("Engine Displacement (cc) *", min_value=50, max_value=2500, value=int(record[3]))
                        torque_nm = st.number_input("Peak Torque (Nm) *", min_value=1.0, max_value=300.0, value=float(record[5]), step=0.5)
                        zero_to_hundred = st.number_input("0-100 km/h Acceleration (s) *", min_value=1.5, max_value=30.0, value=float(record[7]), step=0.1)

                    with col2:
                        model_name = st.text_input("Model Name *", value=record[2])
                        horsepower_bhp = st.number_input("Max Power (BHP) *", min_value=1.0, max_value=400.0, value=float(record[4]), step=0.5)
                        top_speed = st.number_input("Top Speed (km/h) *", min_value=40, max_value=450, value=int(record[6]))
                        mileage_kmpl = st.number_input("Mileage (km/l) *", min_value=5.0, max_value=100.0, value=float(record[8]), step=0.5)

                    updated = st.form_submit_button("Save Changes", type="primary")

                    if updated:
                        if not brand.strip() or not model_name.strip():
                            st.error("Validation Error: Brand and Model Name cannot be empty.")
                        else:
                            updated_data = (
                                brand.strip(),
                                model_name.strip(),
                                int(engine_cc),
                                round(float(horsepower_bhp), 2),
                                round(float(torque_nm), 2),
                                int(top_speed),
                                round(float(zero_to_hundred), 2),
                                round(float(mileage_kmpl), 2)
                            )
                            success, msg = update_motorcycle(db_type, selected_id, updated_data, mysql_cfg)
                            if success:
                                st.success(msg)
                            else:
                                st.error(msg)

# ==========================================
# 4. DELETE - Remove Record with Confirmation
# ==========================================
elif operation == "Delete":
    st.subheader("Delete Motorcycle Record")

    if not is_connected:
        st.error("Database connection unavailable.")
    else:
        ok, _, rows = fetch_motorcycles(db_type, mysql_cfg=mysql_cfg)
        if not ok or len(rows) == 0:
            st.info("No records available to delete.")
        else:
            id_options = {f"ID {r[0]} - {r[1]} {r[2]} ({r[3]} cc, {r[4]} BHP)": r[0] for r in rows}
            selected_label = st.selectbox("Select Motorcycle Record to Delete:", options=list(id_options.keys()))
            selected_id = id_options[selected_label]

            st.warning(f"You have selected **{selected_label}** for permanent deletion.")
            confirm_delete = st.checkbox("I confirm that I want to permanently delete this record.")

            if st.button("Delete Record", type="primary", disabled=not confirm_delete):
                success, msg = delete_motorcycle(db_type, selected_id, mysql_cfg)
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
