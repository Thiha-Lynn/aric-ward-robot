"""Audit archived trials offline. --run drives a fresh simulated robot per case."""
import argparse
import csv
import datetime
import json
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
SITE = json.loads((ROOT / "lab/scene.json").read_text())
CASES = ["ros-ipd", "ros-opd", "ros-route-2", "ros-route-3", "ros-route-4", "ros-route-5"]


def check_delivery(index, data):
    assert data["backend"] == "Nav2 · Gazebo"
    assert data["index"] == index and data["phase"] == "complete"
    assert data["locked"] and not data["loaded"] and data["floor"] == 1
    assert not (data["stop"] or data["hold"] or data["alert"])
    assert math.hypot(data["x"]-4, data["y"]-15) < .24
    assert 0 < data["receipt"] < data["elapsed"] and data["total"] > 0
    assert data["speed"] < .02
    stages = [msg for t, msg in data["events"]]
    times = [t for t, msg in data["events"]]
    assert times == sorted(times)
    custody = ["At pickup", "Sealed · demo sender", "At receiver · locked",
               "Verified · demo receiver", "To dock", "Returned to dock"]
    assert all(stages.count(msg) == 1 for msg in custody)
    assert [msg for msg in stages if msg in custody] == custody
    assert abs(times[stages.index(custody[3])] - data["receipt"]) < .011
    floors = [1, *(SITE["stops"][stop][0] for stop in SITE["jobs"][index]), 1]
    transfers = sum(a != b for a, b in zip(floors, floors[1:]))
    assert transfers == data["transfers"]
    assert data["plans"] >= 3 + 3 * transfers
    cycle = ["Reserved lift A", "Door held · entering", "Boarded · awaiting verified landing",
             "Gazebo landing confirmed", "Clear of sill · trip released"]
    assert [msg for msg in stages if msg in cycle] == cycle * transfers
    if index in (1, 3):
        assert len(data["samples"]) > 1
        assert all(2 <= temp <= 8 for t, temp in data["samples"])
    else:
        assert not data["samples"]
    return [index, *SITE["jobs"][index], round(data["receipt"], 2), round(data["elapsed"], 2),
            round(data["total"], 2), data["plans"], transfers, len(data["samples"])]


def audit(folder):
    rows = []
    for i, name in enumerate(CASES):
        rows.append(check_delivery(i, json.loads((folder / (name + ".json")).read_text())))
    rejected = json.loads((folder / "ros-wrong-floor.json").read_text())
    assert rejected["alert"] == "wrong floor" and rejected["speed"] < .01
    assert rejected["floor"] == 1 and rejected["loaded"] and rejected["locked"]
    assert rejected["transfers"] == 0 and rejected["receipt"] is None
    output = csv.writer(sys.stdout)
    output.writerow(["route", "from", "to", "receipt_s", "dock_s", "meters", "paths", "transfers", "temperature_samples"])
    output.writerows(rows)
    print("Checked six delivery logs and one rejected landing.", file=sys.stderr)


def run_all():
    folder = ROOT / "trials" / datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    folder.mkdir(parents=True)
    print("Writing trial logs to", folder, file=sys.stderr)
    for i, name in enumerate(CASES + ["ros-wrong-floor"]):
        print("Starting", name, file=sys.stderr, flush=True)
        args = [str(i)] if i < len(CASES) else ["0", "--negative", "wrong"]
        if i == 0:
            args.append("--stop")
        with (folder / (name + ".log")).open("w") as log:
            try:
                for cmd in (["bash", "lab/run.sh", "restart"],
                            [sys.executable, "lab/test/integration.py", *args, "--out", str(folder / (name + ".json"))]):
                    subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
            except subprocess.CalledProcessError:
                for what in ("logs", "failure"):
                    subprocess.run(["bash", "lab/run.sh", what], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
                raise
    subprocess.run(["bash", "lab/run.sh", "restart"], cwd=ROOT, stdout=sys.stderr, check=True)
    return folder


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization to enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--run", action="store_true", help="Restart the simulation and run seven fresh cases")
    group.add_argument("--folder", type=Path, default=ROOT / "reports", help="Audit an existing set of JSON files")
    args = parser.parse_args()
    audit(run_all() if args.run else args.folder)
