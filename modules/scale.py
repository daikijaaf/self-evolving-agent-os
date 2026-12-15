"""Scale-up vessel: federation, sharding, scheduling, capacity. Stdlib only.

This is the policy and simulation layer for growing one chief-of-staff
instance into many nodes, many agents, and (eventually) many owners.
Everything here is deterministic and single-process: time is injected
by the caller, there is no network transport, no consensus protocol,
and no real PKI. Those are operator infrastructure; this module
decides what the operator's infrastructure must enforce.

    from scale import NodeRegistry, ShardedLedger, capacity_plan

    reg = NodeRegistry()
    reg.register("node-a", region="ap-northeast", now=0)
    reg.heartbeat("node-a", now=5)
    print(reg.write_decision({"node-a"}, now=6, consistency="cp"))

    led = ShardedLedger(shard_count=16, node_id="node-a")
    led.append("owner:42:decision", "approve budget draft")
    print(led.verify())

    print(capacity_plan(owners=10_000)["nodes_needed"])

Honest limits are stated per class and in docs/22-scale-up-architecture.md.
In short: quorum arithmetic is not Raft, an HMAC placeholder is not a
signature scheme, k-anonymity is not differential privacy (the optional
clipped Laplace noise is, for the released sum only, if the clip and
epsilon are honoured), and a capacity formula is not a load test.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import random
import re
import unicodedata
from dataclasses import dataclass, field

def _finite(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


def _count(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) \
            or value < minimum:
        raise ValueError(f"{name} must be an int >= {minimum}")
    return value


def _name(value, name):
    # Blank or format-char-only ids are not identities: they collide
    # silently in registries and queues.
    if not isinstance(value, str) or not "".join(
            ch for ch in value
            if unicodedata.category(ch) != "Cf").strip():
        raise ValueError(f"{name} must be a non-blank string")
    return value


def _exact_bool(value, name):
    if not isinstance(value, bool):
        raise ValueError(f"{name} must be True or False")
    return value


# --------------------------------------------------------------------------
# 1. Distributed multi-node federation: registry, heartbeat, partitions
# --------------------------------------------------------------------------


@dataclass
class Node:
    node_id: str
    region: str = ""
    capacity: float = 1.0          # relative weight, operator-defined units
    roles: tuple = ()              # e.g. ("ledger", "gpu", "gateway")
    registered_at: float = 0.0
    last_heartbeat: float = 0.0
    load: float | None = None      # 0.0..1.0 self-reported, advisory only


class NodeRegistry:
    """Who exists, who is alive, and what a partition may do.

    Status is derived from heartbeat age, never stored, so a node
    cannot declare itself alive. Quorum is computed against the
    *registered* membership, not the currently-alive set: counting
    only alive nodes is how both sides of a partition convince
    themselves they hold a majority (split brain).

    Write policy is per data class, chosen by the caller:
      consistency="cp": refuse writes without a quorum of registered
        nodes reachable. Correct for money, permissions, deletions.
      consistency="ap": accept writes in any partition and flag the
        divergence risk. Correct for append-only ledgers and drafts,
        which merge later (see ShardedLedger.merge).
    """

    def __init__(self, suspect_after: float = 10.0, dead_after: float = 30.0):
        suspect_after = _finite(suspect_after, "suspect_after")
        dead_after = _finite(dead_after, "dead_after")
        if not 0 < suspect_after < dead_after:
            raise ValueError("need 0 < suspect_after < dead_after")
        self.suspect_after = suspect_after
        self.dead_after = dead_after
        self._nodes: dict[str, Node] = {}

    def register(self, node_id, region="", capacity=1.0, roles=(), now=0.0):
        _name(node_id, "node_id")
        if not isinstance(region, str):
            raise ValueError("region must be a string")
        capacity = _finite(capacity, "capacity")
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if isinstance(roles, str) or not hasattr(roles, "__iter__"):
            raise ValueError("roles must be a collection of role names")
        roles = tuple(_name(r, "role") for r in roles)
        now = _finite(now, "now")
        existing = self._nodes.get(node_id)
        if existing is not None and now < existing.last_heartbeat:
            raise ValueError("re-register clock went backwards")
        node = Node(node_id, region, capacity, roles, now, now)
        self._nodes[node_id] = node
        return node

    def deregister(self, node_id):
        """Planned removal. Shrinks the quorum denominator, so only
        call this for a node that is drained, never to 'fix' a
        partition by deleting the unreachable side."""
        self._nodes.pop(node_id, None)

    def heartbeat(self, node_id, now, load=None):
        node = self._nodes.get(node_id)
        if node is None:
            raise KeyError(f"unregistered node {node_id!r}; register first")
        now = _finite(now, "now")
        if load is not None:
            load = _finite(load, "load")
            if not 0.0 <= load <= 1.0:
                raise ValueError("load must be in [0, 1]")
        if now < node.last_heartbeat:
            raise ValueError("heartbeat clock went backwards")
        node.last_heartbeat = now
        if load is not None:
            node.load = load
        return node

    def status(self, node_id, now):
        now = _finite(now, "now")
        node = self._nodes.get(node_id)
        if node is None:
            return "unknown"
        age = now - node.last_heartbeat
        if age < 0:
            # Heartbeat stamped in the future (clock skew or a
            # backtest reading before the evidence): not alive for
            # quorum purposes, not proven dead either.
            return "suspect"
        if age <= self.suspect_after:
            return "alive"
        if age <= self.dead_after:
            return "suspect"
        return "dead"

    def alive_nodes(self, now, role=None):
        if role is not None:
            _name(role, "role")
        return [n for n in self._nodes.values()
                if self.status(n.node_id, now) == "alive"
                and (role is None or role in n.roles)]

    def summary(self, now):
        counts = {"alive": 0, "suspect": 0, "dead": 0}
        for node_id in self._nodes:
            counts[self.status(node_id, now)] += 1
        return {"registered": len(self._nodes), **counts,
                "alive_capacity": sum(n.capacity
                                      for n in self.alive_nodes(now))}

    def partition_view(self, reachable_ids, now):
        """What one side of a partition can legitimately conclude."""
        _finite(now, "now")
        if isinstance(reachable_ids, str) \
                or not hasattr(reachable_ids, "__iter__"):
            raise ValueError(
                "reachable_ids must be a collection of node ids")
        reachable_ids = [_name(i, "reachable_id")
                         for i in reachable_ids]
        reachable = {i for i in reachable_ids if i in self._nodes}
        alive_reachable = {i for i in reachable
                           if self.status(i, now) == "alive"}
        registered = len(self._nodes)
        quorum_size = registered // 2 + 1
        return {
            "registered": registered,
            "reachable": len(reachable),
            "reachable_alive": len(alive_reachable),
            "quorum_size": quorum_size,
            "has_quorum": len(alive_reachable) >= quorum_size,
            "unknown_ids": sorted(set(reachable_ids) - set(self._nodes)),
        }

    def write_decision(self, reachable_ids, now, consistency="cp"):
        view = self.partition_view(reachable_ids, now)
        if consistency == "cp":
            allowed = view["has_quorum"]
            return {"allowed": allowed, "consistency": "cp",
                    "divergence_risk": False, **view,
                    "reason": "quorum held" if allowed else
                    "no quorum of registered nodes; CP writes refused "
                    "until the partition heals or membership changes"}
        if consistency == "ap":
            return {"allowed": view["reachable_alive"] > 0,
                    "consistency": "ap",
                    "divergence_risk": not view["has_quorum"], **view,
                    "reason": "AP write accepted locally; entries must "
                    "merge on heal and conflicts quarantine, never "
                    "silently overwrite" if not view["has_quorum"]
                    else "quorum held, no divergence expected"}
        raise ValueError("consistency must be 'cp' or 'ap'")


# --------------------------------------------------------------------------
# 2. Sharded ledgers: consistent hashing, shard routing, merge
# --------------------------------------------------------------------------


def _hash_int(text: str) -> int:
    return int(hashlib.sha256(text.encode()).hexdigest(), 16)


class ConsistentHashRing:
    """Consistent hashing with virtual nodes.

    Adding or removing one node remaps roughly 1/N of keys instead of
    nearly all of them (the failure mode of hash % N). Virtual nodes
    smooth the distribution; 128 per node is a sane default, more
    vnodes means smoother balance and a larger routing table.
    """

    def __init__(self, virtual_nodes: int = 128):
        if virtual_nodes < 1:
            raise ValueError("virtual_nodes must be >= 1")
        self.virtual_nodes = virtual_nodes
        self._ring: list[tuple[int, str]] = []   # sorted (point, node)
        self._nodes: set[str] = set()

    def add_node(self, node_id):
        if node_id in self._nodes:
            return
        self._nodes.add(node_id)
        for i in range(self.virtual_nodes):
            self._ring.append((_hash_int(f"{node_id}#{i}"), node_id))
        self._ring.sort()

    def remove_node(self, node_id):
        self._nodes.discard(node_id)
        self._ring = [p for p in self._ring if p[1] != node_id]

    @property
    def nodes(self):
        return sorted(self._nodes)

    def route(self, key):
        if not self._ring:
            raise ValueError("ring is empty; add a node first")
        point = _hash_int(str(key))
        for ring_point, node_id in self._ring:
            if ring_point >= point:
                return node_id
        return self._ring[0][1]     # wrap around

    def replicas(self, key, count):
        """Next `count` distinct nodes clockwise: replica placement."""
        if count < 1:
            raise ValueError("count must be >= 1")
        if count > len(self._nodes):
            raise ValueError("cannot place more replicas than nodes")
        point = _hash_int(str(key))
        ordered = [n for p, n in self._ring if p >= point] + \
                  [n for p, n in self._ring if p < point]
        out = []
        for node_id in ordered:
            if node_id not in out:
                out.append(node_id)
                if len(out) == count:
                    return out
        return out

    def distribution(self, keys):
        counts = {n: 0 for n in self._nodes}
        for key in keys:
            counts[self.route(key)] += 1
        return counts

    def moved_fraction(self, keys, other: "ConsistentHashRing"):
        """Share of keys whose owner differs in `other` (rebalance cost)."""
        keys = list(keys)
        if not keys:
            return 0.0
        moved = sum(1 for k in keys if self.route(k) != other.route(k))
        return moved / len(keys)


@dataclass(frozen=True)
class LedgerEntry:
    entry_id: str
    shard: int
    lamport: int
    node_id: str
    key: str
    payload: str
    prev_hash: str
    hash: str

    def to_dict(self):
        return dict(self.__dict__)


def _entry_hash(entry_id, shard, lamport, node_id, key, payload, prev_hash):
    blob = "|".join([entry_id, str(shard), str(lamport), node_id, key,
                     payload, prev_hash])
    return hashlib.sha256(blob.encode()).hexdigest()


class ShardedLedger:
    """Append-only ledger split into shards by key hash.

    Each shard is a hash chain at its origin node. Entries carry a
    Lamport clock so merged order is deterministic without trusting
    wall clocks. Merge is a union by entry_id: identical entries
    deduplicate, the same entry_id with different content is a
    conflict and is quarantined (reported, never overwritten), and
    two entries extending the same prev_hash are a fork, reported by
    verify() rather than hidden. This is the AP half of the design:
    partitions keep appending, heal merges, nothing is lost silently.

    Design limit: shard_count is fixed at creation. Resharding means
    creating a new ledger and replaying, or routing shards (not keys)
    over the hash ring so nodes can be added without changing shard
    assignment. shard_owner() does the latter.
    """

    def __init__(self, shard_count=16, node_id="node-0"):
        if shard_count < 1:
            raise ValueError("shard_count must be >= 1")
        self.shard_count = shard_count
        self.node_id = node_id
        self._entries: dict[str, LedgerEntry] = {}
        self._shard_tip: dict[int, str] = {}
        self._lamport = 0
        self.conflicts: list[dict] = []

    def shard_for(self, key):
        return _hash_int(str(key)) % self.shard_count

    def shard_owner(self, key, ring: ConsistentHashRing):
        """Which node owns the shard this key routes to."""
        return ring.route(f"shard:{self.shard_for(key)}")

    def append(self, key, payload, entry_id=None, lamport=None):
        shard = self.shard_for(key)
        self._lamport = max(self._lamport + 1,
                            (lamport or 0) + 1 if lamport else 0)
        lamport = self._lamport if lamport is None else lamport
        self._lamport = max(self._lamport, lamport)
        if entry_id is None:
            entry_id = hashlib.sha256(
                f"{self.node_id}|{lamport}|{key}|{payload}".encode()
            ).hexdigest()[:24]
        existing = self._entries.get(entry_id)
        if existing is not None:
            if existing.key == key and existing.payload == payload:
                return existing          # idempotent retry
            raise ValueError(
                f"entry_id {entry_id!r} already exists with different "
                "content; refusing to overwrite an append-only ledger")
        prev_hash = self._shard_tip.get(shard, "genesis")
        entry = LedgerEntry(
            entry_id=entry_id, shard=shard, lamport=lamport,
            node_id=self.node_id, key=str(key), payload=str(payload),
            prev_hash=prev_hash,
            hash=_entry_hash(entry_id, shard, lamport, self.node_id,
                             str(key), str(payload), prev_hash))
        self._entries[entry_id] = entry
        self._shard_tip[shard] = entry.hash
        return entry

    def entries(self, shard=None):
        out = [e for e in self._entries.values()
               if shard is None or e.shard == shard]
        # Deterministic global order: Lamport, then node, then id.
        return sorted(out, key=lambda e: (e.lamport, e.node_id, e.entry_id))

    def export(self):
        return [e.to_dict() for e in self.entries()]

    def merge(self, records):
        """Union foreign entries in. Returns added/duplicates/conflicts."""
        added = duplicates = 0
        conflicts = []
        for rec in records:
            entry = LedgerEntry(**rec) if isinstance(rec, dict) else rec
            # Never trust a foreign hash: recompute before accepting.
            if entry.hash != _entry_hash(
                    entry.entry_id, entry.shard, entry.lamport,
                    entry.node_id, entry.key, entry.payload,
                    entry.prev_hash):
                conflicts.append({"entry_id": entry.entry_id,
                                  "reason": "hash mismatch; rejected"})
                continue
            existing = self._entries.get(entry.entry_id)
            if existing is None:
                self._entries[entry.entry_id] = entry
                self._lamport = max(self._lamport, entry.lamport)
                added += 1
            elif existing.hash == entry.hash:
                duplicates += 1
            else:
                conflicts.append({"entry_id": entry.entry_id,
                                  "reason": "same id, different content; "
                                  "kept local copy, quarantined foreign"})
        self.conflicts.extend(conflicts)
        return {"added": added, "duplicates": duplicates,
                "conflicts": conflicts, "total": len(self._entries)}

    def verify(self):
        forks = 0
        seen_prev: dict[tuple, str] = {}
        for e in self._entries.values():
            if e.hash != _entry_hash(e.entry_id, e.shard, e.lamport,
                                     e.node_id, e.key, e.payload,
                                     e.prev_hash):
                return {"ok": False, "broken_at": e.entry_id}
            slot = (e.shard, e.prev_hash)
            if slot in seen_prev and seen_prev[slot] != e.entry_id:
                forks += 1     # two writers extended the same tip
            seen_prev[slot] = e.entry_id
        return {"ok": True, "entries": len(self._entries), "forks": forks}


# --------------------------------------------------------------------------
# 3. Agent population scaling: autoscale policy
# --------------------------------------------------------------------------


class AutoscalePolicy:
    """Desired agent count from queue, utilisation, and latency.

    Scale up fast (one sample, short cooldown): a queue is user-facing
    latency now. Scale down slow (consecutive samples, long cooldown):
    flapping agents cost warm-up and lose in-flight context. A monthly
    budget cap, when set, clamps the ceiling and says so in reasons
    instead of silently under-provisioning.
    """

    def __init__(self, min_agents=1, max_agents=100,
                 target_queue_per_agent=5.0, target_utilization=0.7,
                 cooldown_up_s=60.0, cooldown_down_s=300.0,
                 scale_down_samples=3, max_scale_up_factor=2.0):
        _count(min_agents, "min_agents")
        _count(max_agents, "max_agents")
        _count(scale_down_samples, "scale_down_samples", 1)
        if min_agents > max_agents:
            raise ValueError("need 0 <= min_agents <= max_agents")
        if not 0 < _finite(target_utilization, "target_utilization") <= 1:
            raise ValueError("target_utilization must be in (0, 1]")
        if _finite(target_queue_per_agent, "target_queue_per_agent") <= 0:
            raise ValueError("target_queue_per_agent must be positive")
        if _finite(cooldown_up_s, "cooldown_up_s") < 0 \
                or _finite(cooldown_down_s, "cooldown_down_s") < 0:
            raise ValueError("cooldowns must be >= 0")
        if _finite(max_scale_up_factor, "max_scale_up_factor") < 1:
            raise ValueError("max_scale_up_factor must be >= 1")
        self.min_agents = min_agents
        self.max_agents = max_agents
        self.target_queue_per_agent = target_queue_per_agent
        self.target_utilization = target_utilization
        self.cooldown_up_s = cooldown_up_s
        self.cooldown_down_s = cooldown_down_s
        self.scale_down_samples = scale_down_samples
        self.max_scale_up_factor = max_scale_up_factor
        self._last_scale_at: float | None = None
        self._down_streak = 0

    def desired(self, current, queue_depth, utilization=None,
                p95_latency_ms=None, target_latency_ms=None):
        # A NaN queue is unmeasured, not low: it must refuse, never
        # start a scale-down streak (measured before this guard).
        _count(current, "current")
        if _finite(queue_depth, "queue_depth") < 0:
            raise ValueError("queue_depth must be >= 0")
        if utilization is not None \
                and _finite(utilization, "utilization") < 0:
            raise ValueError("utilization must be >= 0")
        if (p95_latency_ms is None) != (target_latency_ms is None):
            raise ValueError("latency inputs must be given as a pair")
        if p95_latency_ms is not None and (
                _finite(p95_latency_ms, "p95_latency_ms") < 0
                or _finite(target_latency_ms, "target_latency_ms") <= 0):
            raise ValueError("latency must be >= 0 with positive target")
        reasons = []
        want = self.min_agents
        if queue_depth > 0:
            by_queue = math.ceil(queue_depth / self.target_queue_per_agent)
            want = max(want, by_queue)
            reasons.append(f"queue {queue_depth} at "
                           f"{self.target_queue_per_agent}/agent "
                           f"wants {by_queue}")
        if utilization is not None and current > 0:
            by_util = math.ceil(current * utilization
                                / self.target_utilization)
            want = max(want, by_util)
            reasons.append(f"utilisation {utilization:.2f} vs target "
                           f"{self.target_utilization:.2f} wants {by_util}")
        if p95_latency_ms and target_latency_ms and current > 0 \
                and p95_latency_ms > target_latency_ms:
            by_latency = math.ceil(current * p95_latency_ms
                                   / target_latency_ms)
            want = max(want, by_latency)
            reasons.append(f"p95 {p95_latency_ms}ms over target "
                           f"{target_latency_ms}ms wants {by_latency}")
        return want, reasons

    def decide(self, now, current, queue_depth, utilization=None,
               p95_latency_ms=None, target_latency_ms=None,
               monthly_cost_per_agent=None, monthly_budget=None):
        _finite(now, "now")
        if (monthly_cost_per_agent is None) != (monthly_budget is None):
            raise ValueError("budget inputs must be given as a pair")
        if monthly_cost_per_agent is not None and (
                _finite(monthly_cost_per_agent,
                        "monthly_cost_per_agent") <= 0
                or _finite(monthly_budget, "monthly_budget") < 0):
            raise ValueError("cost must be positive, budget >= 0")
        want, reasons = self.desired(current, queue_depth, utilization,
                                     p95_latency_ms, target_latency_ms)
        ceiling = self.max_agents
        if monthly_cost_per_agent is not None:
            affordable = int(monthly_budget // monthly_cost_per_agent)
            if affordable < ceiling:
                ceiling = max(self.min_agents, affordable)
                reasons.append(f"budget caps agents at {ceiling} "
                               f"(max_agents {self.max_agents} unaffordable)")
        want = max(self.min_agents, min(want, ceiling))
        if current > 0:
            step_cap = max(current + 1,
                           math.ceil(current * self.max_scale_up_factor))
            if want > step_cap:
                reasons.append(f"scale-up step capped at {step_cap} "
                               f"({self.max_scale_up_factor}x per step)")
                want = step_cap

        action, target = "hold", current
        since = None if self._last_scale_at is None \
            else now - self._last_scale_at
        if want > current:
            self._down_streak = 0
            if since is None or since >= self.cooldown_up_s:
                action, target = "scale_up", want
            else:
                reasons.append(f"scale-up in cooldown "
                               f"({since:.0f}s < {self.cooldown_up_s:.0f}s)")
        elif want < current:
            self._down_streak += 1
            if self._down_streak < self.scale_down_samples:
                reasons.append(f"scale-down needs "
                               f"{self.scale_down_samples} consecutive "
                               f"low samples ({self._down_streak} so far)")
            elif since is not None and since < self.cooldown_down_s:
                reasons.append("scale-down in cooldown")
            else:
                action, target = "scale_down", want
                self._down_streak = 0
        else:
            self._down_streak = 0
        if action != "hold":
            self._last_scale_at = float(now)
        return {"action": action, "current": current, "desired": want,
                "target": target, "reasons": reasons}


# --------------------------------------------------------------------------
# 4. Data lake tiers: hot / warm / cold lifecycle
# --------------------------------------------------------------------------

# Illustrative list-price shape (USD per GB-month), not a quote.
# Operators must replace with their provider's current prices.
DEFAULT_TIER_RATES = {"hot": 0.023, "warm": 0.0125, "cold": 0.0036}
TIER_RETRIEVAL = {"hot": "milliseconds", "warm": "seconds",
                  "cold": "minutes to hours"}


class LifecyclePolicy:
    """Age-and-access tiering with legal hold and pinning.

    Hot: recent or frequently read. Warm: ageing, occasionally read.
    Cold: archive; cheap to keep, slow and sometimes costly to read,
    so nothing user-facing may depend on a cold read synchronously.
    A legal hold blocks deletion, not tiering. A pin blocks tiering.
    Deletion requires an explicit retention expiry; age alone never
    deletes.
    """

    def __init__(self, hot_days=30, warm_days=180, rates=None,
                 hot_accesses_30d=20, warm_accesses_30d=2):
        hot_days = _finite(hot_days, "hot_days")
        warm_days = _finite(warm_days, "warm_days")
        if not 0 < hot_days < warm_days:
            raise ValueError("need 0 < hot_days < warm_days")
        self.hot_days = hot_days
        self.warm_days = warm_days
        rates = dict(DEFAULT_TIER_RATES if rates is None else rates)
        if set(rates) != {"hot", "warm", "cold"}:
            raise ValueError("rates must have exactly hot/warm/cold")
        self.rates = {}
        for tier, rate in rates.items():
            rate = _finite(rate, f"rates[{tier!r}]")
            if rate < 0:
                raise ValueError("tier rates must be non-negative")
            self.rates[tier] = rate
        self.hot_accesses_30d = _count(hot_accesses_30d,
                                       "hot_accesses_30d")
        self.warm_accesses_30d = _count(warm_accesses_30d,
                                        "warm_accesses_30d")
        if self.hot_accesses_30d < self.warm_accesses_30d:
            raise ValueError(
                "hot_accesses_30d must be >= warm_accesses_30d")

    def tier_for(self, age_days, accesses_30d=0, pinned=False):
        age_days = _finite(age_days, "age_days")
        if age_days < 0:
            raise ValueError("age_days must be non-negative")
        accesses_30d = _count(accesses_30d, "accesses_30d")
        _exact_bool(pinned, "pinned")
        if pinned or age_days <= self.hot_days \
                or accesses_30d >= self.hot_accesses_30d:
            return "hot"
        if age_days <= self.warm_days \
                or accesses_30d >= self.warm_accesses_30d:
            return "warm"
        return "cold"

    def monthly_cost(self, size_gb, tier):
        size_gb = _finite(size_gb, "size_gb")
        if size_gb < 0:
            raise ValueError("size_gb must be non-negative")
        if tier not in self.rates:
            raise ValueError(f"unknown tier {tier!r}")
        return size_gb * self.rates[tier]

    def plan(self, objects):
        """objects: dicts with name, size_gb, age_days, current_tier,
        and optional accesses_30d, pinned, legal_hold, retention_days."""
        transitions, delete_eligible = [], []
        cost_now = cost_planned = 0.0
        tier_gb = {"hot": 0.0, "warm": 0.0, "cold": 0.0}
        if isinstance(objects, (str, dict)) \
                or not hasattr(objects, "__iter__"):
            raise ValueError("objects must be a collection of dicts")
        for obj in objects:
            if not isinstance(obj, dict):
                raise ValueError("each object must be a dict")
            _name(obj.get("name"), "name")
            size = _finite(obj.get("size_gb"), "size_gb")
            if size < 0:
                raise ValueError("size_gb must be non-negative")
            age = _finite(obj.get("age_days"), "age_days")
            current = obj.get("current_tier", "hot")
            if current not in self.rates:
                raise ValueError(f"unknown current_tier {current!r}")
            legal_hold = _exact_bool(obj.get("legal_hold", False),
                                     "legal_hold")
            retention = obj.get("retention_days")
            if retention is not None:
                retention = _finite(retention, "retention_days")
                if retention < 0:
                    raise ValueError(
                        "retention_days must be non-negative")
            target = self.tier_for(age,
                                   obj.get("accesses_30d", 0),
                                   obj.get("pinned", False))
            cost_now += self.monthly_cost(size, current)
            cost_planned += self.monthly_cost(size, target)
            tier_gb[target] += size
            if target != current:
                transitions.append({"name": obj["name"], "from": current,
                                    "to": target, "size_gb": size,
                                    "retrieval": TIER_RETRIEVAL[target]})
            if retention is not None and age > retention \
                    and not legal_hold:
                delete_eligible.append(obj["name"])
        return {"transitions": transitions,
                "delete_eligible": delete_eligible,
                "tier_gb": tier_gb,
                "monthly_cost_now_usd": round(cost_now, 4),
                "monthly_cost_planned_usd": round(cost_planned, 4),
                "monthly_saving_usd": round(cost_now - cost_planned, 4)}


# --------------------------------------------------------------------------
# 5. Compute scheduling: CPU / GPU queue with aging and backpressure
# --------------------------------------------------------------------------


@dataclass
class Worker:
    worker_id: str
    cpu: float
    gpu: int = 0


@dataclass
class Job:
    job_id: str
    owner: str
    cpu: float = 1.0
    gpu: int = 0
    priority: float = 50.0       # 0..100, higher first
    duration_s: float = 60.0
    enqueued_at: float = 0.0
    deadline: float | None = None


class ComputeScheduler:
    """Priority queue onto CPU/GPU workers, with anti-starvation aging.

    Effective priority grows while a job waits, so a steady stream of
    high-priority work cannot starve low-priority work forever.
    CPU-only jobs prefer CPU-only workers, keeping GPU capacity free
    for jobs that need it. A bounded queue gives backpressure: when
    full, submissions are rejected explicitly (the caller sheds or
    retries), never silently dropped after acceptance.
    """

    def __init__(self, max_queue=1000, aging_per_minute=1.0,
                 max_running_per_owner=None):
        self.max_queue = _count(max_queue, "max_queue", minimum=1)
        self.aging_per_minute = _finite(aging_per_minute,
                                        "aging_per_minute")
        if self.aging_per_minute < 0:
            raise ValueError(
                "aging_per_minute must be non-negative; negative "
                "aging starves the jobs it exists to protect")
        self.max_running_per_owner = (
            None if max_running_per_owner is None else
            _count(max_running_per_owner, "max_running_per_owner",
                   minimum=1))
        self._queue: list[Job] = []
        self._running: dict[str, tuple[Job, str]] = {}  # job -> (job, worker)
        self._workers: dict[str, Worker] = {}

    @staticmethod
    def _validate_worker(worker):
        if not isinstance(worker, Worker):
            raise ValueError("worker must be a Worker")
        _name(worker.worker_id, "worker_id")
        cpu = _finite(worker.cpu, "worker cpu")
        if cpu <= 0:
            raise ValueError("worker cpu must be positive")
        _count(worker.gpu, "worker gpu")

    @staticmethod
    def _validate_job(job):
        if not isinstance(job, Job):
            raise ValueError("job must be a Job")
        _name(job.job_id, "job_id")
        _name(job.owner, "owner")
        cpu = _finite(job.cpu, "job cpu")
        if cpu <= 0:
            raise ValueError("job cpu must be positive")
        _count(job.gpu, "job gpu")
        priority = _finite(job.priority, "priority")
        if not 0 <= priority <= 100:
            raise ValueError("priority must be in [0, 100]")
        duration = _finite(job.duration_s, "duration_s")
        if duration < 0:
            raise ValueError("duration_s must be non-negative")
        _finite(job.enqueued_at, "enqueued_at")
        if job.deadline is not None:
            _finite(job.deadline, "deadline")

    def add_worker(self, worker: Worker):
        self._validate_worker(worker)
        if worker.worker_id in self._workers:
            raise ValueError(
                f"duplicate worker_id {worker.worker_id!r}; "
                "overwriting capacity under running jobs is refused")
        self._workers[worker.worker_id] = worker

    def submit(self, job: Job):
        self._validate_job(job)
        if any(j.job_id == job.job_id for j in self._queue) \
                or job.job_id in self._running:
            return {"accepted": False, "reason": "duplicate job_id"}
        if len(self._queue) >= self.max_queue:
            return {"accepted": False,
                    "reason": f"queue full ({self.max_queue}); "
                              "backpressure: shed, defer, or scale"}
        self._queue.append(job)
        return {"accepted": True, "queue_depth": len(self._queue)}

    def effective_priority(self, job: Job, now):
        self._validate_job(job)
        now = _finite(now, "now")
        waited_min = max(0.0, (now - job.enqueued_at) / 60.0)
        return job.priority + self.aging_per_minute * waited_min

    def _free(self):
        free = {wid: [w.cpu, w.gpu] for wid, w in self._workers.items()}
        for job, wid in self._running.values():
            free[wid][0] -= job.cpu
            free[wid][1] -= job.gpu
        return free

    def schedule(self, now):
        now = _finite(now, "now")
        # Revalidate: dataclass fields are mutable after submit, and
        # a NaN mutated in must refuse, not silently never schedule.
        for worker in self._workers.values():
            self._validate_worker(worker)
        for job in self._queue:
            self._validate_job(job)
        free = self._free()
        running_by_owner: dict[str, int] = {}
        for job, _ in self._running.values():
            running_by_owner[job.owner] = \
                running_by_owner.get(job.owner, 0) + 1
        ordered = sorted(
            self._queue,
            key=lambda j: (-self.effective_priority(j, now),
                           j.deadline if j.deadline is not None
                           else float("inf"), j.enqueued_at, j.job_id))
        assignments, waiting = [], []
        for job in ordered:
            if self.max_running_per_owner is not None and \
                    running_by_owner.get(job.owner, 0) \
                    >= self.max_running_per_owner:
                waiting.append({"job_id": job.job_id,
                                "reason": "per-owner running cap"})
                continue
            # Prefer the least-GPU worker that fits, so GPU workers
            # stay available for GPU jobs.
            candidates = sorted(
                (wid for wid, (cpu, gpu) in free.items()
                 if cpu >= job.cpu and gpu >= job.gpu),
                key=lambda wid: (self._workers[wid].gpu, wid))
            if not candidates:
                reason = "no GPU capacity" if job.gpu > 0 and not any(
                    gpu >= job.gpu for _, gpu in free.values()) \
                    else "no worker with enough free capacity"
                waiting.append({"job_id": job.job_id, "reason": reason})
                continue
            wid = candidates[0]
            free[wid][0] -= job.cpu
            free[wid][1] -= job.gpu
            self._running[job.job_id] = (job, wid)
            running_by_owner[job.owner] = \
                running_by_owner.get(job.owner, 0) + 1
            assignments.append({
                "job_id": job.job_id, "worker_id": wid,
                "effective_priority": round(
                    self.effective_priority(job, now), 2),
                "deadline_missed": bool(job.deadline is not None
                                        and now + job.duration_s
                                        > job.deadline)})
        assigned = {a["job_id"] for a in assignments}
        self._queue = [j for j in self._queue if j.job_id not in assigned]
        return {"assignments": assignments, "waiting": waiting,
                "queue_depth": len(self._queue),
                "running": len(self._running)}

    def complete(self, job_id):
        """Free a finished (or failed) job's capacity."""
        return self._running.pop(job_id, None) is not None

    def queue_depth(self):
        return len(self._queue)


