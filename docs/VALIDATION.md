# Simulation evidence and open risks

> **Earlier baseline.** See [Revision B](REVISION-B.md) and the [3D lab guide](3D-LAB.md) for the subsequent ROS 2, Nav2 and Gazebo implementation, new sensor and wheel models, and the HTTP elevator mock.

**Release decision** — the local simulator is ready for workflow demonstrations. The physical design remains unverified. Two findings change the build plan immediately. Measure both sides of the lift sill before choosing supports, and keep displays out of the scan plane. No safety clearance, service time, payload rating or cold-chain capability can be inferred from these simulations.

## 1. Workflow and operator checks

[26 automated checks](../reports/unit-tests.txt) pass. They cover six deliveries, the budget, stale and malformed lift data, wrong reservations, occupied or blocked lifts, mid-crossing clearance loss, timeouts, battery limits, latch state, PIN denial and lockout, cold excursions, rerouting, stop reset and explicit resume. The [browser smoke test](../tests/browser.cjs) also exercises the bundled offline file, desktop and mobile rendering, two staff modes, lift return, wrong-floor fault, log export and cost edits.

[1,296 deterministic trials](../reports/missions.csv) completed with receipt and return. Each scenario used three speed caps (0.25, 0.40, 0.55 m/s), two aisle states, four staff delays per action (0, 5, 15, 30 s), three extra waits per lift (0, 10, 25 s) and three pedestrian holds (0, 5, 20 s). These 216 combinations per route include repeated cases where a parameter has no effect, such as lift delays on a single floor. Cases deliberately expected to halt are tested separately. No success probability is implied.

| Mission | Baseline receipt, s | Median receipt, s | 95th percentile, s | Baseline round trip, m |
| --- | ---: | ---: | ---: | ---: |
| Pharmacy → Ward A | 192.25 | 320.02 | 469.15 | 134 |
| OPD → Laboratory | 91.45 | 151.47 | 225.00 | 56 |
| Store → Nurses’ station | 184.15 | 261.75 | 342.95 | 110 |
| Ward B → Laboratory | 310.40 | 433.63 | 587.10 | 132 |
| Pharmacy → OPD | 78.50 | 130.65 | 192.50 | 44 |
| Nurses’ station → Treatment | 188.65 | 281.00 | 386.45 | 120 |

Baseline means 0.55 m/s maximum, normal lift timing and no added delays. Times start at dispatch, include empty travel to pickup and stop at PIN acceptance. Median and percentiles describe the chosen grid. Each trial starts at the L1 dock. The Ward B pickup includes the empty trip upstairs. The UI automation adds four simulated seconds per staff action. [Machine-readable summary](../reports/summary.json) stores baseline values in the order receipt seconds, dock seconds, distance, lift count and maximum simulated temperature.

**Design implication** — on the two principal routes, baseline dock-to-dock times were 377.1 and 157.25 s. The synthetic upper bounds at continuous utilization are roughly 9.5 and 22.9 cycles per hour before charging, dispatch gaps, any handling time or service interruptions. Rebuild the map with measured distances and actual wait distributions before scheduling staff or estimating savings.

**Limits** — shortest routes on a two-aisle graph, ideal localization, immediate stop on a blocking flag, point robot with a visual marker, fixed 50 ms step, no human motion model, one job at a time and a mock lift. Battery drain is illustrative. The cold trace starts at 4.2 °C and warms toward a fictional 22 °C environment. The 2–8 °C demo band and 10 °C injected excursion exercise quarantine logic only. A real shipment needs a product-specific approved range, packaging, a calibrated independent logger, time rules and a named person to resolve excursions. No cold hardware was tested.

## 2. Dynamic model

The [MuJoCo model](../physics/ward.xml) represents a 600 × 450 mm envelope, 165.1 mm drive wheels, 398 mm drive track, two idealized low-friction spherical supports and a centered rigid payload. Its unloaded mass is approximately 21.7 kg. Gravity and frictional contact are simulated at 2 ms. The velocity servos saturate at an assumed 2 N·m each. These parameters are hypotheses. The model omits caster swivel and shimmy, tire deformation, motor electrics, liquid slosh, compliance, battery behavior and uneven floors.

### Traction and stopping

In the first setup the two supports projected 0.5 mm below the unloaded drive-wheel plane. The base stalled while the drives spun. The [five-position support check](../reports/supports.csv) preserves that failure as a negative control. The nominal model uses a positive 1.5 mm gap to probe rocking and traction. It is an experimental input. Measure actual wheel loads and stability with adjustable mounts before selecting dimensions.

[81 velocity-controlled stops](../reports/braking.csv) cover 0, 2 and 5 kg ballast, tire friction coefficients 0.20, 0.45 and 0.70, three speeds and command delays of 0, 150 and 350 ms. All reached within 0.04 m/s of their requested approach speed, ended below 0.01 m/s longitudinal speed and stayed below 10° tilt. These are regression thresholds chosen for this model.

| Target speed | Minimum distance after signal | Maximum distance after signal |
| --- | ---: | ---: |
| 0.20 m/s | 0.0125 m | 0.0842 m |
| 0.35 m/s | 0.0328 m | 0.1616 m |
| 0.55 m/s | 0.0742 m | 0.2873 m |

