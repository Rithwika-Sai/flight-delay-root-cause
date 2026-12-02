"""SMOKE-TEST DATA ONLY. Generates fake flights in a BTS-like schema with PLANTED delay causes, so we can
check that the pipeline recovers them. NEVER report numbers from this data.

    python tests/make_synthetic_flights.py        (writes data/raw/flights_synthetic.csv + tests/ground_truth.csv)

Planted rules (true minimum turnaround = 30 min):
  inherited = max(0, previous arrival delay - max(0, scheduled turnaround - 30))
  created   = 0 for 88% of flights, else exponential(mean 35 min)
  dep_delay = created + inherited ; arr_delay = dep_delay + random en-route change (-6..6)
The period includes the US DST change (2023-03-12) to test time-zone handling."""
import numpy as np, pandas as pd
from pathlib import Path
from zoneinfo import ZoneInfo

rng = np.random.default_rng(7)
TZ = {"ATL": "America/New_York", "BOS": "America/New_York", "CLT": "America/New_York", "JFK": "America/New_York",
      "MIA": "America/New_York", "DFW": "America/Chicago", "IAH": "America/Chicago", "MSP": "America/Chicago",
      "ORD": "America/Chicago", "DEN": "America/Denver", "PHX": "America/Phoenix", "LAX": "America/Los_Angeles",
      "LAS": "America/Los_Angeles", "SEA": "America/Los_Angeles", "SFO": "America/Los_Angeles"}
APTS = list(TZ)
MIN_TURN_TRUE = 30
N_TAILS, N_LEGS = 300, 100
start = pd.Timestamp("2023-03-01 11:00", tz="UTC")

rows, truth, fid = [], [], 0
for t in range(N_TAILS):
    tail = f"N{100 + t}AA"
    loc = rng.choice(APTS)
    dep = start + pd.Timedelta(minutes=int(rng.integers(0, 120)))
    prev_arr_delay, prev_root = 0, None
    for leg in range(N_LEGS):
        dest = rng.choice([a for a in APTS if a != loc])
        dur = int(rng.integers(90, 240))
        arr = dep + pd.Timedelta(minutes=dur)
        turn = int(rng.integers(600, 720)) if leg % 5 == 4 else int(rng.integers(40, 90))
        next_dep = arr + pd.Timedelta(minutes=turn)
        # sched turnaround relative to the PREVIOUS leg is stored on this leg
        sched_turn = None if leg == 0 else prev_turn
        slack = 0 if sched_turn is None else max(0, sched_turn - MIN_TURN_TRUE)
        inherited = max(0, prev_arr_delay - slack)
        created = 0 if rng.random() < 0.88 else max(1, int(round(rng.exponential(35))))
        dep_delay = created + inherited
        if dep_delay == 0:
            dep_delay = -int(rng.integers(0, 6))
        arr_delay = dep_delay + int(rng.integers(-6, 7))
        fid += 1
        root = fid if inherited == 0 else prev_root
        truth.append((fid, created, inherited, root))
        o_tz, d_tz = ZoneInfo(TZ[loc]), ZoneInfo(TZ[dest])
        dl, al = dep.tz_convert(o_tz), arr.tz_convert(d_tz)
        adl = (dep + pd.Timedelta(minutes=dep_delay)).tz_convert(o_tz)
        aal = (arr + pd.Timedelta(minutes=arr_delay)).tz_convert(d_tz)
        hhmm = lambda x: x.hour * 100 + x.minute
        rows.append(dict(FL_DATE=dl.strftime("%Y-%m-%d"), OP_UNIQUE_CARRIER="AA", OP_CARRIER_FL_NUM=1000 + leg,
                         TAIL_NUM=tail, ORIGIN=loc, DEST=dest, CRS_DEP_TIME=hhmm(dl), DEP_TIME=hhmm(adl),
                         DEP_DELAY=dep_delay, CRS_ARR_TIME=hhmm(al), ARR_TIME=hhmm(aal), ARR_DELAY=arr_delay,
                         CANCELLED=0, DIVERTED=0))
        prev_arr_delay, prev_root, prev_turn = arr_delay, root, turn
        loc, dep = dest, next_dep

df = pd.DataFrame(rows)
junk = df.sample(200, random_state=1).copy()
c = junk.iloc[:100].copy(); c["CANCELLED"] = 1; c[["DEP_TIME", "DEP_DELAY", "ARR_TIME", "ARR_DELAY"]] = np.nan
m = junk.iloc[100:150].copy(); m["TAIL_NUM"] = np.nan
d = df.sample(50, random_state=2)                       # exact duplicates
df = pd.concat([df, c.assign(FL_DATE=c.FL_DATE), m, d], ignore_index=True).sample(frac=1, random_state=3)
# NOTE: cancelled/missing-tail rows above are COPIES of real flights with changed fields; they are removed by cleaning.
Path("data/raw").mkdir(parents=True, exist_ok=True)
df.to_csv("data/raw/flights_synthetic.csv", index=False)
pd.DataFrame(truth, columns=["true_seq_id", "created_true", "inherited_true", "root_true_seq_id"]).to_csv(
    "tests/ground_truth_by_sequence.csv", index=False)
# store natural key so truth can be joined after cleaning (tail + scheduled date/time + origin)
key = pd.DataFrame(rows)[["TAIL_NUM", "FL_DATE", "CRS_DEP_TIME", "ORIGIN", "DEST"]].copy()
key["true_seq_id"] = range(1, len(key) + 1)
key.to_csv("tests/ground_truth_keys.csv", index=False)
print(len(df), "synthetic rows written (FOR TESTING ONLY);", len(truth), "true flights")