# --------------------------------------------------------------------------
# 6. Skill marketplace / registry federation
# --------------------------------------------------------------------------

TRUST_TIERS = ("unverified", "community", "verified", "official")
HIGH_RISK_PERMISSIONS = {"spending", "external_sending", "credentials",
                         "filesystem_write", "network_egress", "shell"}
_VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")


def manifest_digest(manifest: dict) -> str:
    """Digest over canonical JSON, excluding signature fields."""
    body = {k: v for k, v in manifest.items()
            if k not in ("signature", "digest")}
    blob = json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


def sign_manifest(manifest: dict, secret: str) -> str:
    """PLACEHOLDER signing: HMAC with a shared secret.

    This proves the metadata shape and the verification gate, nothing
    more. A shared secret cannot identify a publisher to third
    parties; production needs asymmetric signatures (e.g. Ed25519)
    with publisher keys pinned in a trust store, plus transparency
    logging. Do not ship this as 'signed skills'.
    """
    return hmac.new(secret.encode(), manifest_digest(manifest).encode(),
                    hashlib.sha256).hexdigest()


def verify_manifest(manifest: dict, signature: str, secret: str) -> bool:
    return bool(signature) and hmac.compare_digest(
        sign_manifest(manifest, secret), signature)


class SkillRegistry:
    """Federated skill metadata with trust tiers and a permission gate.

    A manifest claims a trust tier; the claim only counts when the
    signature verifies against a secret this registry trusts for that
    publisher. Unsigned or badly signed manifests are downgraded to
    "unverified" rather than rejected outright, so discovery still
    works while installation stays gated. Federation merges metadata
    from peer registries: identical entries deduplicate, the same
    name+version with a different digest is quarantined as a conflict
    (possible tampering or a republished artifact), and yanks
    propagate. High-risk permissions require verified tier or above,
    whatever the installer granted.
    """

    def __init__(self, publisher_secrets: dict | None = None,
                 min_trust: str = "community"):
        if min_trust not in TRUST_TIERS:
            raise ValueError(f"min_trust must be one of {TRUST_TIERS}")
        self.publisher_secrets = dict(publisher_secrets or {})
        self.min_trust = min_trust
        self._skills: dict[tuple, dict] = {}   # (name, version) -> record
        self.quarantine: list[dict] = []

    def _validate(self, manifest):
        for field_name in ("name", "version", "publisher"):
            if not manifest.get(field_name):
                raise ValueError(f"manifest missing {field_name}")
        if not _VERSION_RE.match(str(manifest["version"])):
            raise ValueError("version must be MAJOR.MINOR.PATCH")
        if manifest.get("trust_tier", "unverified") not in TRUST_TIERS:
            raise ValueError(f"trust_tier must be one of {TRUST_TIERS}")

    def publish(self, manifest: dict, signature: str | None = None):
        self._validate(manifest)
        claimed = manifest.get("trust_tier", "unverified")
        secret = self.publisher_secrets.get(manifest["publisher"])
        verified = bool(secret) and verify_manifest(
            manifest, signature or "", secret)
        record = {
            "name": manifest["name"], "version": manifest["version"],
            "publisher": manifest["publisher"],
            "description": manifest.get("description", ""),
            "permissions": sorted(manifest.get("permissions", [])),
            "digest": manifest_digest(manifest),
            "claimed_trust": claimed,
            "effective_trust": claimed if verified else "unverified",
            "signature_verified": verified,
            "yanked": False, "yank_reason": "",
        }
        key = (record["name"], record["version"])
        existing = self._skills.get(key)
        if existing and existing["digest"] != record["digest"]:
            self.quarantine.append({**record, "reason":
                                    "same name+version, different digest"})
            return {"accepted": False, "reason": "digest conflict; "
                    "quarantined, existing record kept", **record}
        self._skills[key] = record
        return {"accepted": True, **record}

    def yank(self, name, version, reason=""):
        record = self._skills.get((name, version))
        if record is None:
            raise KeyError(f"{name} {version} not in registry")
        record["yanked"] = True
        record["yank_reason"] = reason
        return record

    def get(self, name, version=None):
        if version:
            return self._skills.get((name, version))
        versions = [r for (n, _), r in self._skills.items() if n == name
                    and not r["yanked"]]
        if not versions:
            return None
        return max(versions,
                   key=lambda r: tuple(int(p)
                                       for p in r["version"].split(".")))

    def search(self, query=""):
        q = query.lower()
        return [r for r in self._skills.values() if not r["yanked"]
                and (q in r["name"].lower()
                     or q in r["description"].lower())]

    def install_decision(self, name, version=None,
                         granted_permissions=()):
        record = self.get(name, version)
        if record is None:
            return {"allowed": False, "reason": "not found or yanked"}
        if TRUST_TIERS.index(record["effective_trust"]) \
                < TRUST_TIERS.index(self.min_trust):
            return {"allowed": False, "record": record,
                    "reason": f"trust {record['effective_trust']} below "
                              f"required {self.min_trust}"}
        wanted = set(record["permissions"])
        ungranted = sorted(wanted - set(granted_permissions))
        if ungranted:
            return {"allowed": False, "record": record,
                    "reason": f"permissions not granted: {ungranted}"}
        risky = sorted(wanted & HIGH_RISK_PERMISSIONS)
        if risky and TRUST_TIERS.index(record["effective_trust"]) \
                < TRUST_TIERS.index("verified"):
            return {"allowed": False, "record": record,
                    "reason": f"high-risk permissions {risky} require "
                              "verified trust or above"}
        return {"allowed": True, "record": record,
                "reason": "trust and permissions satisfied"}

    def federate(self, other: "SkillRegistry"):
        """Merge a peer registry's metadata into this one."""
        added = duplicates = 0
        conflicts = []
        for key, record in other._skills.items():
            existing = self._skills.get(key)
            if existing is None:
                self._skills[key] = dict(record)
                added += 1
            elif existing["digest"] == record["digest"]:
                duplicates += 1
                if record["yanked"] and not existing["yanked"]:
                    existing["yanked"] = True     # yanks propagate
                    existing["yank_reason"] = record["yank_reason"]
            else:
                conflicts.append({"name": key[0], "version": key[1],
                                  "reason": "digest differs across "
                                  "registries; local record kept"})
                self.quarantine.append({**record, "reason":
                                        "federation digest conflict"})
        return {"added": added, "duplicates": duplicates,
                "conflicts": conflicts, "total": len(self._skills)}


