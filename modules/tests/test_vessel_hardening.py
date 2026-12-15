import os
import sys
import unittest

from modules.vessel_hardening import (
    AuthGate, CostMeter, Escrow, LoopbackTransport, RaftLite,
    SandboxPolicy, ed25519_keypair, ed25519_sign, ed25519_verify,
    install_plan, run_sandboxed, shamir_reconstruct, shamir_split,
    sign_skill_manifest, verify_install, verify_skill_manifest)

PY = sys.executable


class SandboxTests(unittest.TestCase):
    def test_runs_allowlisted(self):
        r = run_sandboxed([PY, "-c", "print(40+2)"],
                          SandboxPolicy(allowed_programs=("python3", "python",
                                                           os.path.basename(PY))))
        self.assertTrue(r["ok"], r)
        self.assertIn("42", r["stdout"])

    def test_refuses_non_allowlisted(self):
        r = run_sandboxed(["curl", "https://example.invalid"])
        self.assertFalse(r["ok"])
        self.assertIn("not allowlisted", r["refused"])

    def test_timeout(self):
        r = run_sandboxed([PY, "-c", "import time; time.sleep(5)"],
                          SandboxPolicy(
                              allowed_programs=(os.path.basename(PY),),
                              timeout_seconds=0.3))
        self.assertEqual(r["refused"], "timeout")

    def test_env_scrubbed(self):
        os.environ["CHIEF_TEST_SECRET"] = "leak-me-not"
        try:
            r = run_sandboxed(
                [PY, "-c", "import os; print(os.environ.get('CHIEF_TEST_SECRET'))"],
                SandboxPolicy(allowed_programs=(os.path.basename(PY),)))
        finally:
            del os.environ["CHIEF_TEST_SECRET"]
        self.assertIn("None", r["stdout"])


class ConsensusTests(unittest.TestCase):
    def _raft(self):
        t = LoopbackTransport(b"k" * 32)
        return RaftLite(["a", "b", "c"], t), t

    def test_elect_and_commit(self):
        raft, _ = self._raft()
        self.assertTrue(raft.elect("a"))
        r = raft.append("decision-1")
        self.assertTrue(r["ok"])
        self.assertEqual(raft.nodes["b"]["commit_index"], 0)

    def test_minority_partition_cannot_commit(self):
        raft, t = self._raft()
        self.assertTrue(raft.elect("a"))
        t.partition([{"a"}, {"b", "c"}])
        r = raft.append("decision-2")
        self.assertFalse(r["ok"])
        self.assertIn("no quorum", r["refused"])

    def test_no_leader_no_append(self):
        raft, _ = self._raft()
        self.assertFalse(raft.append("x")["ok"])

    def test_tampered_message_dropped(self):
        t = LoopbackTransport(b"k" * 32)
        t.register("a"); t.register("b")
        t.send("a", "b", {"type": "vote", "term": 1})
        t.inboxes["b"][0]["msg"]["term"] = 99
        self.assertEqual(t.drain("b"), [])


class EscrowTests(unittest.TestCase):
    def test_shamir_roundtrip_any_k(self):
        shares = shamir_split(b"secret-key-material", 2, 3)
        self.assertEqual(shamir_reconstruct([shares[0], shares[2]]),
                         b"secret-key-material")
        self.assertNotEqual(shamir_reconstruct([shares[0]]),
                            b"secret-key-material")

    def test_escrow_quorum_and_expiry(self):
        esc = Escrow(b"topsecret", 2, ["h1", "h2", "h3"], expires_at=100)
        shares = {h: esc.share_for(h) for h in ("h1", "h2")}
        self.assertFalse(esc.reconstruct(shares, now=50)["ok"])
        esc.approve("h1"); esc.approve("h2")
        r = esc.reconstruct(shares, now=50)
        self.assertTrue(r["ok"])
        self.assertEqual(r["secret"], b"topsecret")
        self.assertFalse(esc.reconstruct(shares, now=101)["ok"])


