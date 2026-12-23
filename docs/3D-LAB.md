# ARIC Hospital 3D Lab · Revision C

See the [latest results](REVISION-C.md) and [hardware calculator](../ARIC-Hardware.html). The lab has two ways to run. For a demonstration without installing anything, open [ARIC-3D.html](../ARIC-3D.html) in a WebGL-enabled browser. **Offline · Preview** runs the JavaScript workflow from the first prototype. Its visual range rays are geometric estimates. Use **ROS 2 · Nav2 · Gazebo** for the physics-backed lab.

## Start and stop the lab

On this Mac, start Docker Desktop, then double-click [Launch ARIC.command](../Launch%20ARIC.command) or use the commands below from the project root. Open [the local operator console](http://127.0.0.1:8770/). The service is restricted to the host loopback address. A local lab container retains installed packages across stops. The initial install on another machine requires Internet access, a Linux container engine, a modern browser and ample free disk space. Allow at least 8 GB free for the installation and temporary package cache. Docker here has a 4 GB Linux VM. A first installation can take many minutes.

```sh
bash lab/run.sh start
bash lab/run.sh logs
bash lab/run.sh failure
bash lab/run.sh stop
```

Use `bash lab/run.sh restart` after changing the ROS nodes, calibration, generated world, HTML or scripts. This resets the run. The container is named `aric-ward-live`, with this project mounted read-only at `/ward`. Keep the project at the same path while using that container. The installer uses Ubuntu 24.04 and the signed ROS 2 apt repository. No GPU or X server is required on the host. Gazebo runs headlessly with software rendering.

If the console loses contact, check the lab logs. The supervisor shuts down the simulation stack when a child process exits and saves a diagnostic excerpt. Use `bash lab/run.sh failure` with the container running to see the last captured exit. Restart the lab and dispatch a fresh mission. Never infer that an interrupted job completed. Keep Gazebo at its default clock. An accelerated stress test ended in a controller crash as detailed in [Revision B](REVISION-B.md).

### First mission

1. Select **Pharmacy → Ward A**. Keep **Auto handoff** on and dispatch. The robot starts at the L1 dock. A full ROS run takes several minutes. The offline preview offers time compression.
2. Select **Follow**, zoom in, enable **LiDAR rays**, then rotate by dragging. Shift-drag pans. **Top** shows the route from above. Choosing a floor manually stops automatic floor selection until another camera preset or Home is selected.
3. Enable **Person ahead** to hold, then clear it. Try **Stop robot**, **Reset stop** and **Resume**. This exercises a software latch. It does not represent independent hardware braking.
4. Disable automatic handoffs to practice **Load & lock**, receipt with the public demo PIN `0423`, and **Secure lid & return**. Three bad attempts end the run. All loads and sender/receiver identities are synthetic.
5. In a new cross-floor run, inject **Car occupied** or **Door blocked** to wait outside. Clear the condition before the request deadline. A loss of clearance while crossing ends the run. **Wrong floor**, **Wrong car**, **Service recall**, **Stale report**, **Lift offline** and **Unknown sill** are failure tests. To simulate the known 80 mm wide no-gap lab profile, select **20 mm fixture** at the dock before dispatch. This changes only the mock evidence. The fixture setting stays fixed for that run. A conflicting **Unknown sill** still halts the trip. The separate MuJoCo model measures tread motion.
6. Run **OPD clinic → Laboratory** to test a single-floor delivery with synthetic temperature logging. Inject **Warm cargo** after loading to latch quarantine. Export the JSON before resetting. All tabs control the same ROS robot. Use only one operator at a time.

## Architecture

| Component | Role |
| --- | --- |
| [World generator](../lab/world.py) | Produces the SDF collision world, 5 cm occupancy grid, map metadata and 3D scene description from one coordinate set. |
| [Gazebo Harmonic world](../lab/ros/ward.sdf) | Four driven wheels, differential-drive plugin, ground truth publisher, three GPU LiDAR simulations and two isolated hospital areas. |
| [ROS launcher](../lab/ros/launch.sh) | Starts the bridge, three Nav2 lifecycle nodes, the mission executive, mock elevator and browser service in an isolated ROS domain and Gazebo partition. |
| [Nav2 configuration](../lab/ros/nav.yaml) | NavFn A* plans a path on the hospital map. Regulated Pure Pursuit follows it. A fixed-origin local costmap uses static geometry, the roof and low scanners and inflation. |
| [Mission executive](../lab/mission.py) | Calls ComputePathToPose then FollowPath per leg. Gates velocity on fresh telemetry, cargo state, lift evidence and operator holds. Displays the real path and simulated pose. |
| [Mock lift](../lab/elevator.py) | Independent HTTP service with assignments, sequence numbers, telemetry freshness, occupancy, doors, height rejection and fault injection. |
| [WebGL scene](../lab/web/scene.js) | Local Three.js rendering of the same layout with furnished rooms, interactive cameras and sensor beams. No external script hosting. |

The supported [Jazzy and Harmonic pairing](https://gazebosim.org/docs/harmonic/ros_installation/) runs inside Linux on Apple silicon. The [Gazebo differential-drive integration](https://gazebosim.org/docs/harmonic/moving_robot/) accepts velocity commands. The Nav2 [controller server](https://docs.nav2.org/jazzy/configuration_and_development/configuration_guide/core_servers/controller_server/) supplies path following.

The bridge sends simulation time, pose and scan measurements into ROS. Nav2 sends `/cmd_vel` to the gate, which publishes `/drive` to Gazebo. The robot's reported odometry and map transform use Gazebo ground truth. This intentionally isolates navigation control from localization uncertainty. There is no AMCL validation, wheel-slip estimation, SLAM, physical lidar driver or real elevator connection. Every route starts at the simulated L1 dock.

### Floor transfer and sensor limitations

The two floors occupy disjoint areas in one world, 40 m apart in X. That offset is hidden in the console. Each floor has the same geometry with different station assignments. Nav2 drives into a cabin bay, the mock confirms the trip and the executive moves the stopped model to the second bay with Gazebo SetPose. It verifies the new floor and cabin coordinates from fresh Gazebo data before commanding exit. The reverse trip uses a new reservation. This is a controlled pose transfer. Cabin movement, real vertical acceleration, door forces and entrapment are outside this model.

The doors and pedestrian displayed in WebGL are logical conditions, without physical contact in Gazebo. The pedestrian switch tests hold and resumption. It cannot establish person detection performance. Gazebo uses collision proxies for furnishings. Its 3D geometry is simpler than the WebGL art. The plan is global-static with local obstacle response. A blocked controller action stops the run for review. Automatic dynamic replanning around arbitrary obstacles is not implemented.

The roof scanner is 790 mm above the nominal floor. A second plane scans forward at 120 mm and a third scans downward from 115 mm at 6° and 20 Hz. The downward gate considers small raised returns in the forward strip. Nearby matching vertical surfaces are handled by the level-scan costmap. The gate is designed for this flat fixture only. It cannot qualify cables, voids, reflective doors, drop-offs, people or hospital service. Sensor visualization decimates real scan points for browser performance. Offline preview has the roof estimate only.

### Simulation API

The UI polls `GET /api/state` and queues JSON commands at `POST /api/action` on port 8770. A POST returns the last snapshot. Poll for the resulting phase. The mock service on `127.0.0.1:8766` inside the container is never published to the host. All its operations are JSON POSTs under `/mock/v1/`. A client uses reserve, state, boarded, state, release. Fault and reset are simulation controls only.

The [OpenAPI 3.1 file](../lab/mock.openapi.json) documents request and response fields, including deliberate fault values. A successful HTTP response alone never authorizes entry. The client checks for a new sequence and a sample age under one second. An unanswered reservation at rest can be retried once with the identical request ID after a timeout or disconnect. Other operations do not replay automatically. The request timeout is 400 ms.

| Endpoint | Body | Result |
| --- | --- | --- |
| reserve | request ID, numeric from and to floors | Trip ID and assigned car. Repeating the same active request is idempotent. Conflicting reservations are denied. |
| state | trip | Correlated telemetry with sequence, monotonic timestamp, mode, floor, door, hold, clearance and assumed sill height |
| boarded | trip | Starts a five-second simulated ride after valid admission |
| release | trip | Ends a valid session after arrival. The executive calls this after clearing the bay. |
| fault | key and boolean on | Injects or clears one condition |
| reset | empty object | Clears mock state for a new simulation |

The two processes share a monotonic clock inside one machine. A vendor integration must address clock domains, independent physical clearance, a measured threshold profile, authorization, session recovery, emergency override, identity and telemetry integrity. See [vendor handoff](LIFT.md). No mock endpoint or public demo PIN belongs in a live integration.

## Verification commands

For a quick offline audit, run `python3 lab/test/suite.py`. It checks the packaged JSON logs for receipt order, lift assignment cycles, floor transitions, temperature samples, return to dock and wrong-floor lockout. To rerun all seven cases on a local **idle simulator**, use `python3 lab/test/suite.py --run`. Allow approximately 35–50 minutes depending on machine load. The runner restarts the lab for each case, writes new evidence under `trials/`, and stops on failure. Review a previous set with `--folder trials/<timestamp>`. Avoid using the browser controls during automated runs.

From the project directory, run the following with the server running. The integration and prop scripts **reset the simulated mission**. Run those sequentially on an idle instance.

```sh
python3 lab/build.py
python3 -m unittest discover -s lab/test -v
node --test tests/*.test.js
node tests/sweep.js
.venv/bin/python physics/revision.py
.venv/bin/python physics/ramp.py
docker exec aric-ward-live bash -lc 'source /opt/ros/jazzy/setup.bash && python3 /ward/lab/test/executive.py'
docker exec aric-ward-live bash -lc 'source /opt/ros/jazzy/setup.bash && export ROS_DOMAIN_ID=71 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST && python3 /ward/lab/test/paths.py'
docker exec aric-ward-live bash -lc 'source /opt/ros/jazzy/setup.bash && export GZ_PARTITION=aric_sim GZ_IP=127.0.0.1 && python3 /ward/lab/test/scan_props.py'
docker exec aric-ward-live bash -lc 'source /opt/ros/jazzy/setup.bash && export GZ_PARTITION=aric_sim GZ_IP=127.0.0.1 && python3 /ward/lab/test/hazard.py'
python3 lab/test/integration.py 0 --stop
python3 lab/test/integration.py 1
python3 lab/test/integration.py 0 --negative wrong
python3 package.py
```

### Revision C regression commands

Run the following from the project directory in the listed environments. The physical model commands use MuJoCo. The Gazebo tests take over an idle simulation and reset it. Run a reset after each deliberate fault. Run the Chrome checks separately to avoid competing for CPU with Gazebo.

```sh
.venv/bin/python physics/traction.py --independent
.venv/bin/python physics/traction.py
.venv/bin/python physics/linked.py
.venv/bin/python lab/test/cables.py --raw
.venv/bin/python lab/test/cables.py
python3 lab/test/repeat.py
docker exec aric-ward-live bash -lc 'source /opt/ros/jazzy/setup.bash && export GZ_PARTITION=aric_sim GZ_IP=127.0.0.1 && python3 /ward/lab/test/hazard.py --round'
python3 lab/test/integration.py 0 --fixture --negative wrong
node lab/test/parts.cjs
```

To compare the historical controller workload use route indices 4, 2 and 3 in that order with the integration script in one session, then run the repeated-stop script. Normal speed is the default. The time-compressed stress experiment used a requested factor of 3 and encountered timing warnings. Keep the browser and controller tests separate.

The optional Chrome tests use Playwright available to Node. Run `node lab/test/visual.cjs` and `node lab/test/visual.cjs http://127.0.0.1:8770/`. The offline suite drives the workflow. The live browser smoke test inspects the scene, cameras and scan display. The separate integration scripts verify physical movement and state transitions. MuJoCo uses the project's existing Python environment as described in [the README](../README.md).
