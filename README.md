# ARIC Ward Robot · Hospital 3D Lab

## One Round · Blender film and Windows rendering

[Windows RTX 5090 quick start](cinema/README.md) · [Eight-minute narrated storyboard](https://github.com/Thiha-Lynn/aric-ward-robot/releases/download/film-v1.0.0/ARIC-Storyboard.mp4) · [Render-only ZIP](https://github.com/Thiha-Lynn/aric-ward-robot/releases/download/film-v1.0.0/ARIC-Render-Windows.zip)

Clone this repository to follow updates. Open **cinema/Render.cmd** on Windows. Start with the dependency check and eight-frame benchmark. The full render uses 11,520 frames and includes a separate audio mix, chapter markers and selectable English subtitles. The review download uses one still per chapter. The 36-second clip below is the animated preview.

~~~powershell
git clone --depth 1 https://github.com/Thiha-Lynn/aric-ward-robot.git ARIC
cd ARIC
.\cinema\Render.cmd
~~~

## Explore the robot and hospital

[3D studio](ARIC-Studio.html) · [36-second video](ARIC-Preview.mp4) · [Editable Blender project](ARIC-Assembly.blend) · [Controls and rebuild instructions](docs/STUDIO.md) · [Component guide and film transcript](docs/COMPONENTS.md)

Select **Robot → Wiring** to trace signals, **Circuits** to isolate a module or **Hospital** to replay a Gazebo trip. **Play film** opens the eight-minute interactive walkthrough. The electronics and harnesses illustrate functions. Use the separate ROS lab below for live simulation.

## Run and compare measurements

[Open the recorded trials](ARIC-Results.html) · [Run another batch on this Mac](Run%20ARIC%20Trials.command) · [Batch guide and interpretation](docs/MEASURE.md) · [GPU worker ZIP](ARIC-Lab-Korea.zip)

The included results contain timestamps, sampled positions, velocities and lift events. The four new deliveries, 1,200 wheel simulations and 979,200 matched C++ scan pairs are documented in [the measurement guide](docs/MEASURE.md). Start with route 4 for repeatability. The lab worker runs a separate synthetic cable experiment. No hardware measurements or external lab results have been received.

## Revision C · Linked drive, floor scan and Nav2

[Revision C baseline](docs/REVISION-C.md) · [Interactive hardware calculator](ARIC-Hardware.html) · [Purchasing plan](docs/HARDWARE-C.md) · [Parts CSV](reports/revC-parts.csv)

The simulated platform uses a linked two-motor drive model for traction analysis. The recommended ฿24,363 bench build assumes borrowed computing and two borrowed sensors. A complete set of listed candidates with reserve costs ฿36,648. Review the performance limits before purchase. The old 2D cost tab documents the first concept only.

## Start the 3D lab

- [Open the local ROS 2 console](http://127.0.0.1:8770/) when the lab is running. Double-click [Launch ARIC.command](Launch%20ARIC.command) on the Mac or run `bash lab/run.sh start` from here. Use [Stop ARIC.command](Stop%20ARIC.command) or `bash lab/run.sh stop` to free CPU and RAM.
- [Open the standalone 3D preview](ARIC-3D.html) for a portable browser demo without Docker or ROS.
- [Read the 3D operating guide](docs/3D-LAB.md) and [Revision C results](docs/REVISION-C.md) for architecture, commissioning limits, test scope and failure cases.
- [Review the six route logs](reports/ros-deliveries.csv) and the [mock lift OpenAPI contract](lab/mock.openapi.json). Run `python3 lab/test/suite.py` to audit recorded deliveries offline. Use `python3 lab/test/suite.py --run` to restart the local lab and repeat the six routes and wrong-floor scenario on an idle machine.

**Previous hardware scope** — Revision B simulates four driven wheels and three optical planes. It has no supplier quote. The earlier budget calculator and two-wheel estimates below apply to the original concept only. All live controls operate simulated equipment.

## Original 2D workflow and cost calculator

[Open the offline simulator](ARIC-Simulator.html) in Chrome, Edge, Firefox or Safari. It runs locally from one file. Chrome was tested. The [original project](https://cnacha-mfu.github.io/aric-ward-robot/?lang=en) belongs to ARIC at Mae Fah Luang University. This implementation uses synthetic layouts and dummy cargo. It sends no commands to any robot or lift.

**Best first build** — a supervised, low-speed, single-floor lab cart with a locked box, starting with dummy supplies. Hold off on buying a drive base until the controller, physical dimensions, stop path, and lift sill have been checked. The estimate leaves ฿96 under the cap. A missed item could use all of it.

## Five-minute demo

1. Leave **Pharmacy → Ward A** selected. Choose **32×**, tick **Automate staff actions**, then **Dispatch robot**. Follow stays with the robot as it changes floors. The complete round trip takes roughly 12 seconds of foreground browser time.
2. Start a new delivery. Turn automation off. Pick **OPD → Laboratory**, then dispatch. Choose **Load & lock**. At the lab enter a wrong PIN once, then use the public demo PIN `0423`. Remove the dummy box and choose **Close lid & return**.
3. On another run, enable **Person ahead** and then clear it. Enable **Closed aisle** before dispatch to force a detour where relevant. **Emergency stop** latches. Resetting that stop still requires an explicit resume.
4. Try **Wrong floor** before a cross-floor mission or **Warm cargo** on a chilled run. Critical faults end the run and require a simulation reset. Export the JSON before reset. Switches apply where relevant to the current route. A lost door clearance while crossing is more serious than a closed door before boarding.
5. Open **Parts budget**. Switch between lab, fuller and original scopes, enter actual quotes and export CSV. Costs are in THB. Changing the build or reloading discards edits.

The mission clock pauses when the tab is hidden or the planner is open. It runs through ordinary staff waits and the simulated stop. Browser pause freezes the virtual world. Reset, a new delivery or a reload clears the in-memory log. Never enter patient data, real credentials or a real release code.

## Decisions and evidence

- [Research, component selection, price checks and product plan](docs/BUILD.md)
- [Lift handoff contract and vendor questions](docs/LIFT.md)
- [Validation results, assumptions, failures and next tests](docs/VALIDATION.md)
- [Site survey form](docs/SURVEY.md)
- [Cost comparison CSV](reports/budget.csv) · [Mission trials](reports/missions.csv) · [Summary](reports/summary.json) · [Physics routes](reports/routes.csv) · [Stopping](reports/braking.csv) · [Raised strips](reports/sills.csv)
- [Ideal scan visibility](reports/visibility.csv) · [Support comparison](reports/support-options.csv)

## Reproduce the work

Run from this directory. The HTML demo needs no dependencies. Workflow tests need Node.js 20+ and the physics scripts use Python 3.12 and MuJoCo. Tested on Apple silicon with Node 24, Python 3.12 and MuJoCo 3.17.0.

```sh
node --test tests/*.test.js
node tests/sweep.js
python3 -m venv .venv
.venv/bin/python -m pip install -r physics/requirements.txt
.venv/bin/python physics/check.py
.venv/bin/python physics/compare.py
.venv/bin/python physics/routes.py
.venv/bin/python physics/visibility.py
python3 package.py
```

For the optional Chrome smoke test, make Playwright available to Node, install Chrome, then run `node tests/browser.cjs`. It tests the source page and the bundled HTML and writes screenshots to the system temporary directory. No server is needed. Edit the separate source files and regenerate the bundle with `python3 package.py`. The archive excludes virtual environments.

## Implementation boundaries

| Files | What runs |
| --- | --- |
| `simulation.js`, `lift.js` | 20 Hz deterministic mission logic, graph routes, demo custody, lift booking and synthetic observations |
| `index.html`, `app.js`, `map.js`, `style.css`, `robot.svg` | Operator interface, floor plan, fault controls, logs |
| `budget.js`, `planner.js` | Cost presets, recalculation and CSV export |
| `physics/ward.xml`, `physics/*.py`, `physics/paths.js` | Separate rigid-body model and offline replay of the same nominal waypoints |
| `tests/`, `reports/` | Regression checks, parameter sweeps and generated outputs |

There is no live elevator adapter, hardware firmware, secure identity service, camera recognition, autonomous charging, Nav2 deployment on physical hardware or clinical approval in this build. The simulated stop is a UI control. Physical safety must be independently designed and tested.
