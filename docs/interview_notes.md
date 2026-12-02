# Interview notes (one-minute versions)

**What was the question?** When flights leave late, how much is inherited from the aircraft's previous flight versus created, and where should an airline add schedule buffer?

**Why convert to UTC?** Times in the file are local. Turnaround is arrival-to-next-departure on one aircraft, which crosses zones, so a local-time subtraction is wrong.

**How did you separate inherited from created?** Previous arrival delay minus the turnaround slack the schedule allows, capped by this flight's own departure delay. The rest is created.

**How do you know the code is right?** Two independent implementations (pandas and SQL window functions) agree on every flight, and a synthetic test with planted delays is recovered exactly. That proves the implementation, not that real airlines follow my rule.

**What are the weak points?** The 30 minute minimum turnaround is assumed (I show 20/30/45). If the file only covers some airports, many flights have no visible predecessor. The buffer what-if is mechanical and ignores utilisation cost.

**What would you do next?** Pilot added buffer at the few airports where inherited delay is highest and compare against matched controls.