# --------------------------------------------------------------------------
# 7. Cross-owner anonymised learning: consent gate, aggregate only
# --------------------------------------------------------------------------

_CONTRIBUTION_FIELDS = {"owner", "metric", "value", "count", "ts"}


def _canon_consent_id(value, name):
    # Identity is canonical: "alice", " Alice " and fullwidth spellings
    # are one owner; respelling must not inflate the k-anonymity count.
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a non-empty string")
    text = unicodedata.normalize("NFKC", value)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    text = " ".join(text.casefold().split())
    if not text:
        raise ValueError(f"{name} must be a non-empty string")
    return text


def _finite_number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


class ConsentGate:
    """Aggregate-only learning across owners, behind explicit consent.

    Rules, all enforced before any number leaves:
      * Consent is per owner, per scope, with expiry; revocation
        removes that owner's contributions from future releases.
      * Contributions are allowlisted aggregates (metric, value,
        count). A record carrying raw fields (text, ids, timestamps
        beyond the bucket) is rejected, not scrubbed.
      * Release requires at least k distinct consenting owners
        (k-anonymity threshold) and no single owner dominating the
        total, which would let others back out that owner's value.
      * Output contains no per-owner values, ever.
      * Optional Laplace noise over per-owner-clipped sums gives a
        differential-privacy guarantee for the released sum when
        epsilon and the clip are honoured and releases are budgeted.
        Without noise this is k-anonymity only, which does not stop
        differencing attacks across overlapping releases; the release
        log exists so an operator can audit that.

    Limit: contributions are stored per owner inside this process so
    revocation can work. That means the operator can see them.
    Secure aggregation (owners submit shares no single party can
    read) is design-only here and required before real cross-owner
    deployment.
    """

    def __init__(self, k=25, max_dominance=0.5, clip_value=None):
        if isinstance(k, bool) or not isinstance(k, int) or k < 2:
            raise ValueError("k must be an int >= 2; k=1 is not anonymisation")
        max_dominance = _finite_number(max_dominance, "max_dominance")
        if not 0 < max_dominance <= 1:
            raise ValueError("max_dominance must be in (0, 1]")
        if clip_value is not None:
            clip_value = _finite_number(clip_value, "clip_value")
            if clip_value <= 0:
                raise ValueError("clip_value must be positive")
        self.k = k
        self.max_dominance = max_dominance
        self.clip_value = clip_value
        self._consent: dict[str, dict] = {}       # owner -> {scope: expiry}
        self._contributions: list[dict] = []
        self.release_log: list[dict] = []

    def grant(self, owner, scopes=("aggregate_learning",),
              expires_at=None):
        owner = _canon_consent_id(owner, "owner")
        if isinstance(scopes, (str, bytes)) or scopes is None:
            raise ValueError("scopes must be a collection of scope names")
        scopes = [_canon_consent_id(scope, "scope") for scope in scopes]
        if not scopes:
            raise ValueError("scopes must not be empty")
        if expires_at is not None:
            expires_at = _finite_number(expires_at, "expires_at")
        entry = self._consent.setdefault(owner, {})
        for scope in scopes:
            entry[scope] = expires_at
        return {"owner": owner, "scopes": sorted(entry)}

    def revoke(self, owner, scope="aggregate_learning"):
        owner = _canon_consent_id(owner, "owner")
        scope = _canon_consent_id(scope, "scope")
        entry = self._consent.get(owner, {})
        entry.pop(scope, None)
        return {"owner": owner, "scopes": sorted(entry)}

    def _consented(self, owner, scope, now):
        entry = self._consent.get(owner, {})
        if scope not in entry:
            return False
        expiry = entry[scope]
        return expiry is None or now <= expiry

    def contribute(self, owner, metric, value, count=1, now=0.0,
                   scope="aggregate_learning"):
        owner = _canon_consent_id(owner, "owner")
        metric = _canon_consent_id(metric, "metric")
        scope = _canon_consent_id(scope, "scope")
        now = _finite_number(now, "now")
        if not self._consented(owner, scope, now):
            return {"accepted": False,
                    "reason": "no live consent for this scope"}
        # NaN/inf passed the old < 0 check and released as NaN/inf sums
        # with the dominance guard silently bypassed.
        if isinstance(value, bool) or not isinstance(value, (int, float)) \
                or not math.isfinite(value) or value < 0 \
                or isinstance(count, bool) or not isinstance(count, int) \
                or count <= 0:
            return {"accepted": False,
                    "reason": "value must be finite >= 0 and count a positive int"}
        self._contributions.append(
            {"owner": owner, "metric": metric, "value": float(value),
             "count": int(count), "ts": now, "scope": scope})
        return {"accepted": True}

    def contribute_record(self, record: dict, now=0.0,
                          scope="aggregate_learning"):
        """Dict entry point with a strict field allowlist."""
        if not isinstance(record, dict) or not {"owner", "metric", "value"} <= set(record):
            return {"accepted": False,
                    "reason": "record needs owner, metric and value"}
        extra = set(record) - _CONTRIBUTION_FIELDS
        if extra:
            return {"accepted": False,
                    "reason": f"raw fields not allowed in aggregate "
                              f"learning: {sorted(extra)}"}
        return self.contribute(record["owner"], record["metric"],
                               record["value"], record.get("count", 1),
                               now=now, scope=scope)

    def release(self, metric, now=0.0, scope="aggregate_learning",
                epsilon=None, seed=None):
        metric = _canon_consent_id(metric, "metric")
        scope = _canon_consent_id(scope, "scope")
        now = _finite_number(now, "now")
        # Revalidate: post-construction mutation must not reopen the gate.
        if isinstance(self.k, bool) or not isinstance(self.k, int) or self.k < 2:
            raise ValueError("k must be an int >= 2")
        if self.clip_value is not None and _finite_number(
                self.clip_value, "clip_value") <= 0:
            raise ValueError("clip_value must be positive")
        if epsilon is not None:
            if self.clip_value is None:
                raise ValueError("differential privacy needs clip_value "
                                 "to bound sensitivity")
            epsilon = _finite_number(epsilon, "epsilon")
            if epsilon <= 0:
                raise ValueError("epsilon must be positive")
        per_owner: dict[str, list] = {}
        for c in self._contributions:
            if c["metric"] != metric or c["scope"] != scope:
                continue
            if not self._consented(c["owner"], scope, now):
                continue            # revoked or expired since contributing
            slot = per_owner.setdefault(c["owner"], [0.0, 0])
            slot[0] += c["value"]
            slot[1] += c["count"]
        owners = len(per_owner)
        if owners < self.k:
            result = {"released": False, "metric": metric,
                      "reason": f"only {owners} consenting owners; "
                                f"k-anonymity threshold is {self.k}"}
            self.release_log.append(result)
            return result
        clipped = {}
        for owner, (value, count) in per_owner.items():
            if self.clip_value is not None:
                value = min(value, self.clip_value)
            clipped[owner] = (value, count)
        total_value = sum(v for v, _ in clipped.values())
        total_count = sum(c for _, c in clipped.values())
        if total_value > 0:
            dominance = max(v for v, _ in clipped.values()) / total_value
            if dominance > self.max_dominance:
                result = {"released": False, "metric": metric,
                          "reason": f"one owner contributes "
                                    f"{dominance:.0%} of the total "
                                    f"(limit {self.max_dominance:.0%}); "
                                    "release would leak that owner"}
                self.release_log.append(result)
                return result
        released_value = total_value
        noise_scale = None
        if epsilon is not None:
            noise_scale = self.clip_value / epsilon
            rng = random.Random(seed)
            # Laplace via difference of two exponentials.
            released_value += (rng.expovariate(1.0 / noise_scale)
                               - rng.expovariate(1.0 / noise_scale))
        result = {"released": True, "metric": metric, "owners": owners,
                  "total_count": total_count,
                  "sum": round(released_value, 4),
                  "mean": round(released_value / total_count, 4)
                  if total_count else None,
                  "k": self.k, "epsilon": epsilon,
                  "noise_scale": noise_scale}
        self.release_log.append(result)
        return result


