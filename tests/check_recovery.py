"""Validates the pipeline against PLANTED ground truth from make_synthetic_flights.py.
Run AFTER the three notebooks have been executed on the synthetic file."""
import numpy as np, pandas as pd

d = pd.read_csv("data/clean/flights_decomposed.csv.gz")
keys = pd.read_csv("tests/ground_truth_keys.csv")
truth = pd.read_csv("tests/ground_truth_by_sequence.csv")
t = keys.merge(truth, left_on="true_seq_id", right_on="true_seq_id")
# natural key: tail + local date + scheduled local dep hhmm + origin + dest
clean = pd.read_csv("data/clean/flights_clean.csv.gz")
raw = pd.read_csv("data/raw/flights_synthetic.csv")
raw = raw[(raw.CANCELLED == 0) & raw.TAIL_NUM.notna()].drop_duplicates()
raw["sched_dep_local_hour"] = raw.CRS_DEP_TIME // 100
# join clean flight_id to truth through (tail, date, origin, dest, hour) + sched_dep minute via raw
raw["minute"] = raw.CRS_DEP_TIME % 100
clean["minute"] = pd.to_datetime(clean.sched_dep_utc).dt.minute
m = (raw.merge(t, on=["TAIL_NUM", "FL_DATE", "CRS_DEP_TIME", "ORIGIN", "DEST"])
        .merge(clean.rename(columns={"tail_number": "TAIL_NUM", "flight_date": "FL_DATE", "origin": "ORIGIN", "dest": "DEST",
                                     "sched_dep_local_hour": "H"}), left_on=["TAIL_NUM", "FL_DATE", "ORIGIN", "DEST", "sched_dep_local_hour", "minute"],
                right_on=["TAIL_NUM", "FL_DATE", "ORIGIN", "DEST", "H", "minute"], suffixes=("", "_c")))
m = m.merge(d[["flight_id", "created_delay", "inherited_delay", "linked"]], on="flight_id")
print("rows matched to ground truth:", len(m), "of", len(t))

err_c = (m.created_delay - m.created_true).abs()
err_i = (m.inherited_delay - m.inherited_true).abs()
print(f"created  : exact within 0.5 min for {np.mean(err_c < .5):.2%} of flights, max err {err_c.max():.1f}")
print(f"inherited: exact within 0.5 min for {np.mean(err_i < .5):.2%} of flights, max err {err_i.max():.1f}")
print("planted total created/inherited   :", int(t.created_true.sum()), int(t.inherited_true.sum()))
print("recovered total created/inherited :", int(d.created_delay.sum()), int(d.inherited_delay.sum()))
assert np.mean(err_c < .5) > 0.99 and np.mean(err_i < .5) > 0.99, "decomposition does not recover planted delays"
print("PASS: decomposition recovers planted created/inherited delay.")

# ---- root attribution ----
r = pd.read_csv("data/clean/flights_roots.csv.gz")
m = m.merge(r[["flight_id", "root_flight_id"]], on="flight_id")
seq_to_fid = m.set_index("true_seq_id")["flight_id"]
m["root_true_fid"] = m["root_true_seq_id"].map(seq_to_fid)
acc = (m["root_flight_id"] == m["root_true_fid"]).mean()
print(f"root flight identified correctly for {acc:.2%} of flights")
assert acc > 0.99, "root tracing does not match planted roots"
print("PASS: root tracing matches planted chain origins.")
