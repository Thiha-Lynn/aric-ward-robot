# ARIC · Revision C purchasing plan

**Recommendation** — start with the [฿24,363 bench plan](../ARIC-Hardware.html). It leaves ฿637 under ฿25,000 with a 15% reserve included. First confirm that lab computing and two suitable low sensors can be borrowed. Use existing test gear and a display. Obtain prices for the mechanical drive and power package before committing to electronics. No order has been placed.

[Edit the prices offline](../ARIC-Hardware.html) · [Line items, evidence and all four scenarios](../reports/revC-parts.csv) · [Simulation results](REVISION-C.md)

| Scenario | New parts | Reserve | Total | Dependencies |
| --- | ---: | ---: | ---: | --- |
| Controlled bench | ฿21,185 | ฿3,178 | **฿24,363** | Lab computer, low and down scanners on loan |
| Pi lab | ฿26,077 | ฿3,912 | **฿29,989** | Buys Pi, cooler and card. Both front scanners on loan. Only ฿11 spare against ฿30,000 |
| Three X2 experiment | ฿26,975 | ฿2,698 | **฿29,673** | Existing computer and 10% reserve. For scan-rate comparisons only |
| All priced candidates | ฿31,867 | ฿4,781 | **฿36,648** | 15% reserve. A sensor that meets the simulated performance may cost more |

The university workshop, operator display and test instrumentation are assumed available. A borrowed item has zero **incremental** purchase cost. None of the totals include certified safeguarding, clinical qualification, cold-chain hardware, labor, lift fees, production installation, autonomy outside the fixture or auto charging. Use the reserve for taxes, shipping, missing connectors and quote changes. If a required protection cannot be funded, keep the platform unpowered. No all-new, fully equivalent robot under ฿30,000 has been verified.

## Price evidence and engineering limits

Review date 22 December 2026. Thai listings are price references. Several were retrieved from indexed results. Verify stock, revision, delivered cost and warranty. The calculator identifies each unquoted allowance. The ฿24,363 option includes ฿8,491 in listing-based prices and ฿12,694 in targets before reserve.

| Part | Price basis | Check before ordering |
| --- | --- | --- |
| Two brushed geared motors | [Acme Device MY1016Z 24 V 75 rpm](https://www.acmedevice.com/product/14560/wheelchair-brushed-dc-motor-รุ่น-my1016z-250w24v-24vdc-13-4a-250w-75r-min) at ฿1,200 each | Surplus lead only. Verify a matched pair, actual shaft torque at low speed, condition and braking provision. A similarly named 300 rpm version would change the reduction. |
| Two-channel controller | [Cytron MDDS30](https://th.cytron.io/p-30amp-7v-35v-smartdrive-dc-motor-driver-2-channels) ฿2,990 | [Manufacturer specifications](https://www.cytron.io/p-30amp-7v-35v-smartdrive-dc-motor-driver-2-channels). Check stall, transients, pack absorption, thermal performance and an independent means to inhibit motion. The nameplate current alone cannot establish compatibility. |
| Motion monitoring | [Pico 2](https://th.cytron.io/c-robot-chassis/p-raspberry-pi-pico-2) ฿206 plus ฿794 target for the encoders and interfaces | Validate measured speed, loss of updates and fault latching. The microcontroller and software stop are general-purpose components. |
| Navigation and low scan candidates | [YDLIDAR X2](https://www.arduitronics.com/product/4403/ydlidar-x2-lidar-360-degree-laser-range-scanner-8m-supports-ros) ฿2,895 per kit | [X2 data sheet](https://www.ydlidar.com/static/upload/file/20260615/1781510218292159.pdf) gives 5–8 Hz and typical 0.72° angular resolution at 6 Hz. The simulated downward fan runs at 20 Hz. The sheet's typical 2 cm systematic error up to 1 m and 3.5% relative error beyond 1 m through 6 m are material at the required scale. Do not rely on an X2 for small cable protection. Verify roof pole detection independently too. |
| Onboard computer | [Pi 5 4 GB](https://th.cytron.io/c-hat-for-rpi-5/p-raspberry-pi-5-with-4gb-ram) ฿4,202, [cooler](https://th.cytron.io/p-black-active-cooler-for-raspberry-pi-5) ฿230 and [32 GB card](https://th.cytron.io/p-32gb-micro-sd-card-with-noobs-for-rpi) ฿460 | [Pi specifications](https://www.raspberrypi.com/products/raspberry-pi-5/). Validate regulated power, USB load, sustained cooling, costmap latency and memory use. Keep Gazebo on a workstation. A Pi has not been benchmarked. |

## What to fabricate and measure

1. **Drive fixture** — target 220 mm nominal diameter, 48 mm wheel width and 24 tread blocks. The model uses a 204 mm core with 20 × 46 × 10 mm blocks protruding 8 mm. The rectangular corners extend slightly beyond 110 mm radius. Use a retained, cleanable tire design. The simulation does not validate tread attachment, wear or suitability for ward floors. Keep the modeled 398 mm track and 280 mm wheelbase for the first comparison. At 446 mm outer width, a 450 mm body offers almost no outboard clearance for guards. Verify inboard transmission fit and revise the full footprint before manufacture.
2. **Transmission** — compare a guarded 1:1 front-to-rear link per side and one geared motor per side. At a 110 mm radius, 0.20 and 0.54 m/s imply about 17.4 and 46.9 wheel rpm. At the modeled 12 N·m cap per side the ideal wheel mechanical demand at 0.54 m/s is about 59 W per side. This does not establish that a particular motor can supply the torque at crawl speed. Measure shaft speed, current, torque, losses, chain tension and temperature. Check an actual assembly for binding and safe manual recovery.
3. **Power and stopping** — obtain a matched commercial traction battery and charger quote, including allowable discharge, charging and regeneration. The ฿3,200 set and ฿2,700 protected electrical allowance are unverified targets. Have a qualified engineer review isolation, power loss, brake behavior, protective devices, charging interlock and restart inhibition. Measure peak and sustained draw before choosing capacity. Runtime remains unknown.
4. **Perception** — borrow a calibrated, high-rate line scanner for the downward channel. Compare raw returns on real 6, 8 and 10 mm leads, dark and shiny finishes, junctions, turns, worn tires, uneven flooring and bed legs. Establish a clean-floor reference while stationary with the route clear. Measure drift under load. Avoid cables on the route even if the fixture passes.
5. **Acceptance** — first use restrained test stands and a separate vertical strip in an isolated lab with dummy cargo. Weigh the complete cart, inspect clearances at full steering and verify that the box, steering, stop chain and power-loss recovery meet the reviewed requirements. No modifications to a hospital lift or public corridor are part of this design.