# --------------------------------------------------------------------------
# 8. Capacity planning calculator
# --------------------------------------------------------------------------


def capacity_plan(owners, agents_per_owner=5, tasks_per_agent_day=40,
                  avg_task_seconds=120.0, peak_factor=3.0,
                  tokens_per_task=8_000, ledger_entries_per_task=6,
                  bytes_per_entry=512, retention_days=365,
                  replication=3, agents_per_node=50, headroom=0.3,
                  hot_days=30, warm_days=180,
                  node_monthly_usd=None, token_price_per_million_usd=None,
                  tier_rates=None):
    """Order-of-magnitude sizing from first principles.

    Concurrency uses Little's law (concurrent = arrival rate x
    duration) at peak, because averages hide the hour that breaks
    you. Storage splits retained ledger bytes across hot/warm/cold
    by age band and multiplies by the replication factor. Every
    input is a lever the operator must measure; the defaults are
    illustrative, and the output is a planning estimate, not a load
    test result.
    """
    # Every lever is a claim input: bool/NaN/negative values produced
    # fractional agents and negative monthly totals before this guard.
    _count(owners, "owners", 1)
    _count(replication, "replication", 1)
    for _name, _val in (("agents_per_owner", agents_per_owner),
                        ("tasks_per_agent_day", tasks_per_agent_day),
                        ("avg_task_seconds", avg_task_seconds),
                        ("bytes_per_entry", bytes_per_entry),
                        ("retention_days", retention_days),
                        ("agents_per_node", agents_per_node)):
        if _finite(_val, _name) <= 0:
            raise ValueError(f"{_name} must be positive")
    if _finite(peak_factor, "peak_factor") < 1:
        raise ValueError("peak_factor must be >= 1 (peak, not average)")
    for _name, _val in (("tokens_per_task", tokens_per_task),
                        ("ledger_entries_per_task",
                         ledger_entries_per_task),
                        ("headroom", headroom)):
        if _finite(_val, _name) < 0:
            raise ValueError(f"{_name} must be >= 0")
    if not 0 < _finite(hot_days, "hot_days") \
            < _finite(warm_days, "warm_days"):
        raise ValueError("need 0 < hot_days < warm_days")
    for _name, _val in (("node_monthly_usd", node_monthly_usd),
                        ("token_price_per_million_usd",
                         token_price_per_million_usd)):
        if _val is not None and _finite(_val, _name) < 0:
            raise ValueError(f"{_name} must be >= 0")
    if tier_rates is not None:
        if not isinstance(tier_rates, dict) \
                or set(tier_rates) != {"hot", "warm", "cold"}:
            raise ValueError("tier_rates needs exactly hot/warm/cold")
        for _tier, _rate in tier_rates.items():
            if _finite(_rate, f"tier_rates[{_tier}]") < 0:
                raise ValueError("tier rates must be >= 0")
    agents = owners * agents_per_owner
    tasks_day = agents * tasks_per_agent_day
    avg_tps = tasks_day / 86_400
    peak_tps = avg_tps * peak_factor
    concurrent_peak = peak_tps * avg_task_seconds
    nodes_by_agents = math.ceil(agents / agents_per_node
                                * (1 + headroom))
    nodes_by_concurrency = math.ceil(concurrent_peak / agents_per_node
                                     * (1 + headroom))
    nodes = max(nodes_by_agents, nodes_by_concurrency, 3)  # quorum floor

    ledger_gb_day = (tasks_day * ledger_entries_per_task
                     * bytes_per_entry / 1e9)
    retained_gb = ledger_gb_day * retention_days * replication
    hot_frac = min(hot_days, retention_days) / retention_days
    warm_frac = max(0, min(warm_days, retention_days) - hot_days) \
        / retention_days
    cold_frac = max(0.0, 1.0 - hot_frac - warm_frac)
    tier_gb = {"hot": retained_gb * hot_frac,
               "warm": retained_gb * warm_frac,
               "cold": retained_gb * cold_frac}
    rates = dict(tier_rates or DEFAULT_TIER_RATES)
    storage_monthly = sum(tier_gb[t] * rates[t] for t in tier_gb)

    tokens_day = tasks_day * tokens_per_task
    plan = {
        "owners": owners,
        "agents": agents,
        "tasks_per_day": tasks_day,
        "avg_tasks_per_second": round(avg_tps, 2),
        "peak_tasks_per_second": round(peak_tps, 2),
        "concurrent_tasks_peak": round(concurrent_peak, 1),
        "nodes_needed": nodes,
        "nodes_by_agents": nodes_by_agents,
        "nodes_by_concurrency": nodes_by_concurrency,
        "ledger_gb_per_day": round(ledger_gb_day, 3),
        "retained_gb_replicated": round(retained_gb, 1),
        "tier_gb": {t: round(v, 1) for t, v in tier_gb.items()},
        "storage_monthly_usd": round(storage_monthly, 2),
        "tokens_per_day": tokens_day,
        "tokens_per_month": tokens_day * 30,
        "heartbeat_msgs_per_second": nodes,  # 1/node/s assumption
        "assumptions": {
            "agents_per_owner": agents_per_owner,
            "tasks_per_agent_day": tasks_per_agent_day,
            "avg_task_seconds": avg_task_seconds,
            "peak_factor": peak_factor,
            "tokens_per_task": tokens_per_task,
            "ledger_entries_per_task": ledger_entries_per_task,
            "bytes_per_entry": bytes_per_entry,
            "retention_days": retention_days,
            "replication": replication,
            "agents_per_node": agents_per_node,
            "headroom": headroom,
        },
    }
    monthly = storage_monthly
    if node_monthly_usd is not None:
        plan["nodes_monthly_usd"] = round(nodes * node_monthly_usd, 2)
        monthly += nodes * node_monthly_usd
    if token_price_per_million_usd is not None:
        plan["tokens_monthly_usd"] = round(
            plan["tokens_per_month"] / 1e6
            * token_price_per_million_usd, 2)
        monthly += plan["tokens_monthly_usd"]
    plan["monthly_total_usd"] = round(monthly, 2)
    return plan


def scenario_table(**overrides):
    """Pilot / growth / scale rows under one assumption set."""
    rows = []
    for name, owners in (("pilot", 100), ("growth", 10_000),
                         ("scale", 1_000_000)):
        plan = capacity_plan(owners=owners, **overrides)
        rows.append({"scenario": name, **plan})
    return rows


if __name__ == "__main__":
    for row in scenario_table(node_monthly_usd=200,
                              token_price_per_million_usd=3.0):
        print(row["scenario"], "owners", row["owners"],
              "agents", row["agents"], "nodes", row["nodes_needed"],
              "peak_tps", row["peak_tasks_per_second"],
              "retained_gb", row["retained_gb_replicated"],
              "monthly_usd", row["monthly_total_usd"])
