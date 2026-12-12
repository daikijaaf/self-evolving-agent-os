#!/usr/bin/env python3
"""Skill-sync gate CLI (docs/71). Stdlib only.

  --staged --message-file F   commit-msg hook mode (exit 1 blocked)
  --last N                    measure last N commits (report only)
  --last N --enforce          also exit 1 if newest code commit blocked
"""
import argparse, subprocess, sys
sys.path.insert(0, "modules")
from evolution_kernel import (is_skill_file, skill_sync_gate,
                              skill_sync_rate)

def git(*a):
    return subprocess.check_output(["git",*a], text=True)

def skill_files(files):
    # Same predicate as the gate (docs/78): a local copy here is
    # how the diff selection and the verdict drift apart.
    return [f for f in files if is_skill_file(f)]

def measure(n):
    rows = git("log", f"-{n}", "--format=%H%x00%B%x1e").split("\x1e")
    out = []
    for row in rows:
        if "\x00" not in row: continue
        h, msg = row.strip().split("\x00", 1)
        files = git("diff-tree","--no-commit-id","--name-only","-r",h).splitlines()
        sf = skill_files(files)
        diff = (git("diff-tree","--no-commit-id","-p","-r",h,"--",*sf)
                if sf else "")
        r = skill_sync_gate(files, msg, skill_diff=diff)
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
        files = git("diff","--cached","--name-only").splitlines()
        msg = open(a.message_file).read() if a.message_file else ""
        sf = skill_files(files)
        diff = git("diff","--cached","--",*sf) if sf else ""
        r = skill_sync_gate(files, msg, skill_diff=diff)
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
