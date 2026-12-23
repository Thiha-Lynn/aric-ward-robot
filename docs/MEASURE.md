# Run more ARIC simulations and check the evidence

[Replay the four recorded deliveries](../ARIC-Results.html) · [Individual results](../reports/measured/summary.csv) · [Route statistics](../reports/measured/by-route.csv) · [Lab worker](../ARIC-Lab-Korea.zip)

## Run on this Mac

Double-click [Run ARIC Trials.command](../Run%20ARIC%20Trials.command). Press Return twice for route 4, three times. Allow about six minutes on the tested M2 once the lab is warm. The launcher starts Docker Desktop if needed, keeps the Mac awake during the batch and opens the new report. Keep the lid open. Setup on a fresh computer needs Docker, Python 3.10+ and time to install the lab as described in [3D Lab](3D-LAB.md).

From a terminal in the project folder, a longer batch is:

```sh
bash lab/run.sh start
python3 -u lab/test/batch.py --routes 4 --repeat 10
```

Budget about 20 minutes on this Mac for those ten deliveries. For a wider test, run the first command below. The other examples each start separate experiments. Run one at a time. The six-route set repeated twice can take over an hour.

```sh
python3 -u lab/test/batch.py --routes 0 1 2 3 4 5 --repeat 2
python3 -u lab/test/batch.py --routes 4 --mode stop --repeat 3
python3 -u lab/test/batch.py --routes 0 --mode wrong --repeat 2
python3 -u lab/test/batch.py --routes 0 --mode offline
python3 -u lab/test/batch.py --routes 0 --mode sill
python3 -u lab/test/batch.py --routes 0 --mode fixture
```

| ID | Pickup → destination | Lift |
|---|---|---|
| 0 | Pharmacy → Ward A | Yes |
| 1 | OPD → Lab | No |
| 2 | Supply store → Nurses | Yes |
| 3 | Ward B → Lab | Yes |
| 4 | Pharmacy → OPD | No |
| 5 | Nurses → Treatment | Yes |

Normal runs deliver and return. Stop mode tests stopping, rearming, resuming and a pedestrian hold. On lift routes, wrong landing, unavailable service and an unknown tall sill should lead to a locked refusal before transfer. Fixture mode is the separate 20 mm simulation override. It does not change the regular 10 mm sill limit. All elevator calls stay inside the mock lab.

