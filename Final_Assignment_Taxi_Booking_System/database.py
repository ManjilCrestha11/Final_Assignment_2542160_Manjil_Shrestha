
import sqlite3

# Connect to the SajiloRide database.
connection = sqlite3.connect("YatraGO.db")
cursor = connection.cursor()

connection.execute("PRAGMA foreign_keys = ON")


def create_tables():

    # Store customer, driver and admin accounts.
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        address TEXT,
        phone TEXT,
        email TEXT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)

    # Store driver vehicle and licence details.
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS drivers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        vehicle_type TEXT NOT NULL,
        vehicle_number TEXT NOT NULL,
        licence_number TEXT NOT NULL,
        FOREIGN KEY (username) REFERENCES users(username)
    )
    """)

    # Store taxi ride requests.
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT,
        pickup TEXT,
        dropoff TEXT,
        date TEXT,
        time TEXT,
        driver TEXT,
        status TEXT DEFAULT 'Searching',
        payment_method TEXT DEFAULT 'Cash',
        payment_status TEXT DEFAULT 'Pending',
        pickup_lat REAL,
        pickup_lon REAL,
        dropoff_lat REAL,
        dropoff_lon REAL,
        distance_km REAL DEFAULT 0,
        estimated_fare REAL DEFAULT 0,
        vehicle_type TEXT DEFAULT 'Car',
        created_at TEXT,
        accepted_at TEXT
    )
    """)

    # Upgrade an older database without deleting its records.
    cursor.execute("PRAGMA table_info(bookings)")
    existing_columns = [column[1] for column in cursor.fetchall()]

    new_columns = {
        "payment_method": "TEXT DEFAULT 'Cash'",
        "payment_status": "TEXT DEFAULT 'Pending'",
        "pickup_lat": "REAL",
        "pickup_lon": "REAL",
        "dropoff_lat": "REAL",
        "dropoff_lon": "REAL",
        "distance_km": "REAL DEFAULT 0",
        "estimated_fare": "REAL DEFAULT 0",
        "vehicle_type": "TEXT DEFAULT 'Car'",
        "created_at": "TEXT",
        "accepted_at": "TEXT"
    }

    for column_name, column_type in new_columns.items():
        if column_name not in existing_columns:
            cursor.execute(
                f"ALTER TABLE bookings ADD COLUMN "
                f"{column_name} {column_type}"
            )

    # Store which drivers have accepted or rejected each request.
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ride_responses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER,
        driver_username TEXT,
        response TEXT,
        response_time TEXT,
        UNIQUE(booking_id, driver_username),
        FOREIGN KEY (booking_id) REFERENCES bookings(id)
    )
    """)

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS booking_status_index
    ON bookings(status)
    """)

    connection.commit()


def create_default_accounts():

    accounts = [
        (
            "Administrator", "", "", "",
            "admin", "admin123", "admin"
        ),
        (
            "Ram Sharma", "", "", "",
            "driver1", "driver123", "driver"
        ),
        (
            "Sita Thapa", "", "", "",
            "driver2", "driver123", "driver"
        ),
        (
            "Hari Gurung", "", "", "",
            "driver3", "driver123", "driver"
        )
    ]

    for account in accounts:
        try:
            cursor.execute("""
            INSERT INTO users
            (name, address, phone, email, username, password, role)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, account)

        except sqlite3.IntegrityError:
            pass

    connection.commit()


def get_user(username, password):

    cursor.execute("""
    SELECT * FROM users
    WHERE username = ? AND password = ?
    """, (username, password))

    return cursor.fetchone()


def register_user(
    name, address, phone, email, username, password
):

    try:
        cursor.execute("""
        INSERT INTO users
        (name, address, phone, email, username, password, role)
        VALUES (?, ?, ?, ?, ?, ?, 'customer')
        """, (
            name, address, phone,
            email, username, password
        ))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        connection.rollback()
        return False


# Register a new driver with vehicle and licence details.
def register_driver(
    name, address, phone, email, username, password,
    vehicle_type, vehicle_number, licence_number
):

    try:
        cursor.execute("""
        INSERT INTO users
        (name, address, phone, email, username, password, role)
        VALUES (?, ?, ?, ?, ?, ?, 'driver')
        """, (
            name, address, phone,
            email, username, password
        ))

        cursor.execute("""
        INSERT INTO drivers
        (username, vehicle_type, vehicle_number, licence_number)
        VALUES (?, ?, ?, ?)
        """, (
            username, vehicle_type,
            vehicle_number, licence_number
        ))

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        connection.rollback()
        return False


def get_available_bookings(driver_username):

    cursor.execute("""
    SELECT
        id, customer, pickup, dropoff,
        date, time, distance_km,
        estimated_fare, payment_method
    FROM bookings
    WHERE status = 'Searching'
    AND id NOT IN (
        SELECT booking_id
        FROM ride_responses
        WHERE driver_username = ?
        AND response = 'Rejected'
    )
    ORDER BY id DESC
    """, (driver_username,))

    return cursor.fetchall()


def get_driver_bookings(driver_username):

    cursor.execute("""
    SELECT
        id, customer, pickup, dropoff,
        date, time, distance_km,
        estimated_fare, status, payment_method
    FROM bookings
    WHERE driver = ?
    ORDER BY id DESC
    """, (driver_username,))

    return cursor.fetchall()


def accept_ride(booking_id, driver_username):

    from datetime import datetime

    try:
        # Lock the database while checking and accepting the ride.
        connection.execute("BEGIN IMMEDIATE")

        cursor.execute("""
        SELECT status
        FROM bookings
        WHERE id = ?
        """, (booking_id,))

        booking = cursor.fetchone()

        if not booking or booking[0] != "Searching":
            connection.rollback()
            return False

        # Make sure the account belongs to a driver.
        cursor.execute("""
        SELECT role
        FROM users
        WHERE username = ?
        """, (driver_username,))

        user = cursor.fetchone()

        if not user or user[0] != "driver":
            connection.rollback()
            return False

        # Assign the ride only if nobody else has accepted it.
        cursor.execute("""
        UPDATE bookings
        SET driver = ?,
            status = 'Accepted',
            accepted_at = ?
        WHERE id = ?
        AND status = 'Searching'
        """, (
            driver_username,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            booking_id
        ))

        if cursor.rowcount != 1:
            connection.rollback()
            return False

        cursor.execute("""
        INSERT OR REPLACE INTO ride_responses
        (booking_id, driver_username, response, response_time)
        VALUES (?, ?, 'Accepted', ?)
        """, (
            booking_id,
            driver_username,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        connection.commit()
        return True

    except sqlite3.Error:
        connection.rollback()
        return False


def reject_ride(booking_id, driver_username):

    from datetime import datetime

    try:
        cursor.execute("""
        SELECT status
        FROM bookings
        WHERE id = ?
        """, (booking_id,))

        booking = cursor.fetchone()

        if not booking or booking[0] != "Searching":
            return False

        cursor.execute("""
        SELECT role
        FROM users
        WHERE username = ?
        """, (driver_username,))

        user = cursor.fetchone()

        if not user or user[0] != "driver":
            return False

        cursor.execute("""
        INSERT OR REPLACE INTO ride_responses
        (booking_id, driver_username, response, response_time)
        VALUES (?, ?, 'Rejected', ?)
        """, (
            booking_id,
            driver_username,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        connection.commit()
        return True

    except sqlite3.Error:
        connection.rollback()
        return False


# Prepare the database when this module is loaded.
create_tables()
create_default_accounts()
