# ARIC • One Round

**Windows render desk** · 8 minutes · 24 fps · 11,520 frames · 32 chapters · 1920 × 1080 · Blender Cycles

[Review the narrated storyboard](https://github.com/Thiha-Lynn/aric-ward-robot/releases/download/film-v1.0.0/ARIC-Storyboard.mp4) · [Animated preview](../ARIC-Preview.mp4) · [Blender scene](ARIC-Film.blend) · [Voice and effects](audio/One-Round.m4a)

The storyboard uses one rendered still per chapter with the finished timing, sound and captions. The production scene contains animated cameras, wheel motion, an exploded assembly, LiDAR illustrations, a circuit diagram with moving pulses, and navigation based on a recorded simulation. Every shot is 360 frames. The hospital is a modeled test environment with architectural lighting and simplified equipment. People from the browser demo are omitted. The elevator remains a mock service. Electronics illustrate functions and do not define a fabrication design.

## Windows and RTX 5090

Install [Git for Windows](https://git-scm.com/downloads/win), [Blender 5.2 LTS](https://www.blender.org/download/), [Python 3.10 or newer](https://www.python.org/downloads/windows/) and a build of [FFmpeg with FFprobe and libx264](https://ffmpeg.org/download.html). Use a current NVIDIA driver compatible with the installed card and [Cycles OptiX](https://docs.blender.org/manual/en/5.0/render/cycles/gpu_rendering.html). No Python packages or separate CUDA toolkit are needed by the film scripts. The earlier cable research worker is independent.

Open PowerShell in a short, writable local path. A Git clone stays connected to future changes.

~~~powershell
git clone --depth 1 https://github.com/Thiha-Lynn/aric-ward-robot.git ARIC
cd ARIC
git rev-parse --short HEAD
.\cinema\Render.cmd
~~~

1. Choose **1** to check dependencies. The launcher detects a conventional installation under Program Files. For custom installs set ARIC_BLENDER, ARIC_FFMPEG and ARIC_FFPROBE to the full paths of their executables, then launch from that terminal.
2. Reopen and choose **2** to test eight production frames. Check the enabled device line for the RTX 5090. Check image quality, estimated disk space and seconds per frame. The estimate includes startup and depends on the shots. Leave room for all frames, temporary files and the MP4. OptiX must be detected. If it is unavailable the worker stops. Diagnose the driver or test CUDA explicitly.
3. Choose **3** for the whole film. Keep Windows awake. The job renders PNGs and automatically assembles the H.264 MP4 with embedded AAC audio, selectable English subtitles and 32 markers. Use the printed folder under render-output. **ARIC-One-Round.mp4** is the deliverable. Opening the blend alone gives silent animation. The encoder adds the soundtrack.
4. To interrupt, stop the process and wait for Blender to exit. Start option 3 again with the same settings. Completed PNGs are reused. The launcher checks dimensions, PNG chunks and checksums, isolates damaged frames and requires every frame before assembling. The final video is validated before its filename is published. Move a previous MP4 aside before re-encoding after changing audio or captions. Do not run overlapping jobs into one directory.

For PowerShell or a lab scheduler, run individual commands from the repository root. On Linux or macOS substitute python3 for py -3.

~~~powershell
py -3 cinema/render.py check
py -3 cinema/render.py test --device OPTIX
py -3 cinema/render.py full --device OPTIX
~~~

To benchmark different settings, repeat the same settings for both test and full. For example use --width 3840 --samples 96. Production defaults are 1920 pixels wide and 48 samples with denoising. Explicit backends are OPTIX, CUDA, METAL and CPU. Only OptiX is selected by default. Test the actual machine before estimating completion time.

## Keep both workspaces current

- **Author** · Change files on the Mac. Review git status and git diff. Stage only the intended files, commit, then push main. For a new public film revision, update the corresponding plan, blend, voice and captions together. Keep private materials outside the repository.
- **Render operator** · Stop the worker and close Blender before updating. Double-click Update.cmd or run python3 cinema/sync.py. This fetches the public main branch and only fast-forwards a clean checkout. Modified files, a different branch or diverged history stop the update. An ordinary git pull --ff-only also works. Nothing updates in the middle of a render.
- **Version check** · Compare git rev-parse HEAD on all machines. Keep the same commit through final assembly. The release tag film-v1.0.0 identifies the first render handoff. A shallow clone may need git fetch --tags. For reproducibility use git switch --detach film-v1.0.0, then git switch main to resume updates.
- **Return** · Send the final MP4 and the commit ID to the author through a mutually approved file service. Public read access is sufficient to fetch. A second contributor can use a fork and pull request. Credentials, Git write access, Windows remote control and automatic uploads are unnecessary.
- **Offline ZIP** · Extract it to a writable folder. Render.cmd works there but Update.cmd requires a Git clone. Use the public repository for normal collaboration.

## Optional second GPU at a research lab

Only run with lab authorization. Use a separate checkout on an allocated compute node. Avoid login nodes. A single RTX 5090 is the simpler arrangement when transferring PNGs is expensive. The two computers can divide the work by assigning distinct chapter ranges. This does not pool GPU memory.

~~~text
Windows: py -3 cinema/render.py render --chapters 1 16
Lab:     python3 cinema/render.py render --chapters 17 32 --device OPTIX
Windows: py -3 cinema/render.py assemble
~~~

Copy frames 05761.png through 11520.png from the lab into the same printed job folder on Windows before assembling. Keep unmodified filenames, the same scene, Blender patch, width and sample count. Check representative frames around the join. GPU and driver differences can affect pixels. Never merge images from different revisions. The first 16 chapters end at frame 05760. The renderer uses a job folder keyed to the blend, worker and quality settings. **Option 4** verifies the set and assembles without rendering. Run full instead to fill gaps locally.

## Editing and verification

The baked blend is self-contained. To regenerate it from project sources, work in a separate checkout to preserve manual edits. Rebuilding the scene replaces the baked file. It uses Node only for the shot plan.

~~~sh
node cinema/plan.cjs
python3 cinema/titles.py
blender -b ARIC-Assembly.blend --python-exit-code 1 -P cinema/direct.py
python3 cinema/test_render.py
python3 cinema/render.py proof --device CPU
python3 cinema/render.py review
~~~

The proof uses 32 low-resolution frames. Review encodes those stills with the eight-minute mix. The four original narration sessions, corrective edits and effects were generated with Sound. The published mix includes the corrected narration and effects, without private voice data. Changing the script requires an updated mix. The reference footage is from the project's own synthetic delivery trial.

![One rendered frame per chapter](Storyboard.jpg)
