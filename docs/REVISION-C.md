# ARIC · Revision C test report

**Decision** — keep Revision C as a supervised lab candidate. The linked drive clears the nominal 20 mm obstacle in MuJoCo. The revised Gazebo laser and Nav2 stack completed the previously failing cases. Physical stopping, detection of thin cables on real floors and long-duration navigation remain open. Use the [hardware plan](HARDWARE-C.md) before seeking quotes.

## Drive experiment

[Generated model](../physics/revC.xml) · [Test script](../physics/traction.py) · [Four independent motors](../reports/revC-independent.csv) · [Linked pairs](../reports/revC-traction.csv)

The original 220 mm wheel diameter, track, wheelbase, nominal 2 kg wheel mass, 2 ms time step and contact solver were retained. Each tire has 24 transverse tread blocks on a 204 mm core. A simulated 1:1 link couples the front and rear wheels on each side. Two actuators replace four, with the same total torque cap of 12 N·m per side. This approximation omits transmission slack, chain failure, tire hysteresis, motor heating and load-dependent efficiency.

| Test | Linked drive result |
| --- | --- |
| Smooth-wheel control on 20 mm at 0.15, 0.20 and 0.35 m/s | 0/27 |
| Treaded tires under those same conditions | 27/27 |
| Three starting tread positions, ±5° and straight approaches, 10/15/20 mm strips, 0.15 and 0.20 m/s | 486/486 |
| Repeat at a finer 1 ms time step, two tread positions, 20 mm, 0.20 m/s | 18/18 |

The 531 treaded trials include **207 at 20 mm**. Independent motors with the same tread passed 501/531, with failures concentrated at slow speed and low traction. Tests used 0, 2 or 5 kg of centered cargo, 25 kg dry mass, and assumed friction of 0.20, 0.45 or 0.70. The rigid strip spans the lane and is 80 mm wide along travel. A pass required four wheels grounded at rest, center travel past 2.1 m, peak tilt below 10° and lateral drift below 150 mm. Peak observed tilt was 4.224° and maximum lateral drift was 139.5 mm, leaving little room within that test criterion. That drift is a concern at real doors. The motor model sometimes reached the torque limit.

[Extra mass tests](../reports/revC-mass.csv) cleared 36/36 with total masses of 35 or 40 kg, modeled by adding central mass. This is a sensitivity test only. In [135 powered stop runs](../reports/revC-drive.csv) travel after the command reached 0.2588 m with delays up to 350 ms. One case still had 0.0162 m/s longitudinal speed after two seconds. Turning over four seconds varied from 0.303 to 2.126 radians. These results do not qualify a brake or payload rating.

Gazebo continues to use a smooth envelope and velocity-driven wheel joints for navigation. The detailed tread and linked motor dynamics run in MuJoCo. The browser depicts the tread. In the ROS console **20 mm fixture** selects a mock description before dispatch. It requires the matching trip, the 80 mm no-gap profile and exactly 20 mm. **Unknown sill** still blocks a transfer. The fixture tests the protocol only. It does not insert a strip into the cabin, disable the obstacle gate, alter the simulated drive dynamics or grant clearance at any physical lift. An unrecognized rise in the route must stop the robot.

The [combined live fault test](../reports/revC-fixture.json) accepted the 20 mm simulated fixture at 86.40 s, then rejected the wrong landing at 108.65 s. The robot was stationary and locked with zero transfers and no receipt.

## Small cable detection

The [downward classifier](../lab/floor_scan.py) uses a 6° forward fan at 115 mm height and 20 Hz. It checks a 650 mm wide strip, excludes matching vertical surfaces on the level scan and needs three adjacent supporting rays. The Gazebo fixture uses a fixed 4 mm apparent clear-floor bias plus a 3 mm margin. That is specific to the simulated sensor. Avoid continuously adapting a reference to approaching obstacles.

In [nine moving tests with cylinders](../reports/revC-round.json), the robot stopped on every approach. Each of the 6, 8 and 10 mm diameters was placed at 2.30, 2.65 and 3.00 m. The lowest estimated front clearance was 0.923 m. The props were transverse, rigid and visible to the simulated renderer. This cannot establish field detection of actual cables.

The [six moving strip tests](../reports/revC-gazebo.json) all stopped with the box locked at an approach speed of 0.54 m/s. Three used 10 mm square sections and three used 24 mm. The minimum estimated gap was 0.937 m. Rendered ranges include bias. A reported peak cannot establish physical cable height.

The [round-cable ray test](../lab/test/cables.py) used 8,640 approaches per configuration, with 20 sample phases, skew from −30° to +30°, variable pitch, speeds, rates, range noise, empty floors and five diameters. Compare [raw](../reports/revC-uncalibrated.csv) and [fixed-reference](../reports/revC-cables.csv) results. The reference is calculated from a separate ideal empty floor at the same fixed pitch. This is an optimistic calibration with no motion-induced pitch error or finite beam spot.

- At 20 Hz and 0.54 m/s, with −0.15° pitch error and 4 mm range noise, 10 mm detections improved from 34/60 to 60/60.
- At 6 Hz and 0.20 m/s, the calibrated model missed one of 60 ideal 6 mm cables. At 20 Hz and 0.54 m/s all 60 ideal 6 mm approaches produced alerts.
- With 20 mm simulated range noise at 20 Hz and 0.54 m/s, 31/60 **empty-floor** runs triggered alerts. A positive alert in this regime cannot prove cable detection. A stationary cable outside the scan line, a parallel lead, glossy flooring or changed mounting angle remains hazardous.

## Nav2 stability

The former controller aborted during a sequence of three accelerated deliveries. The [configuration](../lab/ros/nav.yaml) now uses a fixed 80 × 20 m obstacle grid in the map frame, with static geometry, live laser observations and inflation. The former 5 × 5 m rolling grid had to follow a 40 m instantaneous change during a floor transfer. The [executive](../lab/mission.py) waits for new pose and all three scan callbacks after the Gazebo placement response. See the [Nav2 costmap parameters](https://docs.nav2.org/rolling/configuration_and_development/configuration_guide/core_servers/costmap_2d/). This removes a discontinuous rolling-origin update. The old abort log cannot identify the underlying memory fault.

The same controller stayed alive across six strip trials, then three successive missions with a requested Gazebo time factor of 3, then repeated stop tests. Actual acceleration varied. The [controller log excerpt](../reports/revC-controller.txt) shows one activation, 57 goals and **24 timing warnings**. Use normal speed for interaction. Fixed grid memory and timing need measurement on the proposed computer.

| Recorded mission | Dispatch to dock | Plans | Transfers |
| --- | ---: | ---: | ---: |
| [Pharmacy → OPD](../reports/revC-route-4.json) | 98.6 s | 3 | 0 |
| [Supply store → Nurses’ station](../reports/revC-route-2.json) | 333.4 s | 9 | 2 |
| [Ward B → Laboratory](../reports/revC-route-3.json) | 356.0 s | 9 | 2 |

The [30 stop trials](../reports/revC-repeat.json) exercised three batches of ten goals, with separate rearming and 27 explicit resumes. The [23 unit tests](../reports/revC-unit-tests.txt) and [10 executive tests](../reports/revC-executive-tests.txt) include the mock fixture, booking checks and loss of clearance. These individual results are evidence of mitigation. Repeat under sustained load before claiming a permanent fix. The [six earlier delivery logs](REVISION-B.md) belong to Revision B.