class AuthTests(unittest.TestCase):
    def test_bearer_and_session(self):
        gate = AuthGate("token-0123456789abcdef")
        self.assertTrue(gate.check_bearer("Bearer token-0123456789abcdef",
                                          now=0))
        self.assertFalse(gate.check_bearer("Bearer wrong", now=0))
        s = gate.issue_session(now=0)
        self.assertTrue(gate.check_session(s, now=10))
        self.assertFalse(gate.check_session(s, now=10 ** 9))
        self.assertFalse(gate.check_session(s + "x", now=10))

    def test_rate_limit(self):
        gate = AuthGate("token-0123456789abcdef", max_failures=3)
        for i in range(3):
            gate.check_bearer("Bearer wrong", source="1.2.3.4", now=i)
        self.assertFalse(gate.check_bearer(
            "Bearer token-0123456789abcdef", source="1.2.3.4", now=4))

    def test_degenerate_config_fails_closed(self):
        tok = "token-0123456789abcdef"
        for kw in ({"window": -1}, {"window": 0},
                   {"window": float("nan")}, {"window": float("inf")},
                   {"session_ttl": float("inf")},
                   {"session_ttl": float("nan")},
                   {"session_ttl": -5}, {"max_failures": 0},
                   {"max_failures": True}, {"max_failures": 2.5}):
            with self.assertRaises(ValueError, msg=str(kw)):
                AuthGate(tok, **kw)
        for bad in (1234567890123456, b"x" * 20, "short"):
            with self.assertRaises(ValueError):
                AuthGate(bad)

    def test_degenerate_now_and_header_never_authenticate(self):
        tok = "token-0123456789abcdef"
        gate = AuthGate(tok, max_failures=3)
        for i in range(3):
            gate.check_bearer("Bearer wrong", source="s", now=i)
        for bad_now in (float("nan"), float("inf"), "4", True):
            self.assertFalse(gate.check_bearer(
                "Bearer " + tok, source="s", now=bad_now))
        self.assertFalse(gate.check_bearer(123, now=0))
        self.assertFalse(gate.check_bearer(
            ("Bearer " + tok).encode(), now=0))
        s = gate.issue_session(now=0)
        self.assertFalse(gate.check_session(s, now=float("nan")))
        with self.assertRaises(ValueError):
            gate.issue_session(now=float("inf"))


class SigningTests(unittest.TestCase):
    def test_ed25519_rfc8032_vector(self):
        # RFC 8032 test vector 1 (empty message)
        seed = bytes.fromhex(
            "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
        _, public = ed25519_keypair(seed)
        self.assertEqual(public.hex(),
                         "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a")
        sig = ed25519_sign(seed, b"")
        self.assertTrue(ed25519_verify(public, b"", sig))
        self.assertFalse(ed25519_verify(public, b"x", sig))

    def test_skill_manifest_tamper_fails(self):
        seed, public = ed25519_keypair(b"s" * 32)
        signed = sign_skill_manifest(seed, {"name": "sales", "version": "1"})
        self.assertTrue(verify_skill_manifest(
            signed, trusted_public_hex=public.hex())["ok"])
        signed["manifest"]["version"] = "2"
        self.assertFalse(verify_skill_manifest(signed)["ok"])


class InstallerCostTests(unittest.TestCase):
    def test_verify_install_repo_root(self):
        root = os.path.dirname(os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))))
        self.assertTrue(verify_install(root)["ok"])
        self.assertFalse(install_plan(root)["network_required"])

    def test_cost_meter_actuals(self):
        m = CostMeter()
        m.record("executor", 800, 200, 2.0, True, est_tokens=900,
                 price_per_1k=0.01)
        m.record("executor", 500, 500, 1.0, False, est_tokens=1000,
                 price_per_1k=0.01)
        r = m.report()
        self.assertEqual(r["tokens_per_outcome"], 2000.0)
        self.assertEqual(r["cost_per_outcome"], 0.02)
        self.assertAlmostEqual(r["estimate_calibration_error"], 0.05)


