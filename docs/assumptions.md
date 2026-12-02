# Assumptions and limits

| # | Assumption / limit | Why it matters |
|---|---|---|
| 1 | **Minimum turnaround = 30 min.** Not in the data. Results are re-run at 20 and 45 min (`data/clean/sensitivity_min_turnaround.csv`). | Changes how much delay the schedule is assumed to absorb, so the inherited share. Quote the range. |
| 2 | **Chains need a visible predecessor.** Coverage is printed in notebook 02. If the file covers only some airports, most flights have no visible predecessor. | Inherited delay is then understated. If linked share is low, say so first. |
| 3 | **Tail number identifies the aircraft.** Rows without one are removed. | Bad or reused tail numbers can create false chains. |
| 4 | **Cancelled and diverted flights are removed.** | Cancellations break rotations; their effect on later flights is not modelled. |
| 5 | **Created delay lumps many causes** (crew, boarding, maintenance, weather, ATC). | The method separates inherited from new delay, not the cause of new delay. |
| 6 | **Root impact credits later-added delay in a chain to the first root.** | A root's impact is an upper bound on what it caused alone. |
| 7 | **Airport time zones come from OpenFlights** (ODbL licence, attribute if you publish). Airports without a zone are dropped and logged. | Wrong zones would silently corrupt turnaround times. |
| 8 | **Buffer what-if holds previous arrival delays fixed** and ignores aircraft-utilisation cost. | It is an upper bound on benefit; compare options by minutes avoided per buffer minute. |
| 9 | **Associations, not causes.** No experiment was run. | Do not claim a schedule change *would* produce the estimated saving. |
