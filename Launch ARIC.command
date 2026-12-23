#!/bin/bash
set -e
cd "$(dirname "$0")"
if ! docker info >/dev/null 2>&1; then
    open -g -a Docker
    for ((i=0;i<90;i++)); do
        if docker info >/dev/null 2>&1; then break; fi
        sleep 1
    done
fi
bash lab/run.sh start
open http://127.0.0.1:8770/
