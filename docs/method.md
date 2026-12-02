# Method in plain words

An aircraft flies a chain of flights in a day. If flight 1 lands 50 minutes late and the schedule only leaves 20 spare minutes on the ground, flight 2 leaves about 30 minutes late **even if nothing goes wrong at flight 2**. That 30 minutes is *inherited*. Anything beyond it is *created* by flight 2.

| Term | Meaning |
|---|---|
| Linked | Flight's predecessor (same tail number, previous by actual departure time) landed where this flight departs, and the aircraft was on the ground 0 to 24 h |
| Slack | Scheduled turnaround minus the assumed minimum turnaround (30 min), never below 0 |
| Absorbed | Part of the previous delay the slack swallowed: min(previous arrival delay, slack) |
| Inherited | min( max(0, previous arrival delay - slack), max(departure delay, 0) ) |
| Created | max(departure delay, 0) - inherited |
| Chain root | A flight that inherited nothing; later inherited delay in the chain is traced back to it |
| Exported / felt | Delay-minutes inherited by flights in chains a given airport started / inherited by flights departing that airport |

Why UTC: flight files give local clock times (departure in the origin's zone, arrival in the destination's). Turnaround time is the gap between one flight's arrival and the next one's departure, so both must be on one clock. Notebook 01 converts every scheduled time to UTC using IANA zones (handles daylight saving).

Why order by actual departure: the aircraft physically flies in actual order, which can differ from schedule order.