The runner needs an idle, fault-free lab and a POSIX host such as macOS or Linux. Use only one driver of the [live console](http://127.0.0.1:8770/) and leave the controls alone during recording. Runs share one simulated controller with a reset between trips. The first unexpected failure stops the batch and requests a simulation stop. Preserve the trial folder and check `bash lab/run.sh logs` and `bash lab/run.sh failure` before resetting the lab. When finished, `bash lab/run.sh stop` stops the container.

## Read the numbers

The terminal prints an Evidence folder under `trials/`. To rebuild the dashboard and grouped CSV for any run, replace the folder with that path. This example uses the bundled recordings.

```sh
python3 lab/test/results.py reports/measured --html replay.html
```

- The viewer opens offline. Pick a run, scrub or play its path, then inspect the event log. Use the scan study selector to compare the two independent sensor programs.
- Each run has a raw CSV of state polls and command responses plus a final JSON snapshot. Polls are about 0.3 wall seconds apart. A command may return an older snapshot. Playback uses state polls after dispatch. Peak speed is sampled.
- The manifest includes experiment settings, host and Python versions, file hashes, scheduled count and outcomes. Compare scheduled and recorded counts after an interruption. The summary includes failed runs and expected refusals. Only delivered runs contribute to the route medians.
- Receipt and elapsed are simulated seconds from dispatch to confirmation and dock return respectively. Wall seconds include reset, setup and polling. Travel is planar metres without the floor change. Dock error is final planar distance to the goal, in metres in the CSV. Gazebo supplies the position. A Nav2 goal tolerance of 14 cm does not verify charger engagement.
- Running `python3 lab/test/suite.py` audits archived cases. Use the batch runner for fresh evidence. Even with identical settings, controller scheduling can change arrival times.

| Fresh Gazebo run | Completed | Receipt (s) | Return (s) | Travel (m) | Wall (s) |
|---|---:|---:|---:|---:|---:|
| Pharmacy → OPD, median | 3/3 | 60.576 | 97.844 | 37.001 | 118.825 |
| Pharmacy → Ward A, two mock transfers | 1/1 | 185.222 | 357.532 | 123.887 | 415.592 |

Route 4 return times spanned 97.332–98.390 simulated seconds. Dock errors across all four trips were 12.83–13.32 cm. Four clean trips do not establish a Nav2 crash rate. The lift changes the robot's simulated pose between floors. Real ride dynamics, controller latency and the future provider API remain unmeasured.

## Scale the mechanical and sensor tests

Use the Python environment from the [project setup](../README.md). These commands write new files and refuse to overwrite existing observations.

```sh
.venv/bin/python physics/uncertainty.py --draws 600 --seed 417 --workers 2 --out trials/wheels.csv
.venv/bin/python lab/test/paired_scan.py --seed 417 --phases 64 --out trials/scans.csv
python3 lab/test/results.py reports/measured --wheels trials/wheels.csv --scans trials/scans.csv --html study.html
```

For new inputs use seed 418, 2,000 draws, 128 phases and new file names. A wheel draw tests both speeds. To replay a specific pair use `--seed 417 --replay 0` and a fresh output file. The report defaults to the archived mechanical test and includes the two archived scan studies independently. The optional flags select a different wheel CSV and add a scan study.

[MuJoCo results](../reports/stress-wheels.csv) cover 600 matched draws of a 20 mm strip at 0.15 and 0.20 m/s. Payload ranged from 0.2 to 5 kg, friction from 0.2 to 0.7 and approach angle from −5° to +5°. Some draws vary strip width, payload offset and torque limit. All 1,200 passed the model criteria. Median lateral drift was 4.23 and 3.40 cm respectively, with maxima of 12.58 and 13.82 cm. The maximum at the faster speed leaves little margin to the model's 15 cm limit. No real elevator gap or tire compliance was measured.

[NumPy](../reports/stress-scans.csv) tested 57,600 matched cable and empty-floor approaches. [C++ on the Mac](../reports/scan-cpu.csv) tested 979,200 pairs over 17 replicates with a separate random generator. Each pair uses the same noise for both approaches. Keep these studies separate. For a 10 mm cable at 4 mm noise and zero drift, the C++ study recorded 9,792/9,792 cable-only alerts at 20 Hz and 9,595/9,792 at 6 Hz. Sampling resolution also differs between these settings. At 20 Hz with +0.2° drift, all 9,792 empty floors also triggered. At zero drift and 20 mm noise, 8,117/9,792 empty floors triggered. Validate angle stability, noise, false alarms and missed objects physically before selecting a sensor.

## Use the research lab in Korea

Keep the robot budget for physical validation. The M2 completed 921,600 additional pairs in 70.0 wall seconds using four CPU processes, including compilation and reference checks. The local Docker lab used software rendering (llvmpipe). [Gazebo's headless rendering guide](https://gazebosim.org/api/sim/8/headless_rendering.html) describes using a GPU for rendering sensors. An accelerator would need a compatible renderer and a separate benchmark to demonstrate any full-mission speedup.

1. If the lab approves outside code and synthetic result export, share only [ARIC-Lab-Korea.zip](../ARIC-Lab-Korea.zip). It contains the worker, source, reference counts and [English and Korean instructions](../lab/gpu/README.md). No hospital files, accounts or connection to the Mac are needed.
2. On an allocated Linux NVIDIA node with CUDA and Python 3.10+, extract the archive, enter the ARIC-Lab directory and run `python3 team.py gpu`. A reference check compares 900 aggregate rows and the GPU also checks individual classifications against CPU samples. The CUDA build awaits an actual lab run. If parity fails, keep the error and investigate before merging.
3. The requested job adds 7,372,800 synthetic pairs, replicates 17–144. It runs only the ray model. The full ROS, Nav2 and Gazebo system remains local. Request only `scan-17-128.zip` upon success. If CUDA is unavailable the lab instructions include a CPU fallback.
4. Once the returned file is in Downloads, run the following from the project folder. The merge checks the source and reference version, seed, file integrity, grid, totals, gaps and overlaps. A complete combined study has 8,352,000 pairs across 900 rows. Select combined.csv in the resulting page. It already contains the local C++ data.

```sh
python3 lab/gpu/team.py merge reports/scan-*.zip ~/Downloads/scan-17-128.zip --out combined.csv
python3 lab/test/results.py reports/measured --scans combined.csv --html combined.html
open combined.html
```

To regenerate the local CPU study independently on a Mac or Linux host with a C++17 compiler, use `python3 lab/gpu/team.py cpu --first 0 --count 17 --out local.zip` and `python3 lab/gpu/team.py merge local.zip --out local.csv`. The same replicate numbers must occur only once in a merge.

## Compare against a physical prototype

Copy [the empty template](../reports/physical-template.csv) to my-bench.csv. Enter one row per completed, supervised bench run with the same route ID, mode, receipt time in seconds, full dispatch-to-return time in seconds, measured planar travel in metres and final dock offset in metres. Keep personal and hospital identifiers out of the file. Preserve failure and refusal logs separately. The comparison uses completed runs only.

```sh
python3 lab/test/compare.py reports/measured my-bench.csv --out differences.csv
```

The signed difference is physical minus the corresponding simulation median. Keep the payload, battery condition, floor surface, dimensions and timing protocol consistent. Check wheel slip, worst lateral excursion, stop distance, small-cable misses and empty-floor alarms on a controlled test fixture. Record real elevator timing and interlocks separately when the interface is available. Calibrate on one dataset, then evaluate on held-out trials. More simulations reduce sampling uncertainty within a model. Physical validation remains open.
