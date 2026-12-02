# Flight Delay Root Cause: Separating Inherited Cascades from Created Delays

![Delay by hour](screenshots/delay_by_hour_inherited_vs_created.png)

## The problem
An airline's operations team sees late departures throughout the day, but raw delay totals do not distinguish **new delays created at the gate** (crew, boarding, maintenance, ATC, local weather) from **knock-on delays inherited from the aircraft's previous flight**. Decision: where should an airline add schedule buffer—everywhere, at major hubs, or specifically on tight turnarounds—and which delay chains should be targeted first?

## Key findings (US BTS, November 2023 — 562,121 flights across 5,529 aircraft & 15 carriers)
1. **Nearly a quarter of all departure delay is inherited:** **23.0%** of departure-delay minutes (**1,216,249** of **5,291,934** min) carried over from an earlier leg under a 30-minute minimum turnaround assumption (sensitivity range **17.9%–31.4%** across 20/30/45-minute assumptions), with **96.5%** of flights linked to a visible predecessor.
2. **Severe delays are disproportionately chain reactions:** Of **21,365** severe departures ($\ge 60$ min late), **36.2%** were mostly inherited ($\ge 50\%$ of delay came from the incoming aircraft). Chains reached up to **19 consecutive flights** deep.
3. **Morning delays are mostly created; evening delays compound:** Early-morning departures (06:00 local) average under **0.5 min** of inherited delay, climbing steadily through the rotation to peak around 20:00 local as delays cascade down aircraft tails.
4. **Delay exporters vs. delay importers:** **DFW** (**70,113** min exported vs. **31,754** min felt), **ORD** (**59,802** vs. **36,785**), **DEN** (**59,769** vs. **33,970**), **MCO** (**51,019** vs. **34,311**), and **FLL** (**47,092** vs. **20,659**) start the largest delay chains, whereas airports like **AUS** (**26,927** felt vs. **15,949** exported), **SFO** (**29,323** vs. **19,163**), and **LAS** (**40,474** vs. **38,447**) absorb more downstream delay than they originate.

## Recommendation
**Add +5 minutes of schedule buffer selectively to tight daytime turnarounds ($\le 60$ min) rather than applying blanket or hub-only increases.**
- Targeting **+5 min** on tight turnarounds ($\le 60$ min) avoids **119,635** inherited delay minutes (**9.8%** of total inherited delay) at **0.095 minutes avoided per buffer minute**—**40% more efficient** than a blanket +5 min increase (**0.068** min/min, **142,381** min avoided) and more than **2× as efficient** as adding +15 min at the top 10 airports (**0.046** min/min).
- Major hubs already schedule longer average turnarounds; targeting turns by **scheduled slack ($\le 60$ min)** captures **84%** of the blanket +5 min benefit while adding **40% less total buffer**. Pilot on select tight-turn tail rotations and evaluate against matched controls.

| Buffer scenario (turns $\le 240$ min) | Turns adjusted | Buffer added (min) | Inherited delay avoided (min) | Share avoided | Min avoided / buffer min |
|---|---:|---:|---:|---:|---:|
| Targeted +5 min on tight turns ($\le 60$ min) | 250,711 | 1,253,555 | 119,635 | 9.8% | **0.095** |
| Blanket +5 min | 417,937 | 2,089,685 | 142,381 | 11.7% | 0.068 |
| Blanket +10 min | 417,937 | 4,179,370 | 264,563 | 21.8% | 0.063 |
| Blanket +15 min | 417,937 | 6,269,055 | 366,463 | 30.1% | 0.058 |
| Targeted +5 min at top 10 airports | 141,498 | 707,490 | 38,594 | 3.2% | 0.055 |
| Targeted +15 min at top 10 airports | 141,498 | 2,122,470 | 97,852 | 8.0% | 0.046 |

![Buffer scenario efficiency](screenshots/whatif_buffer_efficiency.png)

<details>
<summary>Additional visualisations: Airports exported vs. felt &amp; top airports by inherited delay</summary>

![Airports exported vs felt](screenshots/airports_exported_vs_felt.png)

![Top airports inherited vs created](screenshots/top_airports_inherited_vs_created.png)

</details>

