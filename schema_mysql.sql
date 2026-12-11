-- ==============================================================================

-- Car Parking Management System - MySQL Database Schema & Seed Data
-- ==============================================================================

-- Architecture Overview:
--  1. `admin`            : Administrator credentials for managing lots and viewing stats.
--  2. `users`            : Registered customers/users.
--  3. `parking_lots`     : Parking facilities/locations (e.g., Malls, Commercial Centers).
--                          Contains location name, address, pincode, pricing, and total spots.
--  4. `parking_slots`    : Individual parking spots inside a parking lot (1..max_spots).
--                          Linked to `parking_lots.id` via `parking_lot_id`.
--  5. `parking_bookings` : Active and historical reservation records for a specific slot & lot.
--                          Stores vehicle number, driver name, car model, timings, and cost.
-- ==============================================================================


CREATE DATABASE IF NOT EXISTS car_parking_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE car_parking_db;

-- ------------------------------------------------------------------------------
-- 1. Admin Table
-- ------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS admin (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

-- ------------------------------------------------------------------------------
-- 2. Users Table
-- ------------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(150) NOT NULL,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    fullname VARCHAR(150) NOT NULL,
    address TEXT NOT NULL,
    pincode VARCHAR(20) NOT NULL,
    slot_id INT DEFAULT NULL
);













-- ------------------------------------------------------------------------------
-- 3. Parking Lots Table (Facilities / Malls)
-- ------------------------------------------------------------------------------


CREATE TABLE IF NOT EXISTS parking_lots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    location_name VARCHAR(150) NOT NULL,
    address TEXT NOT NULL,
    pincode VARCHAR(20) NOT NULL,
    price_per_hour DECIMAL(10, 2) NOT NULL,
    max_spots INT NOT NULL
);


-- ------------------------------------------------------------------------------
-- 4. Parking Slots Table (Individual parking spaces within a lot)
-- ------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS parking_slots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    parking_lot_id INT NOT NULL,
    slot_number INT NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'available',
    FOREIGN KEY (parking_lot_id) REFERENCES parking_lots(id) ON DELETE CASCADE,
    INDEX idx_lot_status (parking_lot_id, status)
);

-- ------------------------------------------------------------------------------
-- 5. Parking Bookings Table (Reservation records)
-- ------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS parking_bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    slot_id INT NOT NULL,
    lot_id INT NOT NULL,
    user_id INT NOT NULL,
    vehicle_number VARCHAR(50) NOT NULL,
    car_model VARCHAR(100) DEFAULT NULL,
    driver_name VARCHAR(150) DEFAULT NULL,
    location_name VARCHAR(150) DEFAULT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'booked',
    booking_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    unbooking_time DATETIME DEFAULT NULL,
    total_cost DECIMAL(10, 2) DEFAULT NULL,
    FOREIGN KEY (slot_id) REFERENCES parking_slots(id) ON DELETE CASCADE,
    FOREIGN KEY (lot_id) REFERENCES parking_lots(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_status (user_id, status),
    INDEX idx_lot_booking (lot_id, status)
);

-- ------------------------------------------------------------------------------
-- Seed Initial Admin User
-- ------------------------------------------------------------------------------
INSERT IGNORE INTO admin (username, password) VALUES ('admin', 'admin123');

-- ------------------------------------------------------------------------------
-- Seed Initial Parking Lots (Indore Malls & Commercial Hubs)
-- ------------------------------------------------------------------------------
INSERT IGNORE INTO parking_lots (id, location_name, address, pincode, price_per_hour, max_spots) VALUES 
(3, 'Treasure Island Mall', 'MG Road, Indore', '452001', 50.00, 20),
(4, 'Phoenix Citadel Mall', 'MR 10 Road, Indore', '452016', 60.00, 25),
(5, 'C21 Mall', 'AB Road, Vijay Nagar, Indore', '452010', 40.00, 20),
(6, 'Malhar Mega Mall', 'AB Road, Vijay Nagar, Indore', '452010', 40.00, 18),
(7, 'Nexus Indore Central', 'RNT Marg, Chhoti Gwaltoli, Indore', '452001', 50.00, 25),
(8, 'Mangal City Mall', 'Vijay Nagar Square, AB Road, Indore', '452010', 35.00, 15),
(9, 'Velocity III Mall', 'Ring Road, Near Khajrana, Indore', '452016', 45.00, 16),
(10, 'Apollo Tower & Mall', 'MG Road, Old Palasia, Indore', '452001', 30.00, 12);
































































