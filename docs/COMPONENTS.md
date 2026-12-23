# ARIC component guide

The Revision C geometry combines modeled dimensions with illustrative packaging. Electronics represent functions. Optional devices are outside the Pi estimate. See [the hardware plan](HARDWARE-C.md) and [the studio guide](STUDIO.md).

## Body

### Service enclosure

534 × 390 mm footprint

The washable outer panels shield the cargo and electronics. Remove the side skins to reach the frame and looms. Corner radii and panel joints are illustrative.

**Connections** · Frame · Cargo tray

### Lift-off lid

Top service access

Carries the roof sensor and the emergency button. The visual lift shows the service clearance concept. A physical lid needs cable strain relief.

**Connections** · Interlock · Roof scanner

### Status bar

Signal concept

Shows progress and attention states. Text on the interface repeats the meaning of each colour.

**Connections** · Pico 2 · HMI

### Aluminium frame

600 mm base length

Carries the motor mounts and keeps the removable battery low. The rails define the service envelope. Validate loads and tip stability before machining.

**Connections** · Body · Axles · Battery

## Drive

### Starboard rear wheel

Ø 220 mm · 24 treads

The 204 mm core carries 24 transverse blocks. The linked pair climbed a rigid 20 mm strip in the model. Real tire deformation and elevator gaps need separate testing.

**Connections** · Hub · Side drive

### Starboard front wheel

Ø 220 mm · 24 treads

The 204 mm core carries 24 transverse blocks. The linked pair climbed a rigid 20 mm strip in the model. Real tire deformation and elevator gaps need separate testing.

**Connections** · Hub · Side drive

### Starboard transmission

1:1 chain · 280 mm wheelbase

Equal sprockets connect both wheels on one side. The motor drives the rear shaft. Guards, bearings and chain tension need physical fit checks.

**Connections** · Motor · Two hubs

### Starboard gearmotor

MY1016Z candidate · 24 V · 75 rpm

The gearbox trades speed for torque. The simulation limits each linked side to 12 N·m. Confirm the candidate shaft, braking behaviour and current under load.

**Connections** · MDDS30 · Encoder · Sprocket

### Starboard encoder

Shaft feedback

Pulses estimate shaft speed and travel. Disagreement between sides can indicate a stall. Wheel slip can still produce misleading odometry.

**Connections** · Gearmotor → Pico 2

### Port rear wheel

Ø 220 mm · 24 treads

The 204 mm core carries 24 transverse blocks. The linked pair climbed a rigid 20 mm strip in the model. Real tire deformation and elevator gaps need separate testing.

**Connections** · Hub · Side drive

### Port front wheel

Ø 220 mm · 24 treads

The 204 mm core carries 24 transverse blocks. The linked pair climbed a rigid 20 mm strip in the model. Real tire deformation and elevator gaps need separate testing.

**Connections** · Hub · Side drive

### Port transmission

1:1 chain · 280 mm wheelbase

Equal sprockets connect both wheels on one side. The motor drives the rear shaft. Guards, bearings and chain tension need physical fit checks.

**Connections** · Motor · Two hubs

### Port gearmotor

MY1016Z candidate · 24 V · 75 rpm

The gearbox trades speed for torque. The simulation limits each linked side to 12 N·m. Confirm the candidate shaft, braking behaviour and current under load.

**Connections** · MDDS30 · Encoder · Sprocket

### Port encoder

Shaft feedback

Pulses estimate shaft speed and travel. Disagreement between sides can indicate a stall. Wheel slip can still produce misleading odometry.

**Connections** · Gearmotor → Pico 2

### Dual motor driver

Cytron MDDS30 candidate

Two power stages regulate the left and right motors. Verify inrush, thermal performance and energy returned to the supply while braking.

**Connections** · Protected bus → L / R motors

## Power

### Traction battery

24 V nominal · chemistry TBD

Provides traction power. The pack, charger and motor controller must be checked together for current limits and regenerative braking.

**Connections** · Battery monitor → Distribution

### Charging contacts

Dock interface concept

Two spring contacts illustrate alignment at the dock. A charging handshake and independent electrical protection still need engineering.

**Connections** · Dock PCB · Battery monitor

### Emergency stop

Independent inhibit concept

The mushroom button requests a stop through an independent path. A supervised reset and a separate restart are required. This interactive example only changes the display.

**Connections** · Safety interface · Traction enable

### Power distribution

PCB 01 · rail conversion

Illustrates protected branches for traction, compute and auxiliary loads. Conversion losses, fusing and conductor sizes require the actual load measurements.

**Connections** · Battery → Driver + regulated loads

### Dock interface

PCB 06 · charging concept

Illustrates monitoring alignment, contact state and charge status. The dock and battery need a verified matched charging solution.

**Connections** · Dock contacts ↔ Battery monitor

### Motion inhibit

PCB 07 · independent path

