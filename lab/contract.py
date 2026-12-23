"""Generate the portable mock interface. No real equipment endpoints."""
import json
from pathlib import Path
from elevator import BASE, FAULTS

FILE = Path(__file__).with_name("mock.openapi.json")

def record(fields):
    return {"type": "object", "properties": fields, "required": list(fields)}

def content(schema):
    return {"application/json": {"schema": {"$ref": "#/components/schemas/" + schema}}}

def operation(name, title, request, response):
    return {"post": {
        "operationId": name, "summary": title,
        "requestBody": {"required": True, "content": content(request)},
        "responses": {
            "200": {"description": "Simulation response", "content": content(response)},
            "400": {"description": "Invalid request", "content": content("Error")},
            "409": {"description": "Invalid trip, clearance or stage", "content": content("Error")},
            "503": {"description": "Injected offline condition", "content": content("Error")}
        }
    }}

def spec():
    string = {"type": "string", "minLength": 1}
    floor = {"type": "integer", "enum": [1, 2]}
    boolean = {"type": "boolean"}
    fault = {"type": "string", "enum": sorted(FAULTS)}
    origin = {"request": string, "from": floor, "to": floor}
    trip = {"trip": string}
    booking = {**origin, **trip, "fixture": boolean, "car": {"type": "string", "const": "A"}}
    state = {
        **booking, "car": {"type": "string", "enum": ["A","B"]},
        "stage": {"type": "string", "enum": ["pickup","ride"]},
        "seq": {"type": "integer", "minimum": 1},
        "at": {"type": "number", "description": "Same-host monotonic seconds"},
        "service": {"type": "string", "enum": ["robot","fire"]},
        "reserved": boolean, "still": boolean, "floor": {"enum": [1,2,None]},
        "clear": boolean, "profile": {"type":"string","enum":["nominal","lab-80mm-no-gap","unknown"]}, "sill_mm": {"type": "number", "minimum": 0},
        "door": {"type": "string", "enum": ["open","closed"]}, "hold": boolean
    }
    endpoints = [
        ("reserve", "Reserve one mock car between different floors", "Reservation", "Booking"),
        ("state", "Read telemetry for an active trip", "Trip", "Telemetry"),
        ("boarded", "Confirm simulated boarding and start the ride", "Trip", "Ack"),
        ("release", "End the mock trip after exit", "Trip", "Ack"),
        ("fault", "Toggle one simulated fault", "Fault", "Faults"),
        ("reset", "Discard the simulated session and clear faults", "Reset", "ResetAck")
    ]
    return {
        "openapi": "3.1.0",
        "info": {"title": "ARIC mock elevator", "version": "1.0.0",
                 "description": "Simulation only. The server runs on loopback inside the ROS container. Telemetry includes deliberate fault cases. HTTP success does not grant movement."},
        "servers": [{"url": BASE + "/mock/v1"}],
        "paths": {"/"+name: operation(name, *args) for name, *args in endpoints},
        "components": {"schemas": {
            "Reservation": {**record(origin), "description": "from and to must differ. Reuse the request ID only to replay the same active reservation."},
            "Booking": record(booking), "Trip": record(trip), "Telemetry": record(state),
            "Fault": record({"key": fault, "on": boolean}),
            "Faults": record({"active": {"type": "array", "items": fault, "uniqueItems": True}}),
            "Ack": record({"ok": {"const": True}}),
            "Reset": {"type": "object", "maxProperties": 0},
            "ResetAck": record({"simulator": {"const": True}}),
            "Error": record({"error": string})
        }}
    }

def generate():
    FILE.write_text(json.dumps(spec(), indent=2) + "\n")

if __name__ == "__main__":
    generate()
