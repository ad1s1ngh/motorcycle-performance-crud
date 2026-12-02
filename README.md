# Motorcycle Performance Analysis System (Streamlit + DB-API)

An interactive CRUD web application built using **Python Streamlit** and **Python DB-API** (`sqlite3` and `mysql-connector-python`) for analyzing and managing motorcycle performance specifications.

## Project Structure

```text
motorcycle-performance-crud/
├── app.py                  # Main Streamlit web interface
├── db_operations.py        # Modular DB-API CRUD operations for SQLite & MySQL
├── schema.sql              # MySQL database schema and initial seed records
├── requirements.txt        # Python package dependencies
├── motorcycle_perf.db      # Pre-populated SQLite database file
└── README.md               # Setup and execution instructions
```

## Setup & Installation

1. **Install required Python libraries:**
   ```bash
   pip install -r requirements.txt
   ```

2. **MySQL Database Setup (Optional if only testing SQLite):**
   - Open MySQL Workbench or MySQL CLI and execute `schema.sql`.
   - Update `MYSQL_CONFIG` in `db_operations.py` with your MySQL credentials, or enter them directly in the Streamlit UI under **MySQL Connection Settings**.

3. **Run the Streamlit Application:**
   ```bash
   streamlit run app.py
   ```

4. **Open in Browser:**
   Navigate to `http://localhost:8501` to perform Create, Read, Update, and Delete operations across both SQLite and MySQL backends.
