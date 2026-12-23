# ARIC Ward 01 • 3D studio

[Launch the standalone studio](../ARIC-Studio.html) · [Watch the 36-second preview](../ARIC-Preview.mp4) · [Open the Blender scenes](../ARIC-Assembly.blend)

Open the HTML file in a WebGL 2 browser. All geometry, scripts and four simulation traces are embedded. No server, GPU cluster, account or robot connection is needed. The browser's optional speech service depends on the installed voices.

![Signal routes inside ARIC](../reports/studio-wiring.jpg)

## Explore the model

1. In **Robot**, drag to orbit, scroll or use the zoom buttons, and Shift-drag to pan. Use the house button to return to the default camera. The rotation button turns the view and Aa toggles labels.
2. Pick a label or choose one of 46 assemblies from the searchable list. A click on the model selects a part. Use **Isolate part** to see it on its own. Use **Clear** to return. On a phone scroll below the stage to see the index.
3. Choose **Exploded** and drag Spread to pull the assemblies apart. **Cutaway** removes the exterior and tray. **Drive** exposes the motor pairs and transmission. **Scans** illustrates the three fields of view. **Options** adds ten proposals outside the base estimate.
4. **Wiring** shows 26 illustrative paths on the robot. **Circuits** separates ten functional modules, showing 14 inter-board connections. Filter pulse colours by family. Red denotes battery power, green denotes regulated supply, blue denotes data, amber denotes motor control and violet denotes the independent stop path. Select a board for a close-up.
5. In Circuits press **Test stop**, **Rearm**, then **Restart**. This display exercise suppresses motor command and driver power pulses until restart. It cannot operate the simulator or any physical equipment.
6. In **Hospital**, play, pause or scrub the four recorded deliveries. Switch between the overview, follow camera and floors. The first trip runs from Pharmacy to Ward A and back. Jump to the boarding, landing and receipt events in the sidebar. The path shows the recorded route on the displayed floor. The replay interpolates between samples and changes floors at a recorded transition. Follow mode lowers walls. Staff and props are decorative.
7. Choose **Play film** for an eight-minute, 32-chapter walkthrough. Choose **Voice off** to turn on browser narration at 1× where available. Captions work at every speed. Use **Explore scene** to leave the film and inspect a subject. The separate 36-second MP4 is a silent, captioned preview.

## Evidence and interpretation

- [Component descriptions and transcript](COMPONENTS.md) · [Parts CSV](../reports/studio-components.csv) · [Connection CSV](../reports/studio-connections.csv)
- [Travel evidence](../ARIC-Results.html) · [Fresh trial instructions](MEASURE.md) · [Interactive lab demo](../ARIC-3D.html)
- [Design and test limits](REVISION-C.md) · [Procurement assumptions](HARDWARE-C.md)

The wheel model follows Revision C with 220 mm outer diameter, 24 tread blocks per wheel, 280 mm wheelbase and 398 mm track. The frame, box footprint, scanner positions and screen reference the simulation. Component placement, dimensions of electronics, optional accessories and service offsets are illustrative. The Pi estimate of ฿29,989 assumes two loaned front sensors. It does not price custom production boards.

Pulse paths represent functions between assemblies. Curves end at representative locations. Copper graphics, headers, chip packages and terminal blocks are illustrative. No routed netlist, component footprints, terminal voltages, PCB fabrication files, harness lengths, interference checks or safety approvals are provided. The hospital is the project test layout. A surveyed building model and a physical elevator interface remain outstanding.

## Edit and rebuild

The Blender project uses metric units. Scene 01 contains a 240-frame assembly animation at 24 fps. Frames 1 and 240 are assembled and frame 120 is exploded. Scenes 02 and 03 contain each hospital floor. Select the named empty in a part collection to edit the assembly transform and read its custom properties. Optional hardware collections are hidden by default. The browser handles scan fields, animated wiring, staff movement, the guided film and route playback.

From the project root use Python 3 and Node.js. The Three.js distribution and license are in lab/vendor. The optional Blender export was checked in Blender 5.2.2. The browser test needs Chrome and Playwright resolvable by Node. The preview additionally requires FFmpeg with libx264. Rebuilding the Blender and preview files replaces the corresponding generated assets. Save independent edits under other names.

```sh
python3 lab/studio/build.py
node lab/studio/catalog.cjs
node lab/studio/check.cjs
blender -b --factory-startup --python-exit-code 1 -P lab/studio/blender.py
node lab/studio/preview.cjs
python3 package.py
```

The model and building are authored in lab/studio/model.js and world.js. The Blender exporter consumes those same geometry functions. Connections and film chapters live in connections.js and tour.js. Packaging rebuilds the browser studio and written catalog, then includes existing Blender and MP4 exports. Rerun their separate export steps after editing the source geometry.
