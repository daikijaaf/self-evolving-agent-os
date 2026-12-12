#!/usr/bin/env python3
"""Skill-sync gate CLI (docs/71). Stdlib only.

  --staged --message-file F   commit-msg hook mode (exit 1 blocked)
  --last N                    measure last N commits (report only)
  --last N --enforce          also exit 1 if newest code commit blocked

File enumeration is rename-aware and exact-path in both
modes (docs/79, docs/80): -z name-status, quotepath=false,
--name-status -M expanded to both paths, and the skill diff is
selected from the full -M diff, never a skill-only pathspec
(which breaks rename pairing and makes a move look like an
addition). Merge commits diff against the first parent and the
root commit uses --root; plain diff-tree shows neither.
"""
import argparse, subprocess, sys
sys.path.insert(0, "modules")
from evolution_kernel import (parse_name_status_z, skill_diff_sections,
                              skill_sync_gate, skill_sync_rate)

def git(*a):
    # quotepath=false: diff headers must carry real non-ASCII
    # paths or skill_diff_sections cannot match them (docs/80).
    return subprocess.check_output(
        ["git","-c","core.quotepath=false",*a], text=True)

def verdict(files, msg, full_diff):
    return skill_sync_gate(files, msg,
                           skill_diff=skill_diff_sections(full_diff))

def measure(n):
    rows = git("log", f"-{n}", "--format=%H%x00%B%x1e").split("\x1e")
    out = []
    for row in rows:
        if "\x00" not in row: continue
        h, msg = row.strip().split("\x00", 1)
        parents = git("rev-list", "--parents", "-n", "1", h).split()[1:]
        if len(parents) > 1:
            files = parse_name_status_z(git(
                "diff", "--name-status", "-M", "-z", parents[0], h))
            diff = git("diff", "-M", parents[0], h)
        else:
            files = parse_name_status_z(git(
                "diff-tree", "--root", "--no-commit-id",
                "--name-status", "-M", "-z", "-r", h))
            diff = git("diff-tree", "--root", "--no-commit-id",
                       "-p", "-M", "-r", h)
        r = verdict(files, msg, diff)
        if r["status"] != "no_code":
            out.append((h[:7], msg.splitlines()[0][:60], r))
    return out

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--staged", action="store_true")
    p.add_argument("--message-file")
    p.add_argument("--last", type=int)
    p.add_argument("--enforce", action="store_true")
    a = p.parse_args()
    if a.staged:
        files = parse_name_status_z(git(
            "diff", "--cached", "--name-status", "-M", "-z"))
        msg = open(a.message_file).read() if a.message_file else ""
        diff = git("diff", "--cached", "-M")
        r = verdict(files, msg, diff)
        print("skill-sync:", r)
        if not r["pass"]:
            print("Update skills/ (SKILL.md) in this commit, or add "
                  "a waiver line: Skill-sync: none - <reason>")
            return 1
        return 0
    if a.last:
        rows = measure(a.last)
        rate = skill_sync_rate([r for _,_,r in rows])
        print(f"last{a.last}:", rate)
        for h, s, r in rows:
            if r["status"] == "blocked":
                print(" blocked", h, s)
        if a.enforce and rows and not rows[0][2]["pass"]:
            print("ENFORCE FAIL: newest code commit", rows[0][0])
            return 1
        return 0
    p.error("choose --staged or --last")
if __name__ == "__main__":
    sys.exit(main())
