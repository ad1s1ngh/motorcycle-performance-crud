import sqlite3
import mysql.connector
from mysql.connector import Error as MySQLError

SQLITE_DB_PATH = "motorcycle_perf.db"

MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "root",  # Update with your local MySQL password
    "database": "motorcycle_db"
}


def get_connection(db_type: str, mysql_cfg: dict = None):
    """Establish and return a DB-API connection for SQLite or MySQL."""
    if db_type == "SQLite":
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    elif db_type == "MySQL":
        cfg = mysql_cfg if mysql_cfg else MYSQL_CONFIG
        return mysql.connector.connect(**cfg)
    else:
        raise ValueError("Unsupported database type selected.")


def initialize_database(db_type: str, mysql_cfg: dict = None):
    """Create the motorcycles table if it does not already exist."""
    conn = None
    cursor = None
    try:
        conn = get_connection(db_type, mysql_cfg)
        cursor = conn.cursor()
        if db_type == "SQLite":
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS motorcycles (
                    bike_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    brand TEXT NOT NULL,
                    model_name TEXT NOT NULL,
                    engine_cc INTEGER NOT NULL,
                    horsepower_bhp REAL NOT NULL,
                    torque_nm REAL NOT NULL,
                    top_speed_kmph INTEGER NOT NULL,
                    zero_to_hundred_sec REAL NOT NULL,
                    mileage_kmpl REAL NOT NULL
                )
            """)
        else:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS motorcycles (
                    bike_id INT AUTO_INCREMENT PRIMARY KEY,
                    brand VARCHAR(50) NOT NULL,
                    model_name VARCHAR(80) NOT NULL,
                    engine_cc INT NOT NULL,
                    horsepower_bhp DECIMAL(6,2) NOT NULL,
                    torque_nm DECIMAL(6,2) NOT NULL,
                    top_speed_kmph INT NOT NULL,
                    zero_to_hundred_sec DECIMAL(4,2) NOT NULL,
                    mileage_kmpl DECIMAL(5,2) NOT NULL
                )
            """)
        conn.commit()
        return True, f"Connected to {db_type} successfully."
    except Exception as e:
        if conn:
            conn.rollback()
        return False, f"Database initialization error ({db_type}): {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def insert_motorcycle(db_type: str, data: tuple, mysql_cfg: dict = None):
    """CREATE: Insert a new motorcycle record using parameterized queries."""
    conn = None
    cursor = None
    placeholder = "?" if db_type == "SQLite" else "%s"
    query = f"""
        INSERT INTO motorcycles 
        (brand, model_name, engine_cc, horsepower_bhp, torque_nm, top_speed_kmph, zero_to_hundred_sec, mileage_kmpl)
        VALUES ({', '.join([placeholder] * 8)})
    """
    try:
        conn = get_connection(db_type, mysql_cfg)
        cursor = conn.cursor()
        cursor.execute(query, data)
        conn.commit()
        return True, "Motorcycle performance record inserted successfully!"
    except Exception as e:
        if conn:
            conn.rollback()
        return False, f"Insert failed: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def fetch_motorcycles(db_type: str, search_term: str = "", brand_filter: str = "All",
                      min_hp: float = 0.0, mysql_cfg: dict = None):
    """READ: Retrieve all or filtered motorcycle records."""
    conn = None
    cursor = None
    placeholder = "?" if db_type == "SQLite" else "%s"
    conditions = []
    params = []

    if search_term.strip():
        conditions.append(f"(LOWER(brand) LIKE {placeholder} OR LOWER(model_name) LIKE {placeholder})")
        pattern = f"%{search_term.strip().lower()}%"
        params.extend([pattern, pattern])

    if brand_filter != "All":
        conditions.append(f"brand = {placeholder}")
        params.append(brand_filter)

    if min_hp > 0:
        conditions.append(f"horsepower_bhp >= {placeholder}")
        params.append(min_hp)

    query = """
        SELECT bike_id, brand, model_name, engine_cc, horsepower_bhp,
               torque_nm, top_speed_kmph, zero_to_hundred_sec, mileage_kmpl
        FROM motorcycles
    """
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY bike_id ASC"

    try:
        conn = get_connection(db_type, mysql_cfg)
        cursor = conn.cursor()
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        columns = [
            "Bike ID", "Brand", "Model Name", "Engine (cc)",
            "Power (BHP)", "Torque (Nm)", "Top Speed (km/h)",
            "0-100 km/h (s)", "Mileage (km/l)"
        ]
        cleaned_rows = [
            tuple(float(val) if hasattr(val, "as_tuple") else val for val in tuple(row))
            for row in rows
        ]
        return True, columns, cleaned_rows
    except Exception as e:
        return False, [], f"Error retrieving records: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def fetch_motorcycle_by_id(db_type: str, bike_id: int, mysql_cfg: dict = None):
    """Fetch a single record by its unique bike_id."""
    conn = None
    cursor = None
    placeholder = "?" if db_type == "SQLite" else "%s"
    query = f"""
        SELECT bike_id, brand, model_name, engine_cc, horsepower_bhp,
               torque_nm, top_speed_kmph, zero_to_hundred_sec, mileage_kmpl
        FROM motorcycles WHERE bike_id = {placeholder}
    """
    try:
        conn = get_connection(db_type, mysql_cfg)
        cursor = conn.cursor()
        cursor.execute(query, (bike_id,))
        row = cursor.fetchone()
        if row:
            return tuple(float(val) if hasattr(val, "as_tuple") else val for val in tuple(row))
        return None
    except Exception:
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def update_motorcycle(db_type: str, bike_id: int, data: tuple, mysql_cfg: dict = None):
    """UPDATE: Modify an existing motorcycle record by bike_id."""
    conn = None
    cursor = None
    placeholder = "?" if db_type == "SQLite" else "%s"
    query = f"""
        UPDATE motorcycles
        SET brand = {placeholder},
            model_name = {placeholder},
            engine_cc = {placeholder},
            horsepower_bhp = {placeholder},
            torque_nm = {placeholder},
            top_speed_kmph = {placeholder},
            zero_to_hundred_sec = {placeholder},
            mileage_kmpl = {placeholder}
        WHERE bike_id = {placeholder}
    """
    try:
        conn = get_connection(db_type, mysql_cfg)
        cursor = conn.cursor()
        cursor.execute(query, data + (bike_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return False, f"No record found with Bike ID {bike_id}."
        return True, f"Record for Bike ID {bike_id} updated successfully!"
    except Exception as e:
        if conn:
            conn.rollback()
        return False, f"Update failed: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def delete_motorcycle(db_type: str, bike_id: int, mysql_cfg: dict = None):
    """DELETE: Remove a motorcycle record by bike_id."""
    conn = None
    cursor = None
    placeholder = "?" if db_type == "SQLite" else "%s"
    query = f"DELETE FROM motorcycles WHERE bike_id = {placeholder}"
    try:
        conn = get_connection(db_type, mysql_cfg)
        cursor = conn.cursor()
        cursor.execute(query, (bike_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return False, f"No record found with Bike ID {bike_id}."
        return True, f"Motorcycle record (Bike ID: {bike_id}) deleted successfully!"
    except Exception as e:
        if conn:
            conn.rollback()
        return False, f"Delete failed: {e}"
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
