-- SQLite (needs 3.25+ for window functions). Splits each flight's departure delay into
--   inherited = delay carried over from the aircraft's PREVIOUS flight, after schedule slack absorbs some
--   created   = new delay this flight adds itself
--
-- Rules (identical to notebook 02):
--   * Order each tail's flights by ACTUAL departure time (sched + dep_delay).
--   * A flight is "linked" to its predecessor if prev.dest = origin and the actual ground gap is 0..1440 min.
--   * slack     = max(0, scheduled turnaround - 30)     <- 30 = assumed minimum turnaround (edit here AND in notebook 02)
--   * inherited = min( max(0, prev_arr_delay - slack), max(dep_delay, 0) )
--   * created   = max(dep_delay, 0) - inherited
DROP VIEW IF EXISTS decomposed;
CREATE VIEW decomposed AS
WITH base AS (
  SELECT flight_id, tail_number, origin, dest, sched_dep_local_hour, dep_delay, arr_delay,
         julianday(sched_dep_utc)                   AS sdep_jd,
         julianday(sched_arr_utc)                   AS sarr_jd,
         julianday(sched_dep_utc) + dep_delay / 1440.0 AS act_dep_jd,
         julianday(sched_arr_utc) + arr_delay / 1440.0 AS act_arr_jd
  FROM flights
),
seq AS (
  SELECT *,
         LAG(flight_id)   OVER w AS prev_flight_id,
         LAG(dest)        OVER w AS prev_dest,
         LAG(act_arr_jd)  OVER w AS prev_act_arr_jd,
         LAG(sarr_jd)     OVER w AS prev_sarr_jd,
         LAG(arr_delay)   OVER w AS prev_arr_delay
  FROM base
  WINDOW w AS (PARTITION BY tail_number ORDER BY act_dep_jd, flight_id)
),
lk AS (
  SELECT *,
         CASE WHEN prev_dest = origin
               AND (act_dep_jd - prev_act_arr_jd) * 1440.0 BETWEEN -0.01 AND 1440.01
              THEN 1 ELSE 0 END                                   AS linked,
         ROUND((sdep_jd - prev_sarr_jd) * 1440.0, 4)              AS sched_turn_min
  FROM seq
),
raw AS (
  SELECT *,
         CASE WHEN linked = 1 THEN MAX(0, sched_turn_min - 30) ELSE 0 END           AS slack_min,
         CASE WHEN linked = 1
              THEN MAX(0, prev_arr_delay - MAX(0, sched_turn_min - 30)) ELSE 0 END  AS inherited_raw
  FROM lk
)
SELECT flight_id, tail_number, origin, dest, sched_dep_local_hour, dep_delay, arr_delay,
       act_dep_jd, linked,
       CASE WHEN linked = 1 THEN prev_flight_id ELSE NULL END      AS prev_flight_id,
       slack_min,
       MIN(inherited_raw, MAX(dep_delay, 0))                     AS inherited_delay,
       MAX(dep_delay, 0) - MIN(inherited_raw, MAX(dep_delay, 0)) AS created_delay
FROM raw;

-- Share of departure-delay minutes that are inherited vs created, overall
SELECT ROUND(SUM(inherited_delay), 0)                                    AS inherited_minutes,
       ROUND(SUM(created_delay), 0)                                      AS created_minutes,
       ROUND(100.0 * SUM(inherited_delay) / SUM(inherited_delay + created_delay), 1) AS inherited_pct,
       SUM(linked)                                                       AS linked_flights,
       COUNT(*)                                                          AS flights
FROM decomposed;
