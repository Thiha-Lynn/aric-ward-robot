"""Loopback simulation only. Uses monotonic time in the same Linux host namespace."""
from http.client import RemoteDisconnected
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import time
from urllib import request, error
from uuid import uuid4

BASE="http://127.0.0.1:8766"
FAULTS={"busy","door","wrong","offline","stale","fire","other_car","sill","fixture"}


class LiftError(Exception):
    pass


class Lift:
    def __init__(self,clock=time.monotonic):
        self.now=clock
        self.faults=set()
        self.session=None
        self.seq=0
        self.stage="idle"
        self.ready=0
        self.events=[]

    def event(self,op):
        self.events.append({"at":self.now(),"op":op,"trip":self.session["trip"]})

    def handle(self,op,data):
        if op=="fault":
            key=data.get("key")
            if key not in FAULTS or type(data.get("on")) is not bool:
                raise ValueError("invalid fault")
            if key=="fixture" and self.session:
                raise LiftError("fixture cannot change during trip")
            (self.faults.add if data["on"] else self.faults.discard)(key)
            return {"active":sorted(self.faults)}
        if op=="reset":
            self.__init__(self.now)
            return {"simulator":True}
        if "offline" in self.faults:
            raise ConnectionError("offline")
        if op=="reserve":
            origin=data.get("from")
            dest=data.get("to")
            if type(origin) is not int or type(dest) is not int or sorted([origin,dest])!=[1,2]:
                raise ValueError("invalid floors")
            if self.session:
                if data.get("request") and all(data.get(k)==self.session[k] for k in ["request","from","to"]):
                    return self.session
                raise LiftError("occupied session")
            if not isinstance(data.get("request"),str) or not data["request"]:
                raise ValueError("request id needed")
            self.session={"trip":uuid4().hex,"fixture":"fixture" in self.faults,"car":"A","from":origin,"to":dest,"request":data["request"]}
            self.ready=self.now()+3
            self.stage="pickup"
            self.event(op)
            return self.session
        if not self.session or data.get("trip")!=self.session["trip"]:
            raise LiftError("wrong session")
        if op=="state":
            self.seq+=1
            still=self.now()>=self.ready
            open_=still and "door" not in self.faults
            f=self.session["from" if self.stage=="pickup" else "to"]
            if self.stage=="ride" and "wrong" in self.faults:
                f=3-f
            return {**self.session,"car":"B" if "other_car" in self.faults else "A",
                    "stage":self.stage,"seq":self.seq,"at":self.now()-(5 if "stale" in self.faults else 0),
                    "service":"fire" if "fire" in self.faults else "robot","reserved":True,
                    "still":still,"floor":f if still else None,"clear":"busy" not in self.faults,
                    "sill_mm":20 if self.session["fixture"] or "sill" in self.faults else 5,
                    "profile":"lab-80mm-no-gap" if self.session["fixture"] and "sill" not in self.faults else "unknown" if "sill" in self.faults else "nominal",
                    "door":"open" if open_ else "closed","hold":open_}
        if op not in ("boarded","release"):
            raise ValueError("unsupported operation")
        if self.stage!=("pickup" if op=="boarded" else "ride"):
            raise LiftError("unexpected stage")
        if self.now()<self.ready or self.faults-{"fixture"}-({"wrong"} if op=="boarded" else set()):
            raise LiftError("not clear")
        self.event(op)
        if op=="boarded":
            self.stage="ride"
            self.ready=self.now()+5
        else:
            self.stage="idle"
            self.session=None
        return {"ok":True}


def validate(booking,s,expected,stage,seq,now):
    """Do not treat a granted request or a timer as proof of an open door."""
    if not isinstance(s,dict) or not isinstance(booking,dict) or not booking.get("trip") or booking.get("car")!="A":
        raise LiftError("bad booking")
    if any(s.get(k)!=booking[k] for k in ("trip","car","from","to","request")) or s.get("stage")!=stage:
        raise LiftError("assignment mismatch")
    if type(s.get("seq")) is not int or s["seq"]<=seq or type(s.get("at")) not in (int,float) or not 0<=now-s["at"]<1:
        raise LiftError("stale telemetry")
    if s.get("service")!="robot" or s.get("reserved") is not True:
        raise LiftError("service revoked")
    if type(booking.get("fixture")) is not bool or s.get("fixture") is not booking["fixture"]:
        raise LiftError("fixture assignment mismatch")
    height=s.get("sill_mm")
    if booking["fixture"]:
        if s.get("profile")!="lab-80mm-no-gap" or type(height) not in (float,int) or height!=20:
            raise LiftError("Unverified sill geometry")
    elif s.get("profile")!="nominal" or type(height) not in (int,float) or not 0<=height<=10:
        raise LiftError("Outside 10 mm sill limit")
    if s.get("still") is not True:
        return "Moving"
    if type(s.get("floor")) is not int or s["floor"]!=expected:
        raise LiftError("wrong floor")
    if s.get("door")!="open" or s.get("hold") is not True:
        return "Door blocked"
    if s.get("clear") is not True:
        return "Occupied"
    return "Clear"


def post(op,data=None,base=BASE):
    body=json.dumps(data or {}).encode()
    # Only a stationary reservation may be replayed, once, with the identical
    # request ID. The mock returns the same trip if it already accepted it.
    replay=op=="reserve" and isinstance(data,dict) and bool(data.get("request"))
    for attempt in range(2):
        req=request.Request(base+"/mock/v1/"+op,body,{"Content-Type":"application/json"})
        try:
            with request.urlopen(req,timeout=.4) as r:
                return json.load(r)
        except error.HTTPError as e:
            raise LiftError(json.load(e).get("error","mock API error")) from e
        except (TimeoutError,RemoteDisconnected) as e:
            if replay and attempt==0:
                continue
            raise LiftError("mock API offline") from e
        except (OSError,ValueError) as e:
            raise LiftError("mock API offline") from e


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def do_POST(self):
        try:
            n=int(self.headers.get("Content-Length",0))
            if not self.path.startswith("/mock/v1/") or not 0<n<4096:
                raise ValueError("invalid request")
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict):raise ValueError("body must be an object")
            result=self.server.lift.handle(self.path[9:],data)
            code=200
        except (ValueError,TypeError,ConnectionError,LiftError) as e:
            code=503 if isinstance(e,ConnectionError) else 409 if isinstance(e,LiftError) else 400
            result={"error":str(e)}
        self.send_response(code)
        self.send_header("Content-Type","application/json")
        self.end_headers()
        try:
            self.wfile.write(json.dumps(result).encode())
        except (BrokenPipeError,ConnectionResetError):
            print("Mock response was not received by client",flush=True)


def make_server(port=8766,lift=None):
    server=HTTPServer(("127.0.0.1",port),Handler)
    server.lift=lift or Lift()
    return server


if __name__=="__main__":
    make_server().serve_forever()
