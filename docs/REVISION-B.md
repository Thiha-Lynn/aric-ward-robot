# Revision B · Results and remaining risks

> Historical results. See [Revision C](REVISION-C.md) for the new drive, cable detection, controller tests and hardware pricing.

The [3D lab](3D-LAB.md) moves ARIC from a timed visualization to a robot driven by Nav2 in Gazebo. The separate [MuJoCo model](../physics/revB.xml) screens wheel, step and mounting choices. These are synthetic scenarios. The hospital layout, payload position, traction, powertrain and sensing assumptions require on-site validation.

## Hardware decisions

| Item | Revision A failure | Revision B design and outcome |
| --- | --- | --- |
| Ground contact | The original passive supports unloaded the drive wheels in one rigid geometry. The nominal version stalled at 10 mm. | Four powered 220 mm wheels, 280 mm wheelbase and 398 mm track. All four wheels grounded at the start of every [new strip test](../reports/revB-sills.csv). All 27 combinations at 10 mm crossed. |
| Upper sensor | A raised screen blocked 33 of 360 sampled directions. A 678 mm plane missed the high rail. | Recessed rear display and 790 mm roof plane. No body hits in the [3,601-beam sweep](../reports/revB-scan.csv). The 750–830 mm high rail and 20 mm pole were visible at 1, 2 and 4 m over 20 angular offsets each. |
| Low obstacle | The first scan missed a 180 mm high case. | A 120 mm forward fan saw the case at 1 and 2 m. Its maximum modeled range is 3.5 m. |
| Floor hazards | Horizontal planes missed the test cable. | A downward fan, 115 mm high and tilted 4°, checks the strip ahead. The 24 mm cable crossed the [detection line](../reports/revB-tripline.csv) in all 60 simulated approaches. It can still be invisible while stationary outside the line. A 10 mm cable was below the classifier threshold in all 60 approaches. |

The original hoverboard donor and ฿24,904 lab estimate do **not** cover Revision B. A four-motor drive, matching controllers and power system, recessed display, three sensing planes, protective devices and mounts require a new quote. No part was purchased. If funding is fixed, keep this as a comparison model while sourcing a bench fixture. Do not infer a 5 kg payload rating.

### Quantified mechanical boundary

For each vertical strip, the MuJoCo sweep used 0, 2 and 5 kg centered loads, tire friction coefficients 0.20, 0.45 and 0.70, and three approach speeds. The model limits each motor to an assumed 6 N·m. The Gazebo differential-drive plugin is a different velocity-controlled model. The strip results below come from MuJoCo only.

| Vertical rise | 0.15 m/s | 0.20 m/s | 0.35 m/s |
| --- | ---: | ---: | ---: |
| 2 mm | 9/9 | 9/9 | 9/9 |
| 5 mm | 9/9 | 9/9 | 9/9 |
| 10 mm | 9/9 | 9/9 | 9/9 |
| 15 mm | 2/9 | 8/9 | 9/9 |
| 20 mm | 0/9 | 0/9 | 0/9 |

**Keep the mock limit at 10 mm.** Reject a missing, invalid or larger value. Do not raise speed to force a crossing. The independent [beveled test fixture](../reports/revB-bevel.csv) with a 1-in-10 approach and departure cleared 18/18 cases at 15 and 20 mm and 0.20 m/s. That is a lab alternative only. It gives no permission to bridge or alter a real lift sill. No real gap, moving cab, trapped wheel or offset landing has been qualified.

The maximum modeled travel after a delayed powered stop command was 0.268 m in [81 cases](../reports/revB-stops.csv). The [turn study](../reports/revB-turns.csv) showed strong floor sensitivity. At 5 kg simulated payload, four seconds of turning produced approximately 2.11 rad at friction 0.20 and 0.46 rad at 0.70. Measure skid, wheel wear, current draw, tip margin, stop performance and loaded turning on actual surfaces. These simulations cannot specify emergency-stop separation.

## Gazebo observations

View the [hospital console](../reports/ros-console.png) and [three sensor planes in Follow view](../reports/ros-lidar.png). Both captures show a live ROS run with a wrong-floor fault scheduled for the first lift ride.

The [upstairs view](../reports/ros-upstairs.png) and [lift approach](../reports/ros-boarding.png) show the return leg after delivering to the nurses’ station. The wheel graphics approximate left and right rotation from planar pose changes. They do not measure tire slip.

The installed ROS 2 Jazzy environment used Nav2 1.3.14 on ARM64 Ubuntu 24.04. Map server, planner and controller entered active lifecycle state. The [42-leg planner audit](../reports/ros-plans.csv) explicitly supplied start and goal poses from all six mission templates. Every action succeeded on its own floor. This checks plan availability separately from drive execution.

A first live pharmacy run stopped at the doorway after 22.3 simulated seconds. The downward fan saw part of a vertical wall. The corrected classifier checks adjacent level rays for that vertical surface, leaving it to the Nav2 obstacle layer. The same mission then completed. Ground-truth pose is used in the controller loop. A real system still needs independent localization, confidence monitoring and a recovery strategy. A brief old-floor costmap observation can be rejected during the simulated pose jump. Exit planning requires the new Gazebo pose.

