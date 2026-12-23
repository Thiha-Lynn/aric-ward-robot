# ARIC · Independent lab worker

**연구실 실행 안내** — 연구실에서 외부 코드 실행과 GPU 사용을 허가한 경우에만 진행하세요. 이 작업은 합성 데이터로 케이블 감지 모델을 시험합니다. 병원 자료, 로그인 정보, 로봇 연결은 필요 없습니다. 연구실의 GPU 할당 절차를 따르고 아래 명령은 할당받은 계산 노드에서 실행하세요. 완료되면 `scan-17-128.zip` 파일만 보내 주세요. 오류가 발생하면 결과 대신 오류 내용을 알려 주세요. 계정이나 접속 정보는 공유하지 마세요.

This small worker runs an analytical cable and blank-floor comparison. It contains only source, instructions and synthetic reference counts. No network, Docker, ROS, elevated privileges or data upload is required. Use it only where the lab permits external code and exporting synthetic results. Inspect the code before executing it. The host-side C++ path was exercised on Apple silicon. The NVIDIA build has not been tested on the author's machine.

## Assigned job

Use a Linux node with one allocated NVIDIA GPU, Python 3.10+, a host C++17 compiler supported by CUDA and an installed CUDA toolkit whose nvcc accepts `-arch=native`. Use the lab's approved environment and scheduler. Run inside the extracted directory on the allocated node with one GPU visible. If the lab restricts executable temporary files, set TMPDIR to an approved executable scratch directory.

```sh
python3 team.py gpu
```

The worker compiles a temporary binary and runs the local reference first. It requires identical counts on all 900 rows and compares two phases per row against the same CPU code. If the check fails, stop and report the error. A CPU and GPU can differ near a floating-point threshold. Do not silently accept a mismatch.

The default job runs replicates 17 through 144, seed 417, across 900 cases and 64 sampling positions each. That gives 7,372,800 matched cable and blank pairs plus separate validation tests. Return **only scan-17-128.zip** after a successful run. The ZIP contains only job settings, elapsed processing time, version and integrity identifiers, and aggregate synthetic counts. Device information is printed locally. The output directory must be writable. Existing results are never overwritten.

## CPU alternative

If CUDA is unavailable or incompatible, a Mac or Linux computer with a C++17 compiler and Python 3.10+ can do exactly the assigned job. Use this instead of the GPU job, never merge both.

```sh
python3 team.py cpu --first 17 --count 128
```

The short CPU command without flags repeats the coordinator's replicate 0. It is useful for checking installation. Additional independent work should start at replicate 145 or higher, with contiguous ranges agreed in advance. One replicate is 57,600 pairs. No scheduler job is submitted automatically.

## Model boundaries

The two members of a pair have identical Gaussian range perturbations. Compare detection on a cable against the empty-floor control. The four mutually exclusive counts are cable only, neither, both and blank only. This benchmark uses the Revision C three-ray rule, 6° nominal pitch, 115 mm mounting height and 3 mm residual threshold. It models tilt drift after calibration, fixed sampling phases, ideal cylinders and a plane. It omits material reflectance, occlusion, floor seams, vehicle pitch dynamics and real device timing. The CPU and CUDA implementation uses a separate noise generator from the Python study. Compare like-for-like seeds and programs only.
