-- SQLite. Notebook 01 runs this file and then loads the cleaned flights into `flights`.
-- All times are UTC ISO text (YYYY-MM-DD HH:MM:SS); delays are minutes (negative = early).
DROP TABLE IF EXISTS flights;
CREATE TABLE flights (
    flight_id           INTEGER PRIMARY KEY,
    flight_date         TEXT,      -- local date of scheduled departure
    carrier             TEXT,
    flight_num          TEXT,
    tail_number         TEXT NOT NULL,
    origin              TEXT NOT NULL,
    dest                TEXT NOT NULL,
    sched_dep_local_hour INTEGER,  -- hour of day at the origin airport (0-23)
    sched_dep_utc       TEXT NOT NULL,
    sched_arr_utc       TEXT NOT NULL,
    dep_delay           REAL NOT NULL,
    arr_delay           REAL NOT NULL
);
CREATE INDEX idx_flights_tail ON flights (tail_number, sched_dep_utc);
CREATE INDEX idx_flights_origin ON flights (origin);
