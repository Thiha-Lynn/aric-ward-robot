# ARIC Ward Robot · Engineering and purchasing plan

> **Earlier baseline.** See [Revision B](REVISION-B.md) and the [3D lab guide](3D-LAB.md) for the subsequent ROS 2, Nav2 and Gazebo implementation, new sensor and wheel models, and the HTTP elevator mock.

**Recommendation for 23 April 2027** — demonstrate supervised delivery of sealed dummy supplies on a controlled route. Keep the two-floor interactive demo available whether or not the lift vendor is ready. Sponsor an independent safety review before any trial in a shared corridor. Treat deployment in a working hospital as a separate decision.

## What exists

I inspected the [ARIC concept](https://cnacha-mfu.github.io/aric-ward-robot/?lang=en), its [public repository](https://github.com/cnacha-mfu/aric-ward-robot) and the navigation project it cites. At review on 22 December 2026 the ARIC repository root contained a bilingual HTML presentation and two logo files. Its Three.js model follows a timed, repeating OPD–lab path with an animated lid. A photograph, measured mass, fabrication drawing, motor interface, commissioned hospital map, verified stop performance and vendor API were unavailable in that material. Physical hardware outside the repository has not been inspected.

The brief targets a 600 × 450 mm base, a roughly 500 × 350 × 350 mm internal lockbox, an optional 20–25 L ice box, PIN or QR receipt, two floors, a shared lift and a ฿25,000 new-parts ceiling. Its proposed first routes are pharmacy to inpatient ward and outpatient clinic to lab. The new demo covers those plus four variants, with synthetic telemetry and no hospital connection.

## Which patterns transfer

The following are comparators, not a ranking by reliability. Manufacturers describe features and examples. Their websites do not establish performance at MFU.

| Reference | Evidence or pattern | ARIC decision |
| --- | --- | --- |
| [PUDU BellaBot](https://www.pudurobotics.com/en/products/bellabot) | Detachable trays, tray sensing and multiple ways to call a runner | Use removable clean inserts and one-action dispatch. Presence sensing cannot establish who received a package. |
| [KEENON DINERBOT T10](https://www.keenon.com/en/product/T10) | Vendor lists 48.6 × 55.5 cm footprint, 59 cm minimum passage and 40 kg total capacity with multiple cameras | ARIC is comparable in footprint only. Measure swept turns around occupied beds. Never copy the T10 clearance or payload rating. |
| [Bear Robotics Servi](https://www.bearrobotics.ai/servi) | Stabilized trays, weight sensing and automatic return | Restrain the load, tune low acceleration, request an explicit receipt and return only once the lid is secure. |
| [PUDU FlashBot with Nippon Otis](https://www.pudurobotics.com/about/news/652128195da24800447b01c3) | An actual vendor integration used a dispatch service at elevator-group level | Establish whether the hospital has robot integration, permission for another client and a guaranteed hold. Verify cost in writing. |
| [Aethon hospital design](https://aethon.com/hospital-design-and-automation/) and [lab transport](https://aethon.com/mobile-delivery-robot-for-hospital-labs/) | Distinct logistics workflows, route demand, car use, controlled access and staging | Design the queue and clear staging space before optimizing speed. Keep specimen logistics separate from bulk carts, waste and linen. |
| [Relay at BayCare](https://relayrobotics.com/case-studies/baycare-health-system) | Vendor reports a multi-hospital fleet handling smaller deliveries | Time the staff work that remains at both ends. Compare matched manual trips before promising savings. |
| [Diligent Moxi](https://www.diligentrobots.com/faq) | Hospital assistant handles non-patient-facing tasks and elevator use | Start with a fixed staff handoff. Avoid the cost, pinch hazards and commissioning work of an arm. |
| [Lucki at Siriraj Hospital](https://tkkcorporation.com/en/blog-contents/ksi-solution-lucki-robot-siriraj) | Thai distributor reports delivering two service robots in September 2025 | A local reference for operator interviews. The announcement does not establish clinical transport, lift compatibility or cost. |
| [Tartu University Hospital field study](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2022.922835/full) | Researchers reported challenges with crowded areas, legacy doors and keeping lift approaches free | Map waiting bays away from traffic, avoid improvised access control and test human priority with actual site staff. |

Restaurant robots offer useful handoff, call and return patterns. Hospital transport also needs release authorization, traceable custody, compatible cleaning, escalation and a human fallback. A box containing a returned dirty item should never enter the clean delivery workflow by default. Begin with a single clean-use class.

## Simulation platform decision

| Platform | Best use here | Decision |
| --- | --- | --- |
| [Offline simulator](../ARIC-Simulator.html) | Staff walkthroughs, planning, lift state contract, fault injection and fast scenario sweeps | Implemented. Runs on a laptop or phone browser without a server. No range sensor simulation. |
| [MuJoCo](https://mujoco.readthedocs.io/en/stable/index.html) | Wheel loading, traction, relative sensitivity to motor response, payload and raised strips | Implemented headlessly. Repeat with measured dimensions, tire contact, caster drag and pack limits. |
| [Gazebo Harmonic with ROS 2 Jazzy](https://gazebosim.org/docs/harmonic/ros_installation/) | Simulated sensors and the ROS message path used by a robot | Implemented and run with Nav2 in Ubuntu 24.04 for [Revision B](REVISION-B.md). The earlier 2D baseline used a separate workflow simulation. |
| [Nav2 Collision Monitor](https://docs.nav2.org/jazzy/configuration_and_development/configuration_guide/core_servers/collision_monitor/configuring_collision_monitor_node/) | Test stopping and slowdown based on laser and range data | Add as a software layer. Nav2 explicitly disclaims hard real-time safety certification. |
| [Open-RMF demos](https://github.com/open-rmf/rmf_demos) and [RoMi-H](https://www.openrobotics.org/blog/2021/2/10/romi-h-bringing-robot-traffic-control-to-healthcare) | Shared traffic, doors, lift sessions and scheduling | Rehearse in the multi-level hotel world when confirming interoperability with the incumbent fleet. RMF needs an actual lift adapter. |
| [Webots](https://cyberbotics.com/) | Interactive desktop models on macOS, Linux or Windows | Practical alternative if a team needs a graphical simulator locally before setting up the ROS host. Avoid maintaining two uncalibrated worlds. |
| [CoppeliaSim](https://www.coppeliarobotics.com/) | Jointed mechanisms, coupled scenes and motion planning | Reconsider if powered lids or manipulation become a funded requirement. |
| [NVIDIA Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html) | Sensor rendering and synthetic perception scenarios on compatible GPU hardware | Defer. The current budget buys a mobile base and compute, and the first experiment needs no trained vision model. |

The reference [hospital-robot-navigation project](https://github.com/Shabaz1007/hospital-robot-navigation) describes a 30 × 20 m world, a separate robot-description package, Gazebo, SLAM Toolbox and Nav2. Use its single-source layout idea. Check both repositories’ licenses and version compatibility before reusing any files. No external robot code or meshes were imported.

### ROS integration backlog

1. Survey floor coordinates, doorway sides and permitted lanes. Maintain one authoritative layout for collision walls, occupancy maps, graph nodes and lift lobby poses. Mark restricted areas, charging, manual retrieval and places where waiting blocks egress.
2. Create the measured robot description with mass, wheel separation, caster behavior, bumper and full swept footprint. Publish simulated odometry, transforms, scan and low-level range data. Compare signs, units, timestamps, wheel slip and missing-data behavior against the bench.
3. Build each map in a controlled session. Re-localize against a saved floor map before ordinary travel. Test localization loss, elevator reflections, a cart leg below the scan plane, overhanging bed rails, a closing door and stale velocity commands. Use only props during initial trials.
4. Keep the general-purpose Pi responsible for mission logic, navigation and the authenticated gateway client. A separate drive supervisor handles command freshness, wheel feedback and inhibit. A qualified engineer must design the independent stop path, protective devices, braking and restart prevention. Separate cargo latch control from motion enable.
5. If running a shared fleet, let the hospital’s assigned coordinator own the lift reservation. Add [the lift contract](LIFT.md), including restart and assistance workflows. Test on a disconnected sandbox before connecting equipment.

## Price audit and choices

The [line-by-line worksheet](../reports/budget.csv) and the simulator's **Parts budget** use THB. Published prices are planning evidence, subject to stock, variant, VAT and shipping checks. No purchases or supplier reservations have been made.

| Build | Parts | Reserve | Total | Amount below / above ฿25,000 |
| --- | ---: | ---: | ---: | ---: |
| [Published ARIC estimate](https://cnacha-mfu.github.io/aric-ward-robot/?lang=en) | 21,000 | 3,200 fixed | 24,200 | 800 below |
| Lean lab, 4 GB Pi, current tablet, simple case | 21,655 | 3,249 | **24,904** | **96 below** |
| Fuller prototype, 8 GB Pi, screen, camera and cold insert | 28,965 | 4,345 | **33,310** | **8,310 above** |

The revised reserve is 15% of parts rounded up to the next baht. The lab option assumes an existing display and defers camera, QR scanning and cold hardware. It uses a cheaper case and a 4 GB board that must pass the load test. It preserves the stop, power, bumper and watchdog allowances. If estimates rise, borrow a verified compute kit or build the lockbox and software first. Never reduce protective measures to hit the cap.

| Price check | Observed price | Procurement interpretation |
| --- | ---: | --- |
| [Globaltronic Pi 5 variants](https://gti.co.th/product/raspberry-pi-5-1gb/) | 4 GB ฿3,980, 8 GB ฿6,390 | Prices from the indexed variant list. Confirm the chosen RAM revision and quote. The original ฿3,500 bundled allowance is optimistic. |
| [Cytron active cooler](https://th.cytron.io/p-black-active-cooler-for-raspberry-pi-5) | ฿230 | Add storage, allowed at ฿450, and test installed thermal performance. |
| [Arduitronics YDLIDAR X2](https://www.arduitronics.com/product/4403/ydlidar-x2-lidar-360-degree-laser-range-scanner-8m-supports-ros) | ฿2,895 | Confirm adapter and [driver settings](https://github.com/YDLIDAR/ydlidar_ros2_driver/blob/master/details.md). Short-range navigation candidate. |
| [Arduitronics RPLIDAR A1M8-R6](https://www.arduitronics.com/product/2218/rplidar-a1m8-r6-360-degree-laser-scanner-development-kit-ros-supported) | ฿3,585 | Adds ฿690 before reserve. Select on measured performance on the intended floor and available support. |

Simply repricing the 8 GB bundle and laser in the published bill brings it to **฿27,665** with its existing reserve. The fuller estimate also adds omitted items. Every other worksheet cost is an allowance based on the project or an engineering estimate. The ฿5,000 donor is especially uncertain. There is no confirmed compatible new unit at that price.

**Outside all three totals** are commercial safety equipment or engineering changes identified by review, labor, calibration, test instrumentation, power and EMC testing, tools, spare packs, maintenance, operational support, network work, hospital review, access integration, installation, API contracts, and automatic charging hardware. Secure independent quotes and approved safety specifications before committing. A donor that fails screening invalidates the cap assumption.

## Build decisions and bench sequence

| Subsystem | Prototype direction | Verify before proceeding |
| --- | --- | --- |
| Envelope | 600 × 450 mm floor footprint. Nominal on-center turning sweep diameter is 750 mm before protrusions or clearance. Make a full-size cardboard template. | Measure cable exits, bumper, lid arc, handles, hand clearance, center of mass, floor irregularities and floor-to-floor transport. Add a safe manual recovery method. |
| Drive | [ROMR](https://pmc.ncbi.nlm.nih.gov/articles/PMC10197097/) is a hoverboard engineering reference. Its published platform rating and cost cannot be inherited by ARIC. Start with an adjustable support test fixture. | Identify the actual board and processor against [the firmware project](https://github.com/EFeru/hoverboard-firmware-hack-FOC). Check software license obligations. Verify speed feedback, controllable low speed, watchdog, braking on power loss, parking, pack and charger provenance. Reject unidentified donors. Consider an integrated commercial base if those checks fail. |
| Power | An independently reviewed pack, charger, protected distribution and properly rated regulated compute rail. The [Pi 5 manufacturer](https://www.raspberrypi.com/products/raspberry-pi-5/) recommends a high-quality 5 V, 5 A supply. | Verify voltage at startup and motor transients, cooling, current limits, regenerative energy, brownout response and charge interlocks. [CPSC’s hoverboard guidance](https://www.cpsc.gov/s3fs-public/Hoverboard-Safety-Alert.pdf) warns about electrical and fire risk. A donor’s original approval does not validate a modified robot. |
| Perception | The raised display occluded 33 of 360 simulated rear-facing and surrounding rays. Use a separate tablet in the lab. Test a recessed display, a low bumper and independent protective sensing. No raw camera storage. | Use test fixtures for overhangs, low objects, dark surfaces, glass, ramps and drops. Keep hazardous routes physically excluded. Select appropriate protective sensing and independent control through risk assessment. |
| Custody | One lidded box, separate latch and lid feedback, removable dummy insert. Lock before movement. | Prove false-close detection, power-loss behavior, supervised recovery override, audit completeness and cleaning compatibility. Production requires identity-bound single-use authorization, expiry, independent sender and receiver events and hospital-approved record retention. The demo PIN is public. |
| Cold insert | The nominal 500 × 350 × 350 mm cavity is 61.25 L of geometric space. A cooler’s marketed internal liters give no guarantee of exterior fit. | Check outer dimensions, handle swing, gel packs, recorder, spill containment, payload and center of gravity together. Qualify the specific packaging and route with pharmacy or laboratory ownership. The [WHO temperature-controlled transport supplement](https://www.who.int/docs/default-source/medicines/norms-and-standards/guidelines/distribution/trs961-annex9-supp12.pdf) is a starting reference. |
| Hygiene | Smooth removable surfaces and sealed seams. One approved cargo class during any initial pilot. | Obtain infection-control sign-off on cleaning agents, dwell time, surface compatibility and handling after contamination. Follow local policy and [CDC equipment cleaning guidance](https://www.cdc.gov/infection-control/hcp/core-practices/index.html). Keep soiled materials outside the clean workflow. |

The 0–5 kg simulations are exploratory loads. Payload includes packaging, coolant and restraints. No load rating has been established. Measure energy over complete missions with the actual pack. Derive runtime from usable watt-hours after reserve divided by measured mean watts, and release a mission only with enough battery for delays, a failed lift attempt and recovery.

## Four-person prototype schedule

| Window | Primary owners | Exit evidence |
| --- | --- | --- |
| Weeks 1–2, January | Workflow lead and mechanical lead | [Survey](SURVEY.md), baseline manual trips, candidate route, authorized API contact, sill profile, physical box template, priced BOM and hazard register. |
| Weeks 3–4 | Navigation and app leads | Rerun simulator with measured distances. Agree on exception language, public-demo limits, route exclusions, dispatch roles and receipt evidence. Prepare a disconnected ROS sandbox. |
| Weeks 5–7, February | Mechanical and navigation | Independent review of drive and power. Inspect supported hardware. Verify wheels-off-ground command loss and stop behavior before a contained low-speed empty-base test. |
| Weeks 8–10 | All four | Dummy ballast, measured braking, support shims, latch failures, thermal dummy, doorway rig, mock lift loss and recovery. Resolve failures before movement near people. |
| Weeks 11–13, March–April | Workflow and navigation | Closed-area single-floor tests under direct supervision. Record all interventions. If authorized and technically ready, rehearse the vendor sandbox and empty lift with facilities. |
| Weeks 14–16, by 23 April | All four plus approving staff | Demonstrate the highest completed stage. Present measured and simulated results separately. Keep a supervised human courier fallback. No deadline overrides a failed safety gate. |

Review relevant risk frameworks with the hospital’s safety engineer, including [ISO 12100 machinery risk assessment](https://www.iso.org/standard/12100), [ISO 13850 emergency stop](https://www.iso.org/standard/13850) and the scope of [ISO 3691-4 for driverless industrial trucks](https://www.iso.org/standard/83545.html). Applicability, Thai requirements and medical-device classification require competent local review. No compliance claim follows from this plan.

## How to decide whether to expand

Measure by route and shift. Record requests, receipts, failures, assists, busy-lift wait, end-to-end time, time to return, active staff seconds, missed pickups, late handoffs, custody exceptions, and directly measured thermal excursions where approved. Count every retry and abandoned job. Compare staff minutes per matched manual delivery with loading, dispatch, unloading and rescue time per robot delivery. Calculate cost per successful delivery including staffing, maintenance and fixed integration costs. A fast route with extra handling can lose staff time. Escalate critical events immediately and suspend trials until reviewed.