[Gazebo fixture results](../reports/gazebo-scan-props.json) use insertions at the dock, one at a time. The tool removes each object before testing the next. The 20 mm pole fixture is a square section in Gazebo and a round section in MuJoCo.

| Prop | Measurement from simulated sensor |
| --- | --- |
| Raised rail, 2 m forward of the body origin | Roof return at 1.795 m |
| Thin pole, 4 m forward | Roof return at 3.815 m |
| Low case, 2 m forward | Level front return at 1.545 m |
| 24 mm cable, 1.61 m forward | Downward height estimate 24.6 mm, versus 6.2 mm empty-floor baseline |

In [three moving trials](../reports/gazebo-tripline.json), the [test driver](../lab/test/hazard.py) placed a 24 mm high transverse strip at 2.30, 2.65 and 3.00 m from the dock. Nav2 drove along the normal Pharmacy approach and reached 0.54 m/s in each case. All three trials latched the floor-rise alert and stopped with the box locked. Estimated gaps from the enclosing rectangle of the stopped robot to the leading edge of the strip were 1.353, 1.335 and 1.304 m. Those gaps describe this idealized scene and do not set a physical stopping distance.

Those are centerline visibility tests. The downward gate uses a narrow height band and a geometric filter, so offsets, slopes, overlapping objects, false returns and drop-offs remain open risks. Verify coverage independently with physical props and suitable protective hardware.

## End-to-end driving

| Recorded run | Dispatch to receipt | Dispatch to dock | Travel | Verified transfers |
| --- | ---: | ---: | ---: | ---: |
| [Pharmacy → Ward A](../reports/ros-ipd.json) | 189.0 s | 362.3 s | 123.94 m | 2 |
| [OPD → Laboratory](../reports/ros-opd.json) | 63.9 s | 115.7 s | 46.66 m | 0 |
| [Supply store → Nurses’ station](../reports/ros-route-2.json) | 173.5 s | 331.9 s | 99.81 m | 2 |
| [Ward B → Laboratory](../reports/ros-route-3.json) | 286.9 s | 339.4 s | 114.00 m | 2 |
| [Pharmacy → OPD](../reports/ros-route-4.json) | 63.3 s | 100.8 s | 37.01 m | 0 |
| [Nurses’ station → Treatment](../reports/ros-route-5.json) | 175.1 s | 322.7 s | 106.47 m | 2 |

All times use the simulation clock. These trials used automated staff confirmation and synthetic loads. Pharmacy to Ward A includes a simulated emergency stop, separate reset and resume, a pedestrian hold and two replans. The OPD to laboratory run recorded 35 synthetic temperature samples. Distances omit the virtual connection between floors. The public demo code is not production authentication. Simulated times include control and recovery overhead and cannot be used to promise real delivery times.

In the [wrong-floor test](../reports/ros-wrong-floor.json), Nav2 drove into the first-floor cabin. The mock reported the wrong landing. The robot was stationary at 0 m/s with the box loaded and locked. The executive recorded zero transfers and no receipt. The run required a simulation reset.

### Reliability findings

The supply store and Pharmacy to OPD trials used an accelerated Gazebo clock with a requested factor of 3. Actual acceleration varied. Lift delays remained on wall time. During the subsequent Ward B trial in that session, the [Nav2 controller aborted](../reports/ros-accelerated-abort.txt) during entry. The supervisor shut down the rest of the stack. The cause is unresolved. Avoid accelerated ROS runs and use the standalone browser preview for time compression. The launcher retains process exit diagnostics and requires a fresh mission after a crash.

A [separate normal-speed attempt](../reports/ros-late-booking.txt) stopped at the lobby when a reservation response timed out during a concurrent headless browser test. The mock client now retries a timed-out reservation once with the same request ID while stationary. A lost-reply test checks that this produces exactly one booking. It never retries boarding, telemetry or release on a timeout. The real API must supply its own idempotency and recovery semantics.

After the change, the Ward B run completed in a fresh instance at normal speed. It recorded 127 simulated temperature samples from 4.200 to 4.383 °C. This successful retry does not establish long-duration controller stability. A supervised soak test across repeated missions, with host CPU and memory monitoring, remains open.

## Software coverage

- [16 Python checks](../reports/ros-unit-tests.txt) cover loopback HTTP, response fields, competing reservations, lost replies, malformed data, service mode and height, geometry consistency, map layout and Revision B regressions.
- [Nine executive tests](../reports/ros-executive-tests.txt) exercise manual handoff, PIN lockout, delayed and interrupted crossings, lift faults, cold-chain quarantine, sensor loss and velocity limits. They substitute deterministic navigation and time for Gazebo so that each failure condition is reproducible.
- [26 Node checks](../reports/unit-tests.txt) and the [1,296-case sweep](../reports/missions.csv) exercise the original JavaScript workflow, not 1,296 physical Gazebo jobs.
- The standalone browser test checks WebGL initialization, floor changes, mobile layout, follow view, full delivery and wrong-floor lockout. The connected browser test checks the live telemetry view and scan overlay.
- The [six completed routes](../reports/ros-deliveries.csv) cover about 528 m of travel and eight verified floor transfers. The [audit script](../lab/test/suite.py) checks all six logs plus the deliberately rejected landing. These are individual successful cases alongside the earlier failures documented above. They cannot establish deployment reliability.
