# Data dictionary (clean table `flights_clean.csv.gz`)

Raw column names differ between flight files (BTS On-Time style, nycflights13 style, others). Notebook 01
maps them with an alias list (`ALIASES` in the first code cell); edit it if your file uses other names.

| Column | Meaning |
|---|---|
| flight_id | Sequential id assigned after cleaning |
| flight_date | Local date of scheduled departure |
| carrier, flight_num | Airline code and flight number (if present) |
| tail_number | Aircraft registration; used to chain flights |
| origin, dest | IATA airport codes |
| sched_dep_local_hour | Scheduled departure hour (0-23) at the origin airport |
| sched_dep_utc, sched_arr_utc | Scheduled times converted to UTC |
| dep_delay, arr_delay | Minutes late (negative = early) |

Derived in notebook 02: `act_dep_utc`, `act_arr_utc`, `linked`, `sched_turn_min`, `slack_min`, `inherited_delay`,
`created_delay`, `absorbed_delay`. Derived in notebook 03: `root_flight_id`, `chain_depth`.
