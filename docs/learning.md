# Asynchronous forwarding experiment

Run `python3 -B -m unittest discover -s tests -v`. [Controller model](../tools/learning.py) and [tests](../tests/test_learning.py) extend the scheduler and immediate-learning reference in [the first simulation](simulation.md). Source: [Intel 333497-002](https://cdrdv2-public.intel.com/333497/ethernet-multi-host-controller-fm10000-family-datasheet.pdf), §§5.7.7.4–10, 11.11.2.4 and 11.12.

## What is exercised

* Startup blocks traffic before every attempt. All 128 combinations of seven readiness flags are tested. Only all-true plus a valid schedule permits ingress. The flags are injected, so this checks gating logic only. It cannot prove reset, PLL or PCS programming.
* Each admitted valid unicast source can generate a miss or move. Ordinary frames use a separate destination table or flood only within the VLAN. Service consumes metadata and mirrors learned entries into both tables. All 56 directed pairs forward to the intended destination without further service once the eight entries are installed.
* Each MAC and FID pair has four candidate slots, one per 4096-entry set. The low byte first CRC assumption is cross-checked with a bit-serial implementation. This tests software consistency. There is no silicon golden vector. Forced collisions test all four slots, refusing a fifth distinct entry without overwriting another address. A move reuses its slot. Unplaced destinations flood within membership.
* Aging tracks source hits. The model ignores destination hits for refresh. A scan clears usage and removes entries untouched for a full interval. Software policy uses one FID per VID and nonzero port index plus one as a symbolic GLORT. Writes to both tables are idealized as simultaneous. A driver must reconcile interrupted and partial updates.
* The FIFO reaches 80 outstanding events for balanced eight-port load at default quotas. With quotas raised to 100, 511 events fit globally. A polling step after loss blocks forwarding and drops all dynamic state pending a fresh startup. Until detection, the old state may still forward within a VLAN. The model exposes quota loss directly. Real software must verify the available indication or detect saturation conservatively.

## Negative result for cold traffic

A single source sending 38 minimum frames in roughly one microsecond can exhaust its ten-event quota before its first entry is installed. Repeating that load immediately after every restart can prevent convergence. Restart alone is unsuitable for production. A quiet interval allowing the first event to be serviced eliminates further events for that stable source. Provision static entries for known peers before enabling their ports, or implement bounded reconciliation that can retain validated sources across overload. The static policy test preloads eight VLAN-scoped peers and forwards 800 frames across repeated age scans without notification or host service. A source on the wrong static port is rejected. This avoids the cold burst for known addresses only.

A learned source moving A → B → A before service can leave a stale mapping to B. The return matched the old table and generated no notification. The regression reproduces temporary misdelivery within a VLAN and verifies repair on subsequent source traffic. Silent peers require aging or explicit invalidation. The simulation also preserves a header usage hit on a bad final CRC while suppressing forwarding and notification. Zero destination addresses are discarded by model policy.

The control path is a behavioral experiment. It has no timed host, live interrupts, actual register writes, analog link, PHY partner or executable switch OS. The scope excludes multicast control protocols, LAGs, reserved addresses and routed traffic.
