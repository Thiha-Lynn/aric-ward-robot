# Lift integration handoff

> **Earlier baseline.** See [Revision B](REVISION-B.md) and the [3D lab guide](3D-LAB.md) for the subsequent ROS 2, Nav2 and Gazebo implementation, new sensor and wheel models, and the HTTP elevator mock.

**Decision** — keep the hospital and lift vendor in control of lift operation. Accept only their approved robot interface. A Raspberry Pi 5 aboard the robot can host the mission client and local interlocks. If hospital IT requires a fixed gateway, put the vendor connector there. Neither device should drive relays, impersonate a passenger, bypass a door interlock or assert fire-service control.

## Revision C HTTP interface

At the dock, the operator can select the simulated 20 mm test fixture. The assignment carries a fixture flag and the telemetry must match its profile for the entire trip. In nominal mode the maximum remains 10 mm. Unknown or conflicting geometry is rejected in both modes. These cases are for mock tests only. A vendor request must never select this lab profile. See [Revision C](REVISION-C.md).

The [OpenAPI contract](../lab/mock.openapi.json) describes the [local HTTP mock](../lab/elevator.py) and its fault controls. The [ROS mission executive](../lab/mission.py) reserves a trip, checks telemetry before and during entry, confirms boarding, waits for arrival, validates the simulated landing and clears the bay before release. See the [3D guide](3D-LAB.md) for endpoint details. The 3D service uses wall-clock monotonic time for its three-second arrival delay, five-second ride delay and 180-second per-stage deadline. The endpoint checks use a common host clock. No vendor protocol or independent physical landing sensor has been validated.

For the future integration, put the vendor translator behind a separate deployment profile. Map only the reservation, telemetry, boarded and release operations. Exclude reset, fault injection and Gazebo pose placement. Reconcile an unfinished trip with the operator and the vendor before any new request. Keep independent physical checks and facility authorization outside the browser.

## Original offline preview

[The mock](../lift.js) supports one car, one booking at a time, logical floors 1 and 2 and an outbound and return trip. [Run](../simulation.js) accepts an injected lift object for tests. The interface is a synchronous simulation fixture. Production transport would be asynchronous, monitored and persistent. No vendor URL, credential format or protocol has been assumed.

| Stage | Evidence required before the next movement | Exception |
| --- | --- | --- |
| Wait off the circulation route | Confirm carrying capacity, mapped route, closed latch, adequate reserve and a place to wait. Reserve the trip once. | Yield to people, beds and equipment. Remain outside the threshold without an assignment. |
| Call and assign | Match the expected car and trip. Require fresh increasing telemetry, robot service authorization, a stationary car at the source, open door, positive hold, independent opening and floor observations, clear path and room inside. | An occupied car or shut door can wait before entry. An ambiguous assignment or lost session inhibits motion. |
| Enter | Monitor all clearances through the crossing. Verify the whole chassis is inside before acknowledging boarded. | On loss of clearance, follow the vendor-approved trapped or obstructed threshold procedure. The simulator freezes and requests help. Do not assume freezing in a real doorway resolves the hazard. |
| Ride | Immobilize the base and retain custody. Expect intermediate or moving states. Validate destination, car, independent landing identification, opening, hold and exit clearance. | No movement on unknown floor, independent mismatch, revoked service, stale message or missing signal. A barometer is advisory. |
| Exit and release | Only after confirmation, select the destination map and relocalize. Verify the whole vehicle clears the threshold before ending the session. Require acknowledgement and reconcile availability. | On communication loss, preserve trip identity and escalate. Do not issue a second booking to recover an ambiguous first one. |

In code, `reserve(from, to, now)` returns `{trip, car, from, to}`. The mock emits observations through `observe(now, faults)`. `board(trip, now)` simulates the end of boarding. `release(trip, now)` records departure. The simulation authorizes motion with [assess](../lift.js) and models the second local sensor as a distinct field. In reality the physical sensors must be independent of the API. A coordinate on the map currently stands in for whole-body clearance.

Example of a **synthetic accepted observation**, at simulated time 15 s with the previous sequence below 40 and the corresponding booking.

```json
{
  "trip": "demo-1", "car": "A", "seq": 40, "at": 15,
  "service": "robot", "reserved": true, "still": true,
  "floor": 1, "localFloor": 1, "door": "open",
  "localOpening": true, "hold": true, "clear": true
}
```

Simulated waiting for assignment takes 5 s, travel takes 9 s, and the model rejects observations older than 1 s. Each of the two phases, request through boarding and ride through exit, has a 60 s deadline. At 0.20 m/s a 3.5 m movement already consumes 17.5 s before turns and acceleration. The vendor must supply hold limits and measured door timing. No production timing should be inferred from these constants.

## Mapping to Open-RMF

[Open-RMF LiftRequest](https://github.com/open-rmf/rmf_internal_msgs/blob/main/rmf_lift_msgs/msg/LiftRequest.msg) includes session identity, request type, destination floor and door state. [LiftState](https://github.com/open-rmf/rmf_internal_msgs/blob/main/rmf_lift_msgs/msg/LiftState.msg) reports lift identity, floors, motion, door, mode and session. Use a commissioned mapping of hospital floor names and car identifiers. Vendor reservation, occupancy, heartbeat, hold duration, positive clear-of-sill evidence, sequence, and independent localization need explicit handling. A request to open a door gives no evidence that it opened. If an existing fleet manager owns the lift session, coordinate through that manager to avoid conflicting commands. [Open Robotics’ hospital architecture](https://www.openrobotics.org/blog/2021/2/10/romi-h-bringing-robot-traffic-control-to-healthcare) explains the shared-resource model.

## Obtain before implementation

1. **Authority** — vendor and hospital owners, existing robot integrator, supported interface tier, costs per car or robot, approval process, test tenant and who can halt a trial.
2. **Transport** — API specification, simulator, version policy, facility-approved network path and credentials, least-privilege robot scope, time synchronization, heartbeat and rate limits. Keep all secrets outside this front end.
3. **Identity** — building, floor aliases, bank and specific car, front and rear door sides, correlation keys, reservation grant and expiry, simultaneous fleet policy and priority cancellation.
4. **State** — exact definitions of level, stationary, door open, held open and time remaining, occupancy and capacity signals, permitted modes, manual operation, recall, maintenance and fire response.
5. **Recovery** — retry and duplicate semantics, query status by trip, cancel versus release, network loss inside the car, safe response on a sill, staffed contact chain, recovery equipment and test evidence.
6. **Site** — actual clear width, levelling error up and down, gap, sill profile, cabin turning space, sensor sight lines, pushcart priority, reception inside a closed car and map landmarks.

## Vendor acceptance sequence

Run captured sandbox messages through an isolated translator with no motor output. Reject unknown fields that affect safety, stale and reordered sequences, missing fields, wrong cars, cancelled reservations and floor disagreement. Persist the outstanding trip before submitting a command. After restart, reconcile with the authoritative state before enabling any movement. Bench-test an empty mock doorway, then conduct a facilities-led empty-car trial only after physical safety review. Generate a signed failure and recovery record for every mode. Do not treat a successful HTTP response, a pressure change or an expired timer as clearance.