Represents isolation and brake requests independently of the navigation computer. No safety rating or electrical validation is implied.

**Connections** · Stop + bumper → Driver inhibit

### Battery monitor

BMS · matched pack

Represents cell supervision, pack temperature and fault reporting. Specify the actual BMS with the battery supplier.

**Connections** · Battery → Power distribution

## Control

### Raspberry Pi 5

4 GB · ROS 2 host

Runs the mission manager and navigation stack. Nav2 turns a destination into velocity requests. Test CPU load and cooling on a real Pi.

**Connections** · Scans → Nav2 → Pico 2

### Pico 2 controller

Encoder interface · command timeout

Reads shaft pulses, checks command freshness and coordinates the driver. A microcontroller watchdog does not replace independent motion isolation.

**Connections** · Pi 5 ↔ Encoders → Driver

### Display and audio

PCB 05 · HMI concept

Routes display status and optional audio notifications. Use accessible, redundant cues for staff. The HMI is outside the motion safety path.

**Connections** · Pi 5 → Staff display

### Active cooler

Pi thermal management

Airflow removes heat from the host. Check clearance, blocked vents and throttling during long missions.

**Connections** · Pi 5 · Fan header

### microSD card

32 GB · storage

Stores software, maps and logs. Archive data before replacing the operating system image.

**Connections** · Pi 5 · Storage

## Sensing

### Contact bumper

Perimeter switches

A physical touch requests a stop when perception misses an obstacle. It cannot prevent the initial contact. The switches are lab candidates.

**Connections** · Safety input · Motion inhibit

### Roof LiDAR

360° · X2 candidate

A horizontal scan measures ranges for mapping and localization. Objects below the scan plane require other sensors. The displayed rays illustrate coverage.

**Connections** · USB → ROS 2 → Nav2

### Low scanner

120 mm horizontal plane

The horizontal fan checks low obstacles. Comparing it with the tilted scan helps separate walls from floor objects. Both front devices are on loan in the Pi plan.

**Connections** · Sensor hub → Floor classifier

### Floor scanner

115 mm · 6° pitch · 20 Hz model

Three adjacent returns support a cable alert. With +0.2° drift every matching blank in the 10 mm, 4 mm noise study triggered too. The 20 Hz model requires a suitable borrowed sensor.

**Connections** · Sensor hub → Floor classifier

### Sensor interface

PCB 03 · signal collection

The roof, low and down scans have different fields of view. Preserve frame IDs and timestamps before comparing the measurements.

**Connections** · Scanner streams → Pi 5

## Delivery

### Removable cargo tray

0–5 kg modeled payload

Restraints hold a removable dummy load near the centre. Weigh the actual cargo and validate restraint strength and cleaning compatibility.

**Connections** · Latch · Lid switches

### Latch and lid switches

Closed + locked feedback

The executive checks custody at pickup and receipt. A closed lid and an engaged latch require distinct feedback. The sender and receiver are simulated.

**Connections** · Cargo PCB → Mission manager

### Staff display

Rear interface · existing display

Shows the selected mission, handoff status and alerts. Staff authentication is simulated. The concept keeps patient information off the public display.

**Connections** · Pi 5 · Mission manager

### Cargo controller

PCB 04 · lock monitoring

Reads the lid and latch independently and reports their state. A failed verification keeps the handoff pending.

**Connections** · Latch ↔ Mission manager

## Options

### Inertial sensor

Optional · outside base estimate

Orientation and acceleration can complement wheel odometry. Validate mounting and time synchronization.

**Connections** · Proposed interface

### Depth camera

Optional · outside base estimate

A point cloud could help detect overhangs missed by planar scans. Evaluate privacy and lighting.

**Connections** · Proposed interface

### Wireless antenna

Optional · outside base estimate

Connects the mission service to an approved network. The elevator is currently a local mock.

**Connections** · Proposed interface

### Speaker and microphone

Optional · outside base estimate

Would provide spoken status and assistance requests. Audio capture is outside the simulation.

**Connections** · Proposed interface

### NFC reader

Optional · outside base estimate

Could check staff credentials at handoff. The demo does not authenticate real users.

**Connections** · Proposed interface

### Load cell

Optional · outside base estimate

Could check a change in cargo weight after pickup or delivery.

**Connections** · Proposed interface

### Temperature probe

Optional · outside base estimate

Could record tray conditions. The enclosure has no verified cold chain capability.

**Connections** · Proposed interface

### Proximity pair

Optional · outside base estimate

Short-range sensors could cover gaps near the bumper.

**Connections** · Proposed interface

### QR imager

Optional · outside base estimate

An optical code could reference a delivery without displaying patient information.

**Connections** · Proposed interface

### Docking optics

Optional · outside base estimate

Close-range markers could refine the final approach to the charging contacts.

**Connections** · Proposed interface

## Film transcript