The longest simulated travel occurred with 5 kg, low friction and 350 ms delay. This is powered servo braking. It does **not** measure emergency isolation, coasting after a fault, human response, or an appropriate safety separation distance. Validate the independent hardware stop and worst-case stopping envelope under professional supervision before setting any protection zone.

### Thresholds

The [45 raised-strip tests](../reports/sills.csv) used an 80 mm wide rectangular strip on level ground approached straight at 0.35 m/s with 70 mm supports. Each height has three payloads × three friction coefficients. Success means the base center moved beyond 2.1 m with the strip starting at 1.5 m. The model cleared all nine 2 mm and all nine 5 mm cases. It stalled in all 27 trials at 10, 15 and 20 mm.

The [135 sensitivity trials](../reports/support-options.csv) varied diameter, speed, height and load at a friction coefficient of 0.45. Each entry below counts loads cleared out of three. All three diameters cleared 2 mm in every case and all failed 15 and 20 mm.

| Speed | 70 mm supports at 5 / 10 mm | 100 mm at 5 / 10 mm | 125 mm at 5 / 10 mm |
| --- | ---: | ---: | ---: |
| 0.15 m/s | 0 / 0 | 0 / 0 | 0 / 0 |
| 0.20 m/s | 3 / 0 | 3 / 0 | 3 / 0 |
| 0.35 m/s | 3 / 0 | 3 / 3 | 3 / 3 |

Larger support options assume redesigned pockets and mounts. Do not increase speed to force a crossing. A raised strip cannot represent an actual sill with a horizontal gap, door tracks, uneven landings, motion and levelling tolerances. Test measured mock-ups in both directions, including offset approaches and stopped restarts. If the crossing cannot be validated at the approved speed, remain on one floor.

### Physical route replay

[12 trials](../reports/routes.csv) drove the six nominal waypoint routes with constant 0 or 5 kg payload, closed-loop steering and ground-truth pose. All reached the dock. The maximum sampled lateral deviation was 68 mm. No wall contacts were observed at the 10 ms sampling interval. Motion timing differs from the browser because the controllers differ. The floors share a static wall layout, and entering and leaving the same bay represents a lift ride. No cabin mechanics, moving doors, transfer between physical floors, humans, measured localization errors or real sensor feedback are involved. The route model omits decorative furniture outside the aisle obstacles and enclosures.

### Range sensor visibility

[MuJoCo ray tests](../reports/visibility.csv) used five isolated props, three distances and two hypothetical horizontal scan heights. Each condition swept 20 angular offsets with ideal 1° beam spacing across a forward sector. The sensor model has no noise, glass, glare, diffraction, temporal scanning, motion blur or missing returns. It does not characterize a particular commercial LiDAR.

| Prop centered 2 m from the robot origin | Offsets detecting it at 678 mm | Offsets detecting it at 120 mm |
| --- | ---: | ---: |
| Standing rectangular proxy | 20 / 20 | 20 / 20 |
| 180 mm high case | 0 / 20 | 20 / 20 |
| Raised rail spanning 750–830 mm | 0 / 20 | 0 / 20 |
| Floor cable proxy spanning 0–24 mm | 0 / 20 | 0 / 20 |
| 20 mm diameter pole | 13 / 20 | 13 / 20 |

[Self-occlusion study](../reports/screen.csv) found 33 of 360 angular directions hit the raised screen. Moving the display to the rear face below the scan removed those hits. Verify the full scan with the final lid, payload, people and accessories in place. Address overhangs, drop-offs and small objects explicitly. Add appropriate independent protective sensing and route controls before operating around people.

## 3. Next physical tests and decision rule

| Gate | Evidence to record | Hold the trial if |
| --- | --- | --- |
| Bench power and stop | Instrumented disconnect, startup, lost commands, electrical faults, thermal logs and restart record | Any unintended motion, loss of safe holding, unsafe battery behavior or automatic restart |
| Chassis | Measured mass, axle loads, center of gravity, travel, wheel slip, stability in turns, emergency stops and manual recovery | Unloading, tip risk, dropout, uncontrolled coast, unstable ballast or blocked retrieval |
| Closed corridor | Prop-based coverage map, stopping envelope, localization confidence, unreachable route and communications loss | Blind hazard, excessive stopping distance, wrong turn, unsafe recovery or unlogged intervention |
| Custody | Latch sensors and receiver identity, expiry, wrong identity, power failure, cleaning and seal records | Release without authorization, open-in-motion condition or ambiguous handoff |
| Lift | Vendor sandbox record, verified thresholds, monitored empty-car crossing, stale state and emergency drill | Missing authorization, inadequate hold, conflict with the existing fleet, wrong car, wrong floor, door hazard or lost state |
| Supervised service | Approved scope, responsible operator, fallback courier, incident reporting and stop criteria | Any unresolved high-risk finding, patient interference or unsupported cargo |

Set numeric acceptance criteria with site engineering, infection prevention, pharmacy or lab staff as appropriate. Freeze the test configuration and preserve failed runs. No finite suite establishes zero risk.
