"""Direct CPython tests with a stub GenLayer runtime; not network tests."""
import importlib.util
import json
import pathlib
import sys
import types
import unittest
from unittest.mock import patch

class Address(str):
    @property
    def as_hex(self):
        return str(self)

class UserError(Exception):
    pass

class Runtime:
    def __init__(self):
        self.message = types.SimpleNamespace(sender_address=Address("0x" + "1"*40))
        self.Contract = object
        self.public = types.SimpleNamespace(write=lambda f:f, view=lambda f:f)
        self.vm = types.SimpleNamespace(UserError=UserError)
        self.eq_principle = types.SimpleNamespace(strict_eq=lambda f:f())
        self.body = b"Inspection complete."
        self.http = 200
        self.verdict = '{"result":"PASS"}'
        self.nondet = types.SimpleNamespace(web=types.SimpleNamespace(get=self.get), exec_prompt=lambda p:self.verdict)
    def get(self, url):
        return types.SimpleNamespace(status_code=self.http, body=self.body)

rt = Runtime()
stub = types.ModuleType("genlayer")
stub.gl, stub.Address = rt, Address
with patch.dict(sys.modules, {"genlayer":stub}):
    spec = importlib.util.spec_from_file_location("guard", pathlib.Path(__file__).resolve().parents[1]/"contracts"/"quorum_guard.py")
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)

OWNER = Address("0x"+"1"*40)
CONSUMER = Address("0x"+"2"*40)
OTHER = Address("0x"+"3"*40)
URL = "https://raw.githubusercontent.com/knisaci/quorumguard/"+"a"*40+"/fixtures/pass.txt"
ACTION = "Release inspection record"

class GuardTests(unittest.TestCase):
    def setUp(self):
        rt.message.sender_address = OWNER
        rt.body, rt.http, rt.verdict = b"Inspection complete.", 200, '{"result":"PASS"}'
        self.g = guard.QuorumGuard(CONSUMER, ACTION, "Inspection complete", URL)
    def consume(self, action=ACTION):
        rt.message.sender_address = CONSUMER
        return self.g.consume(action)
    def test_success_and_replay(self):
        self.assertEqual(self.g.assess(), "PASS")
        self.assertEqual(self.consume(), "CONSUMED")
        with self.assertRaises(UserError): self.consume()
    def test_modified_action(self):
        self.g.assess()
        with self.assertRaises(UserError): self.consume(ACTION+"!")
        self.assertEqual(self.g.state, "APPROVED")
    def test_wrong_consumer(self):
        self.g.assess()
        rt.message.sender_address = OTHER
        with self.assertRaises(UserError): self.g.consume(ACTION)
    def test_wrong_owner(self):
        rt.message.sender_address = OTHER
        with self.assertRaises(UserError): self.g.assess()
        with self.assertRaises(UserError): self.g.revoke()
    def test_changed_evidence(self):
        self.g.assess()
        rt.body = b"Inspection cancelled."
        self.assertEqual(self.consume(), "EVIDENCE_CHANGED")
        self.assertEqual(self.g.state, "STALE")
        with self.assertRaises(UserError): self.consume()
    def test_outage_and_retry(self):
        self.g.assess()
        rt.http = 503
        self.assertEqual(self.consume(), "FETCH_FAILED")
        self.assertEqual(self.g.state, "APPROVED")
        rt.http = 200
        self.assertEqual(self.consume(), "CONSUMED")
    def test_negative_verdicts(self):
        for v in ("FAIL","UNCLEAR"):
            rt.verdict = json.dumps({"result":v})
            self.assertEqual(self.g.assess(), v)
            self.assertEqual(self.g.state, "PENDING")
    def test_malformed_verdicts(self):
        for v in ("garbage", "[]", '{"result":true}', '{"result":"PASS","extra":1}', '{"result":"pass"}'):
            rt.verdict = v
            self.assertEqual(self.g.assess(), "UNCLEAR")
            self.assertEqual(self.g.baseline, "")
    def test_bad_evidence(self):
        for body in (b"", b"x"*12001, b"\xff"):
            rt.body = body
            self.assertEqual(self.g.assess(), "FETCH_FAILED")
            self.assertEqual(self.g.state, "PENDING")
    def test_revoke_pending(self):
        self.g.revoke()
        with self.assertRaises(UserError): self.g.assess()
        with self.assertRaises(UserError): self.consume()
    def test_revoke_approved(self):
        self.g.assess()
        self.g.revoke()
        with self.assertRaises(UserError): self.consume()
    def test_no_consume_before_approval(self):
        with self.assertRaises(UserError): self.consume()
    def test_invalid_urls(self):
        for url in ("http://example.com", "https://raw.githubusercontent.com/a/b/main/file", URL+"?x=1", URL+"/../x", URL.replace("raw.github", "evil.github")):
            with self.assertRaises(UserError): guard.QuorumGuard(CONSUMER,ACTION,"policy",url)
    def test_invalid_consensus_report(self):
        with patch.object(rt.eq_principle, "strict_eq", lambda f:'{"result":"PASS","digest":""}'):
            with self.assertRaises(UserError): self.g.assess()
        self.assertEqual(self.g.state,"PENDING")
    def test_simulated_disagreement(self):
        def reject(f):
            raise RuntimeError("no consensus")
        with patch.object(rt.eq_principle,"strict_eq",reject):
            with self.assertRaises(RuntimeError): self.g.assess()
        self.assertEqual(self.g.state,"PENDING")
    def test_invalid_observation(self):
        self.g.assess()
        with patch.object(rt.eq_principle,"strict_eq",lambda f:"bad"):
            with self.assertRaises(UserError): self.consume()
        self.assertEqual(self.g.state,"APPROVED")

if __name__ == "__main__":
    unittest.main()
