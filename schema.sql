
DROP TABLE IF EXISTS sos_alerts;
DROP TABLE IF EXISTS reports;
DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS ratings;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS routes;
DROP TABLE IF EXISTS vehicles;
DROP TABLE IF EXISTS users;

-- Everyone who uses the system (FR1, FR3). A user becomes a driver after
-- an admin approves their licence and vehicle (FR5).
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',              -- 'user' or 'admin'
    is_suspended INTEGER NOT NULL DEFAULT 0,        -- 1 = blocked by admin
    driver_status TEXT NOT NULL DEFAULT 'none',     -- none, pending, approved, rejected
    licence_number TEXT,
    rejection_reason TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- A driver's car (FR4)
CREATE TABLE vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    make TEXT NOT NULL,
    model TEXT NOT NULL,
    colour TEXT NOT NULL,
    plate TEXT NOT NULL UNIQUE,
    seats INTEGER NOT NULL
);

-- A ride that a driver offers (FR7, FR8). Times are 'YYYY-MM-DD HH:MM'.
CREATE TABLE routes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    driver_id INTEGER NOT NULL REFERENCES users(id),
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    pickup_area TEXT NOT NULL,
    departure_time TEXT NOT NULL,
    seats_total INTEGER NOT NULL,
    seats_available INTEGER NOT NULL,
    price INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'           -- active or cancelled
);

-- A rider's seat request (FR9, FR11)
CREATE TABLE bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    route_id INTEGER NOT NULL REFERENCES routes(id),
    rider_id INTEGER NOT NULL REFERENCES users(id),
    seats INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',         -- pending, accepted, declined, cancelled
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 1 to 5 star ratings after a ride (FR13)
CREATE TABLE ratings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL REFERENCES bookings(id),
    rater_id INTEGER NOT NULL REFERENCES users(id),
    ratee_id INTEGER NOT NULL REFERENCES users(id),
    score INTEGER NOT NULL,
    comment TEXT,
    UNIQUE (booking_id, rater_id)
);

-- In-app messages such as "your request was accepted" (FR17)
CREATE TABLE notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    message TEXT NOT NULL,
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Reports about bad behaviour (FR16)
CREATE TABLE reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reporter_id INTEGER NOT NULL REFERENCES users(id),
    reported_id INTEGER NOT NULL REFERENCES users(id),
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',            -- open or closed
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- SOS button presses (FR15)
CREATE TABLE sos_alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL REFERENCES bookings(id),
    user_id INTEGER NOT NULL REFERENCES users(id),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
