# 🚗 ParkUS — Smart Car Parking Management System (DBMS Project)

A complete **Database Management System (DBMS)** project built with **Python Flask** and **MySQL Server (Localhost)**. 

The primary objective of this project is to demonstrate **relational database design, multi-table schema relationships, constraint enforcement (Foreign Keys, Indexes), and seamless database connectivity between a Python Web Backend (Flask) and a local MySQL Server**.

---

## 🎯 Project Motive & DBMS Concepts

This project serves as a practical implementation of fundamental and advanced DBMS concepts:
1. **Localhost MySQL Connectivity**: Establishing persistent, adapter-managed database connections using `mysql-connector-python` and environment configuration (`.env`).
2. **Relational Database Design**: Strict normalization across 5 entity tables (`admin`, `users`, `parking_lots`, `parking_slots`, `parking_bookings`).
3. **Integrity Constraints & Cascading**: Foreign Key relations with `ON DELETE CASCADE` to maintain referential integrity when parking lots or slots are deleted.
4. **Transaction Management & ACID Principles**: Using explicit `COMMIT` and `ROLLBACK` for slot bookings, unbooking receipts, and slot allocation.
5. **Real-time State Synchronization**: Dynamic SQL queries updating slot statuses (`available` ↔ `booked`) and calculating duration-based billing in real-time.

---



### Table Definitions

| Table | Description | Key Constraints & Indexes |
|---|---|---|
| **`admin`** | System administrator accounts | `PRIMARY KEY (id)`, `UNIQUE (username)` |
| **`users`** | Registered user accounts | `PRIMARY KEY (id)`, `UNIQUE (username)` |
| **`parking_lots`** | Parking facilities (e.g., Malls) | `PRIMARY KEY (id)` |
| **`parking_slots`** | Individual physical parking spaces | `PRIMARY KEY (id)`, `FOREIGN KEY (parking_lot_id) REFERENCES parking_lots(id) ON DELETE CASCADE` |
| **`parking_bookings`** | Active & historical reservations | `PRIMARY KEY (id)`, `FOREIGN KEY (slot_id)`, `FOREIGN KEY (lot_id)`, `FOREIGN KEY (user_id)` |
---

## 🚀 Teammate Setup & Establishment Guide

Follow these steps to establish the environment and connect to your local MySQL server:

### 1. Clone the Repository
```bash
git clone https://github.com/NamanNekiye321/Car-Parking-Management-System.git
cd Car-Parking-Management-System
```

### 2. Install Python Dependencies
Create a virtual environment (optional but recommended) and install required libraries:
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Environment Configuration (`.env`)
Copy `.env.example` to create your local `.env` file:
```bash
cp .env.example .env
```
Open `.env` and configure your local MySQL credentials:
```env
DB_TYPE=mysql
MYSQL_HOST=localhost
MYSQL_PORT=3306        # Change to your MySQL port (e.g. 3306 or 3307)
MYSQL_USER=root         # Your MySQL username
MYSQL_PASSWORD=root     # Your MySQL password
MYSQL_DB=car_parking_db
SECRET_KEY=your_secret_key_here
```

### 4. Initialize & Seed the MySQL Database
You can initialize the database using **either** of the following methods:

#### Method A: Automated Script (Recommended)
Run the provided database setup script:
```bash
python init_db.py
```

#### Method B: Manual MySQL CLI / Workbench Import
Alternatively, import `schema_mysql.sql` directly into MySQL:
```bash
mysql -u root -p -P 3306 < schema_mysql.sql
```

### 5. Run the Application
Start the Flask web server:
```bash
python app.py
```
Open your browser at **`http://127.0.0.1:5000`**.

---

## 🔑 Default Credentials

- **Admin Login**: Username: `admin` | Password: `admin123`
- **User Login**: Register a new user via the registration page or log in with seeded accounts.

---

## 📂 Project Structure

```
car-parking-management-system/
├── .env.example              # Sample environment template for teammates
├── .gitignore                # Git ignore configuration
├── app.py                    # Flask server & web routes
├── database.py               # MySQL connection adapter & query handlers
├── init_db.py                # Automated database setup & seed script
├── requirements.txt          # Python dependency list
├── schema_mysql.sql          # Complete MySQL DDL & initial seed data
├── static/
│   ├── car-vehicle.jpg       # Vehicle graphic asset
│   └── css/                  # Glassmorphic UI styling
├── templates/                # HTML Jinja2 templates
└── Screenshots/              # UI screenshots
```

---

## 📄 License & Team Contribution
This project is open-source and intended for academic & DBMS practical learning.
