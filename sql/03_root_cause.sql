-- SQLite. Uses the view created by 02_delay_decomposition.sql.
-- Materializes `decomposed_mat` once so downstream queries and chain tracing run in seconds on 500k+ rows.
DROP TABLE IF EXISTS decomposed_mat;
CREATE TABLE decomposed_mat AS SELECT * FROM decomposed;
CREATE INDEX idx_dec_fid  ON decomposed_mat (flight_id);
CREATE INDEX idx_dec_tail ON decomposed_mat (tail_number, act_dep_jd, flight_id);

-- 1) Where is delay inherited vs created? By ORIGIN airport (where the turnaround happens).
SELECT origin,
       COUNT(*)                              AS departures,
       ROUND(SUM(inherited_delay), 0)        AS inherited_minutes,
       ROUND(SUM(created_delay), 0)          AS created_minutes,
       ROUND(100.0 * SUM(inherited_delay) / NULLIF(SUM(inherited_delay + created_delay), 0), 1) AS inherited_pct
FROM decomposed_mat
GROUP BY origin
HAVING COUNT(*) >= 200
ORDER BY inherited_minutes DESC;

-- 2) Delay builds through the day: average inherited vs created minutes by scheduled departure hour (local)
SELECT sched_dep_local_hour AS hour,
       COUNT(*)                              AS departures,
       ROUND(AVG(inherited_delay), 2)        AS avg_inherited,
       ROUND(AVG(created_delay), 2)          AS avg_created
FROM decomposed_mat
GROUP BY sched_dep_local_hour
ORDER BY hour;

-- 3) The 25 flights that inherited the most delay
SELECT d.flight_id, d.tail_number, d.origin, d.dest,
       ROUND(d.dep_delay, 0)       AS dep_delay,
       ROUND(d.inherited_delay, 0) AS inherited,
       ROUND(d.created_delay, 0)   AS created
FROM decomposed_mat d
ORDER BY d.inherited_delay DESC
LIMIT 25;

-- 4) Window-function chain tracing: group each tail's flights into delay chains and trace to root_flight_id
DROP VIEW IF EXISTS flight_roots;
CREATE VIEW flight_roots AS
WITH flagged AS (
  SELECT flight_id,
         tail_number,
         origin,
         dest,
         act_dep_jd,
         inherited_delay,
         created_delay,
         CASE WHEN NOT (linked = 1 AND inherited_delay > 0.001) THEN 1 ELSE 0 END AS is_root
  FROM decomposed_mat
),
grouped AS (
  SELECT *,
         SUM(is_root) OVER (
           PARTITION BY tail_number
           ORDER BY act_dep_jd, flight_id
           ROWS UNBOUNDED PRECEDING
         ) AS chain_grp
  FROM flagged
)
SELECT flight_id,
       tail_number,
       origin,
       dest,
       inherited_delay,
       created_delay,
       FIRST_VALUE(flight_id) OVER (
         PARTITION BY tail_number, chain_grp
         ORDER BY act_dep_jd, flight_id
       ) AS root_flight_id,
       ROW_NUMBER() OVER (
         PARTITION BY tail_number, chain_grp
         ORDER BY act_dep_jd, flight_id
       ) - 1 AS chain_depth
FROM grouped;

-- 5) Top 15 root flights by downstream inherited delay generated across the chain
SELECT r.root_flight_id,
       root_info.tail_number,
       root_info.origin                                    AS root_origin,
       root_info.dest                                      AS root_dest,
       ROUND(root_info.arr_delay, 0)                       AS root_arr_delay,
       COUNT(*)                                            AS downstream_flights,
       MAX(r.chain_depth)                                  AS max_chain_depth,
       ROUND(SUM(r.inherited_delay), 0)                    AS downstream_inherited_min
FROM flight_roots r
JOIN decomposed_mat root_info ON root_info.flight_id = r.root_flight_id
WHERE r.chain_depth > 0
GROUP BY r.root_flight_id
ORDER BY downstream_inherited_min DESC
LIMIT 15;