**0:00 · The morning round**

A delivery begins at the charging station. Across two floors, the pharmacy and Ward A share a single elevator.

**0:15 · A trip across the hospital**

This journey follows recorded Gazebo positions. Staff and furnishings illustrate the setting. The robot’s route comes from the simulation.

**0:30 · Meet ARIC**

Four treaded wheels carry a removable tray, with the battery low in the frame and a horizontal laser scanner above the lid.

**0:45 · A controlled handoff**

The rear display gives staff a destination and a custody state. Release depends on a verified receiver. Identities in this demonstration are simulated.

**1:00 · Inside the enclosure**

Separate the top, service panels and drive assemblies. The load sits between the rails. Keeping it near the centre limits the shift in balance.

**1:15 · Paired traction**

A geared motor on each side drives two linked wheels. Matching sprockets keep the front and rear shafts turning together.

**1:30 · Where the tire meets the floor**

Twenty-four tread blocks surround a 204 millimetre core. The outer diameter reaches 220 millimetres. Grip depends on the real floor and the load.

**1:45 · From pack to payload**

Follow the red power branch from battery monitoring to distribution. The green and blue paths represent low voltage supplies and data. These are conceptual connections.

**2:00 · Reading motion**

An encoder reports shaft motion. The Pico controller checks for stale commands. Shaft motion alone cannot reveal how far a slipping tire has travelled.

**2:15 · Left and right**

Two motor channels control the two sides. A turn depends on the speed difference. Real currents, braking energy and cooling still need measurements.

**2:30 · Navigation compute**

The proposed Raspberry Pi hosts the mission software. A navigation planner chooses a path and the local controller updates the velocity request as observations arrive.

**2:45 · Three scan planes**

The roof scanner sees horizontal distances. Low objects can disappear under that plane. A front pair compares a level fan with a tilted one.

**3:00 · A fraction of a degree**

The floor model tilts six degrees at a height of 115 millimetres. A shift of just two tenths of a degree caused false alarms in every matched blank of one study.

**3:15 · From measurements to motion**

Sensor frames and timestamps must agree. The executive waits for fresh scans after each simulated change of floors, before allowing the next navigation goal.

**3:30 · Collect at pharmacy**

Watch the first leg at the pharmacy. The payload is loaded and the demo sender seals the tray before the next leg begins.

**3:45 · A locked journey**

The latch and lid each need feedback. A closed lid can still be unlocked. The mission checks custody during movement.

**4:00 · Across the concourse**

The recorded robot heads to the lift lobby. The turquoise line shows sampled travel on this floor. It does not predict the movement of the people shown here.

**4:15 · Reserve lift A**

The robot approaches the waiting point. A local mock service accepts the reservation. The hospital provider has yet to supply the real interface.

**4:30 · Cross the sill**

The door is held while the robot enters. The simulation checks the reservation and floor state. An unknown high sill blocks the normal protocol.

**4:45 · Verify the landing**

The mock ride changes floors by relocating the simulated robot. The executive waits for the correct landing and fresh measurements before motion resumes.

**5:00 · Exit on level two**

After leaving the cabin, the robot releases the lift. The fixed navigation grid covers both floor maps so a transfer stays inside the grid.

**5:15 · A strip is not a gap**

All twelve hundred paired-speed wheel simulations passed a rigid twenty millimetre strip. The largest sideways excursion was nearly fourteen centimetres. Physical door clearance remains open.

**5:30 · Test the empty floor**

At twenty hertz, calibrated ten millimetre cable cases performed well under low noise. The matched blank floor reveals how easily increased noise can trigger the same alert.

**5:45 · An independent stop**

A contact edge and an emergency button need a separate motion inhibit. The diagram demonstrates the intended logic. Real stopping distance needs supervised testing.

**6:00 · Protect the handoff**

A delivery requires a verified receiver. Losing communication or arriving at the wrong floor must keep the cargo secured.

**6:15 · Ward A**

On level two the robot arrives at Ward A. The recorded receiver confirmation came just over three minutes after dispatch.

**6:30 · The way back**

The return leg uses the same lift. The event record includes a second reservation and another verified landing.

**6:45 · Return to base**

The last leg ends at the dock goal. Reaching the navigation tolerance does not prove the charger contacts have engaged.

**7:00 · Charge alignment**

Before charging, the proposed interface must check alignment and pack compatibility. The recorded cross-floor trip stopped about thirteen centimetres from its goal.

**7:15 · The service interval**

The removable tray, side panels and separate electronics make it easier to inspect individual assemblies. Final service clearances require a physical fit check.

**7:30 · One complete round**

From pickup to receipt and back to base, this simulated mission travelled almost 124 metres in just under six minutes.

**7:45 · ARIC • Ward robot**

The next step is a supervised comparison with the physical prototype. The goal is simple. Give hospital staff more time with patients.