## Data
- **Flights:** U.S. Department of Transportation Bureau of Transportation Statistics (BTS) *Reporting Carrier On-Time Performance*, November 2023 (**563,777** raw rows $\rightarrow$ **562,121** kept after removing 819 cancelled, 545 diverted, 268 missing-timezone, and 24 ambiguous fall-back DST flights; full audit in [`docs/cleaning_log.md`](docs/cleaning_log.md)). Raw files are git-ignored; download any monthly BTS On-Time CSV into `data/raw/`.
- **Airport time zones:** OpenFlights (`airports.dat`, ODbL license), bundled as a compact offline lookup in [`reference/airport_timezones.csv`](reference/airport_timezones.csv) (5,515 IATA codes).

## Method (see [`docs/method.md`](docs/method.md))
1. **Clean & normalise to UTC** ([`01_data_cleaning.ipynb`](notebooks/01_data_cleaning.ipynb)): Convert local wall-clock departure/arrival times to UTC using IANA airport time zones (handling daylight saving transitions) and load the clean table into SQLite (`data/clean/flights.db`).
2. **Decompose inherited vs. created delay** ([`02_delay_decomposition.ipynb`](notebooks/02_delay_decomposition.ipynb)): Order each tail's flights by actual departure time, link legs with matching airports and ground gaps of 0–24 hours, compute turnaround slack (`max(0, sched_turn - 30)`), and split departure delay into `inherited_delay` and `created_delay`. Sensitivity re-runs at 20/30/45-minute thresholds.
3. **Trace root causes & buffer what-ifs** ([`03_root_cause_tracing.ipynb`](notebooks/03_root_cause_tracing.ipynb)): Trace multi-hop chains back to each chain's `root_flight_id`, quantify delay exported vs. felt per airport, and evaluate schedule buffer scenarios.
4. **SQL verification** ([`sql/`](sql/)): Independent SQLite implementation using window functions (`LAG`, `SUM OVER`, `FIRST_VALUE`, `ROW_NUMBER`) cross-checked flight-by-flight against pandas.
5. **BI-ready exports:** Generates `data/clean/tableau_hourly.csv`, `data/clean/tableau_root_flights.csv`, and `data/clean/tableau_airport_summary.csv` for downstream Tableau/Power BI dashboards.

## Validation
- **Pandas $\leftrightarrow$ SQL tie-out:** Vectorized pandas/NumPy and SQLite window queries agree on **100% of all 562,121 flights** (max difference $< 0.01$ min on `inherited_delay`/`created_delay`, and exact 100% match on `linked`, `root_flight_id`, and `chain_depth`).
- **Cause-code sanity check:** Computed `inherited_delay` correlates at $r = 0.578$ with BTS-reported `LateAircraftDelay` on arrivals $\ge 15$ min late.
- **Synthetic ground-truth recovery (`tests/`):** A 30,200-row synthetic dataset with planted delay chains across a US DST transition (`tests/make_synthetic_flights.py`) is recovered with **100.00% exact accuracy** (0.0 min max error on `created_delay`, `inherited_delay`, and `root_flight_id`). Automated via `tests/test_pipeline.py` and GitHub Actions CI.

## Limits and next steps
See [`docs/assumptions.md`](docs/assumptions.md). Key caveats: minimum turnaround (30 min) is assumed rather than fleet-specific (20–45 min sensitivity reported); created delay aggregates crew, maintenance, boarding, weather, and ATC causes; root-impact totals credit later-added chain delay to the root flight (upper bound); and buffer simulations hold upstream arrival delays fixed without modeling aircraft-utilization costs.

## Reproduce
```bash
pip install -r requirements.txt

# 1. Place any BTS On-Time CSV in data/raw/ and run the full pipeline:
python run_pipeline.py

# 2. Run the automated synthetic ground-truth & SQL tie-out test suite:
python tests/test_pipeline.py
```

## Folder layout
```text
flight-delay-root-cause/
├── .github/workflows/ci.yml  Automated regression tests on push/PR
├── data/raw, data/clean      Raw CSVs, SQLite DB, & BI exports (git-ignored)
├── docs/                     Method, assumptions, data dictionary, cleaning log, results summary
├── notebooks/                01 cleaning + UTC, 02 decomposition, 03 root-cause tracing
├── reference/                Offline IATA -> IANA timezone table (OpenFlights ODbL)
├── screenshots/              Generated charts embedded in README
├── sql/                      SQLite schema, window-function decomposition, chain-tracing queries
├── tests/                    Synthetic generator, ground-truth recovery check, unittest suite
├── run_pipeline.py           Headless runner executing notebooks 01 -> 03 in order
├── requirements.txt          Python dependencies
└── LICENSE                   MIT License (+ OpenFlights ODbL / BTS attribution)
```