class DegenerateIntegrityTests(unittest.TestCase):
    """docs/158: degenerate shapes must fail closed, never claim."""

    def test_sandbox_policy_and_argv(self):
        for kw in ({"allowed_programs": "python3"},
                   {"env_allowlist": "PATH"},
                   {"timeout_seconds": float("nan")},
                   {"timeout_seconds": -1}, {"memory_mb": -1},
                   {"cpu_seconds": True}, {"max_output_bytes": 0}):
            with self.assertRaises(ValueError, msg=str(kw)):
                SandboxPolicy(**kw)
        self.assertFalse(run_sandboxed("python3")["ok"])
        self.assertFalse(run_sandboxed(["python3", 123])["ok"])
        self.assertFalse(run_sandboxed(
            ["py", "-c", "print(1)"],
            SandboxPolicy(allowed_programs=("python3",)))["ok"])

    def test_escrow_and_shamir(self):
        with self.assertRaises(ValueError):
            shamir_split(b"ab", True, 3)
        with self.assertRaises(ValueError):
            shamir_split(b"", 2, 3)
        with self.assertRaises(ValueError):
            shamir_reconstruct([b"\x00secret"])
        with self.assertRaises(ValueError):
            shamir_reconstruct([b"\x01\x02\x03", b"\x02\x04"])
        with self.assertRaises(ValueError):
            Escrow(b"s", 2, ["h1", "h1", "h2"], expires_at=100)
        with self.assertRaises(ValueError):
            Escrow(b"s", 2, ["h1", "h2"], expires_at=float("nan"))
        esc = Escrow(b"topsecret", 2, ["h1", "h2", "h3"], expires_at=100)
        esc.approve("h1"); esc.approve("h2")
        same = {"h1": esc.share_for("h1"), "h2": esc.share_for("h1")}
        self.assertFalse(esc.reconstruct(same, now=1)["ok"])
        good = {h: esc.share_for(h) for h in ("h1", "h2")}
        self.assertFalse(esc.reconstruct(good, now=float("nan"))["ok"])
        self.assertTrue(esc.reconstruct(good, now=1)["ok"])

    def test_raft_and_transport(self):
        with self.assertRaises(ValueError):
            LoopbackTransport(b"")
        t = LoopbackTransport(b"k" * 32)
        with self.assertRaises(ValueError):
            RaftLite(["a", "a", "b"], t)
        raft, _ = RaftLite(["a", "b", "c"], t), t
        self.assertFalse(raft.elect("zzz"))
        self.assertEqual(t.drain("zzz"), [])

    def test_signing_trust_and_identity_key(self):
        with self.assertRaises(ValueError):
            ed25519_keypair(b"")
        with self.assertRaises(ValueError):
            ed25519_keypair(b"s")
        seed, public = ed25519_keypair(b"s" * 32)
        signed = sign_skill_manifest(seed, {"name": "x"})
        self.assertFalse(verify_skill_manifest(
            signed, trusted_public_hex="")["ok"])
        self.assertTrue(verify_skill_manifest(
            signed, trusted_public_hex=public.hex().upper())["ok"])
        # Identity public key (y=1): forged R=[S]B verified before.
        from modules.vessel_hardening import (
            _B, _ed_encode_point, _ed_scalarmult)
        ident = _ed_encode_point((0, 1))
        s_val = 12345
        forged = (_ed_encode_point(_ed_scalarmult(_B, s_val))
                  + s_val.to_bytes(32, "little"))
        self.assertFalse(ed25519_verify(ident, b"anything", forged))

    def test_cost_and_installer(self):
        m = CostMeter()
        for args in (("r", -1, 0, 1.0, True), ("r", 1, 0, float("nan"),
                     True), ("r", 1, 0, 1.0, "no"),
                     ("r", 1, 0, 1.0, True)):
            kw = {"price_per_1k": -1} if args[1] == 1 and args[4] is True \
                and args[3] == 1.0 else {}
            with self.assertRaises(ValueError, msg=str(args)):
                m.record(*args, **kw)
        self.assertFalse(verify_install(".", python_version="3.11")["ok"])
        self.assertFalse(verify_install(None)["ok"])


if __name__ == "__main__":
    unittest.main()
