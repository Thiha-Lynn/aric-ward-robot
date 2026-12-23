// Simulation port only. No network, lift or GPIO control.
(function (root) {
  "use strict";
  // An observation is evidence about a specific booked car, never an instruction to move.
  function assess(booking, state, now, lastSeq, floor) {
    if (!state || !booking || typeof booking.trip!=="string" || !booking.trip.trim() ||
        typeof booking.car!=="string" || !booking.car.trim() || ![1,2].includes(booking.from) ||
        ![1,2].includes(booking.to) || booking.to===booking.from ||
        ![booking.from,booking.to].includes(floor) ||
        state.trip !== booking.trip || state.car !== booking.car)
      return "session";
    if (!Number.isFinite(now) || !Number.isSafeInteger(lastSeq) || lastSeq<0 ||
        !Number.isSafeInteger(state.seq) || state.seq <= lastSeq ||
        !Number.isFinite(state.at) || now < state.at || now - state.at > 1) return "stale";
    if (state.service !== "robot" || state.reserved !== true) return "service";
    if (state.still !== true) return "moving";
    if (state.floor !== floor || state.localFloor !== floor) return "floor";
    if (state.door !== "open" || state.localOpening !== true || state.hold !== true) return "door";
    if (state.clear !== true) return "occupied";
    return "clear";
  }
  class MockLift {
    constructor() { this.n = 0; this.booking = null; this.log = []; }
    reserve(from, to, now) {
      if (this.booking || ![1,2].includes(from) || ![1,2].includes(to) || from === to)
        throw Error("Invalid or overlapping booking");
      this.booking = {trip: "demo-" + ++this.n, car: "A", from, to};
      this.seq = 0;
      this.riding = false;
      this.ready = now + 5;
      this.log.push({action:"reserve", at:now, ...this.booking});
      return {...this.booking};
    }
    board(trip, now) {
      if (trip !== this.booking?.trip || this.riding || now < this.ready) throw Error("Invalid boarding");
      this.riding = true;
      this.ready = now + 9;
      this.log.push({action:"boarded", trip, at:now});
    }
    observe(now, faults) {
      const {trip,car,from,to} = this.booking;
      if (faults.offline) return null;
      const still = now >= this.ready;
      const floor = this.riding ? to : from;
      const open = still && !faults.door;
      return {trip, car, seq: ++this.seq, at: now, service:"robot", reserved:true,
        still, floor: still ? floor : null,
        localFloor: this.riding && faults.wrong ? from : floor,
        door: open ? "open" : "closed", localOpening:open, hold:open, clear:!faults.busy};
    }
    release(trip, now) {
      if (trip !== this.booking?.trip || !this.riding || now < this.ready) throw Error("Invalid release");
      this.log.push({action:"release", trip, at:now});
      this.booking = null;
    }
  }
  const api = {assess,MockLift};
  if (typeof module !== "undefined") module.exports = api;
  else root.Lift = api;
})(globalThis);
