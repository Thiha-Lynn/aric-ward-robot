#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
echo "This runs local simulated deliveries. Keep the console idle until the run finishes."
echo "Routes 0 Pharmacy–Ward A, 1 OPD–Lab, 2 Store–Nurses, 3 Ward B–Lab, 4 Pharmacy–OPD, 5 Nurses–Treatment"
read -r -p "Route number [4] or all: " route
read -r -p "Repeat count [3]: " repeats
route=${route:-4}
repeats=${repeats:-3}
case "$route" in
  all) routes=(0 1 2 3 4 5);;
  [0-5]) routes=("$route");;
  *) echo "Use a route from 0 to 5 or all."; exit 2;;
esac
if ! [[ "$repeats" =~ ^[1-9][0-9]{0,2}$ ]]; then echo "Use a count from 1 to 999."; exit 2; fi
if ! docker info >/dev/null 2>&1; then
    open -g -a Docker
    for ((i=0;i<90;i++)); do
        if docker info >/dev/null 2>&1; then break; fi
        sleep 1
    done
fi
bash lab/run.sh start
log=$(mktemp)
result=0
caffeinate -i python3 -u lab/test/batch.py --routes "${routes[@]}" --repeat "$repeats" | tee "$log" || result=$?
folder=$(sed -n 's/^Evidence //p' "$log" | head -1)
if [[ -n "$folder" && -s "$folder/summary.csv" ]]; then
    python3 lab/test/results.py "$folder"
    open "$folder/results.html"
fi
exit "$result"
