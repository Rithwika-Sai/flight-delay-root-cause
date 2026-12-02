# Results summary (generated 2026-12-02 by notebook 03)

Every number below came from YOUR run on the real dataset. Copy them into the README.

- Flights analysed: 562,121; aircraft: 5,529; share of flights linked to a visible predecessor: 96.5%.
- Inherited share of departure-delay minutes: 23.0% (range 17.9% to 31.4% across 20/30/45 min minimum-turnaround assumptions).
- Severe departures (>= 60 min): 21,365; mostly inherited: 36.2%.
- Longest chain depth: 19 flights; flights that start chains affecting later flights: 22,173.
- Top 5 airports by delay minutes exported (chains started there):
  - DFW: exported 70,113 min, felt 31,754 min, departures 24,001
  - ORD: exported 59,802 min, felt 36,785 min, departures 20,309
  - DEN: exported 59,769 min, felt 33,970 min, departures 23,791
  - MCO: exported 51,019 min, felt 34,311 min, departures 14,291
  - FLL: exported 47,092 min, felt 20,659 min, departures 7,667

- Best buffer option by minutes avoided per minute added: **targeted +5 min on tight turns (<= 60 min)** (0.095 avoided per buffer minute, 9.8% of inherited minutes).

## Before you quote any of this
1. Check the coverage line above. If linked share is low, inherited delay is understated.
2. The 30 minute minimum turnaround is an assumption; quote the range.
3. Root impact credits later-added delay in a chain to the first root: an upper bound, not a proven cause.
4. The buffer what-if holds previous arrival delays fixed and ignores utilisation cost.
5. Associations only: no experiment was run.