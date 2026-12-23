import json
import sys
import threading
from pathlib import Path
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from elevator import Lift,LiftError,make_server,post,validate
from contract import FILE,spec


class ElevatorTest(unittest.TestCase):
    def setUp(self):
        self.t=100.
        self.s=make_server(0,Lift(lambda:self.t))
        self.worker=threading.Thread(target=self.s.serve_forever,args=(.01,),daemon=True)
        self.worker.start()
        self.req={"request":"1","from":1,"to":2}
        self.booking=self.api("reserve",self.req)
    def tearDown(self):
        self.s.shutdown();self.s.server_close();self.worker.join()
    def api(self,op,data=None):
        return post(op,data if data is not None else self.booking,"http://127.0.0.1:"+str(self.s.server_port))
    def check(self,expected=1,stage="pickup",seq=0):
        return validate(self.booking,self.api("state"),expected,stage,seq,self.t)
    def fault(self,key,on=True):
        self.api("fault",{"key":key,"on":on})
    def test_fixture_requires_known_geometry(self):
        self.api("reset",{})
        self.fault("fixture")
        self.booking=self.api("reserve",self.req)
        self.t+=4
        self.assertEqual(self.check(),"Clear")
        s=self.api("state")
        for field,value in [("sill_mm",21),("profile","unknown"),("fixture",False),("profile",None)]:
            with self.assertRaises(LiftError):
                validate(self.booking,{**s,field:value},1,"pickup",0,self.t)
        with self.assertRaises(LiftError):self.fault("fixture",False)
        self.fault("sill")
        with self.assertRaises(LiftError):self.check()
        self.fault("sill",False)
        self.api("boarded")
        self.t+=6
        self.assertEqual(self.check(2,"ride"),"Clear")
        self.api("release")
    def test_cycle(self):
        self.assertEqual(self.check(),"Moving")
        with self.assertRaises(LiftError):self.api("boarded")
        self.t+=4
        self.assertEqual(self.check(),"Clear");self.api("boarded")
        self.assertEqual(self.check(2,"ride"),"Moving");self.t+=6
        self.assertEqual(self.check(2,"ride"),"Clear");self.api("release")
        with self.assertRaises(LiftError):self.api("state")
    def test_contract_matches_http(self):
        document=json.loads(FILE.read_text())
        self.assertEqual(document,spec())
        def compare(op,response):
            entry=document["paths"]["/"+op]["post"]["responses"]["200"]
            key=entry["content"]["application/json"]["schema"]["$ref"].split("/")[-1]
            schema=document["components"]["schemas"][key]
            self.assertEqual(set(response),set(schema["required"]))
            for name,value in response.items():
                rule=schema["properties"][name]
                if "const" in rule:self.assertEqual(value,rule["const"])
                if "enum" in rule:self.assertIn(value,rule["enum"])
        compare("reserve",self.booking)
        compare("state",self.api("state"))
        self.t+=4
        compare("boarded",self.api("boarded"))
        self.t+=6
        compare("state",self.api("state"))
        compare("release",self.api("release"))
        compare("fault",self.api("fault",{"key":"door","on":True}))
        compare("reset",self.api("reset",{}))
    def test_duplicates(self):
        self.assertEqual(self.api("reserve",self.req),self.booking)
        with self.assertRaises(LiftError):self.api("reserve",{**self.req,"request":"2"})
        with self.assertRaises(LiftError):self.api("boarded",{"trip":"foreign"})
    def test_lost_reservation_reply(self):
        from urllib import request
        original=request.urlopen
        sent=[]
        def drop_first(req,timeout):
            sent.append(req.data)
            response=original(req,timeout=timeout)
            if len(sent)==1:
                response.close()
                raise TimeoutError()
            return response
        self.api("reset",{})
        with patch.object(request,"urlopen",side_effect=drop_first):
            recovered=self.api("reserve",self.req)
        self.assertEqual(len(sent),2)
        self.assertEqual(sent[0],sent[1])
        self.assertEqual(len(self.s.lift.events),1)
        self.assertEqual(recovered,self.s.lift.session)
        for op,count in (("state",1),("boarded",1),("release",1),("reserve",2)):
            with patch.object(request,"urlopen",side_effect=TimeoutError()) as send:
                with self.assertRaises(LiftError):
                    self.api(op,self.req if op=="reserve" else recovered)
                self.assertEqual(send.call_count,count)
    def test_door_busy(self):
        self.t+=4
        for key in ("door","busy"):
            self.fault(key);self.assertNotEqual(self.check(),"Clear")
            with self.assertRaises(LiftError):self.api("boarded")
            self.fault(key,False)
    def test_failures(self):
        self.t+=4
        for key in ("stale","offline","other_car","fire","sill"):
            self.fault(key)
            with self.assertRaises(LiftError):self.check()
            self.fault(key,False)
        with self.assertRaises(LiftError):self.check(seq=100)
    def test_wrong_floor(self):
        self.t+=4;self.api("boarded");self.t+=6;self.fault("wrong")
        with self.assertRaisesRegex(LiftError,"wrong floor"):self.check(2,"ride")
        with self.assertRaises(LiftError):self.api("release")
    def test_missing_data(self):
        self.t+=4
        state=self.api("state")
        for key in state:
            partial=state.copy();partial.pop(key)
            try:self.assertNotEqual(validate(self.booking,partial,1,"pickup",0,self.t),"Clear")
            except LiftError:pass
    def test_sill_guard(self):
        self.t+=4
        s=self.api("state")
        for mm in [0,5,10]:
            self.assertEqual(validate(self.booking,{**s,"sill_mm":mm},1,"pickup",0,self.t),"Clear")
        for mm in [-1,None,True,10.1,15,20]:
            with self.assertRaises(LiftError):
                validate(self.booking,{**s,"sill_mm":mm},1,"pickup",0,self.t)
