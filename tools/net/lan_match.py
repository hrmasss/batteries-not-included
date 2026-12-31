#!/usr/bin/env python3
"""Plays a LAN match between separate copies of the game on this machine and checks it.

    tools/net/lan_match.py --copies 12 --loss 0.05 --delay 80 --host-goes dies --out <dir>

Every copy is its own process, played by a bot, talking over real sockets. Each joiner's
packets pass a little relay that loses and delays them (src/net/bad_network.gd). It checks:
every copy plays from start to result to rematch; all copies agree on the final scores; and
when the host leaves or dies, play goes on within 5 s with scores, clock and teams kept.

Writes one log per copy and report.txt to --out, and exits 1 when a check fails.
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--copies", type=int, default=12)
    p.add_argument("--loss", type=float, default=0.05, help="share of packets lost, each way")
    p.add_argument("--delay", type=float, default=80, help="ms, each way")
    p.add_argument("--jitter", type=float, default=15, help="ms on top, at random")
    p.add_argument("--stall", type=float, default=0, help="s a joiner's Wi-Fi goes deaf, every 6 to 16 s")
    p.add_argument("--length", type=float, default=60, help="match length, s (the rules allow 60 and up)")
    p.add_argument("--host-goes", choices=["stays", "leaves", "dies"], default="dies")
    p.add_argument("--at", type=float, default=25, help="s into the match when the host goes")
    p.add_argument("--matches", type=int, default=2)
    p.add_argument("--apps", type=int, default=0, help="how many joiners run the whole app, not just the network part")
    p.add_argument("--port", type=int, default=27620)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    godot = os.environ.get("GODOT", "godot")
    limit = 40 + a.length + 40 * (a.matches > 1) + 15

    procs, logs = [], []

    def start(name, args):
        log = open(os.path.join(a.out, name + ".log"), "w")
        logs.append(name)
        procs.append(subprocess.Popen([godot, "--headless", "--path", ROOT, "res://tools/net/lan_copy.tscn", "--", "--name", name,
                                       "--players", str(a.copies), "--length", str(a.length), "--matches", str(a.matches)] + args,
                                      stdout=log, stderr=subprocess.STDOUT))

    host = ["--role", "host"]
    if a.host_goes != "stays":
        host += ["--leave" if a.host_goes == "leaves" else "--die", str(a.at)]
    start("P01", host)
    port = wait_for_port(a.out, a.port)
    for i in range(2, a.copies + 1):
        start("P%02d" % i, ["--to", "127.0.0.1:%d" % port, "--loss", str(a.loss), "--delay", str(a.delay), "--jitter", str(a.jitter), "--stall", str(a.stall)]
              + (["--app"] if i <= a.apps + 1 else []))
    end = time.time() + limit
    while time.time() < end and any(x.poll() is None for x in procs):
        time.sleep(0.5)
    late = [n for n, x in zip(logs, procs) if x.poll() is None]
    for x in procs:
        if x.poll() is None:
            x.kill()
    ok, lines = check(a, {n: read(os.path.join(a.out, n + ".log")) for n in logs}, late)
    text = "\n".join(lines)
    with open(os.path.join(a.out, "report.txt"), "w") as f:
        f.write(text + "\n")
    print(text)
    return 0 if ok else 1


def wait_for_port(out, default):
    for _ in range(60):
        for e in read(os.path.join(out, "P01.log")):
            if e["ev"] == "hosting":
                return e["port"]
        time.sleep(0.25)
    return default


def read(path):
    out = []
    with open(path) as f:
        for line in f:
            if line.startswith("LAN "):
                try:
                    out.append(json.loads(line[4:]))
                except ValueError:
                    pass
    return out


def check(a, ev, late):
    lines = ["%d copies, %.0f%% loss and %.0f to %.0f ms delay each way, host %s, %.0f s match" % (
        a.copies, a.loss * 100, a.delay, a.delay + a.jitter, a.host_goes, a.length)]
    bad = []

    def say(good, text):
        lines.append(("ok    " if good else "FAIL  ") + text)
        if not good:
            bad.append(text)

    def of(n, kind):
        return [e for e in ev[n] if e["ev"] == kind]

    names = sorted(ev)
    stay = [n for n in names if a.host_goes == "stays" or n != "P01"]
    say(not late, "every copy finished by itself" + (": still running %s" % late if late else ""))
    started = [n for n in names if any(e["match"] == 1 and e["players"] == a.copies for e in of(n, "live"))]
    say(len(started) == a.copies, "%d of %d played the first match with everyone in it" % (len(started), a.copies))

    if a.host_goes != "stays":
        gone = (of("P01", "leaving") + of("P01", "dying") + [None])[0]
        # Only what came after the host went counts; a phone that lost its line earlier is told apart.
        since = gone["at"] if gone else 0.0
        back = {n: [e for e in of(n, "back") if e["at"] >= since] for n in stay}
        early = {n: e["host"] for n in stay for e in of(n, "moved") if e["at"] < since}
        if early:
            say(set(early.values()) == {"P01"}, "a bad line before that: %s, back to the same host" % ", ".join(sorted(early)))
        say(gone is not None, "the host went, with %s s on the clock" % (gone["clock"] if gone else "?"))
        say(all(back[n] for n in stay), "%d of %d were back in play" % (sum(1 for n in stay if back[n]), len(stay)))
        if gone and all(back[n] for n in stay):
            took = [back[n][0]["at"] - gone["at"] for n in stay]
            say(max(took) <= 5.0, "back in play %.2f to %.2f s after the host went (limit 5 s)" % (min(took), max(took)))
            # Each phone's first move only: at the very end the copies quit one by one and hosting moves again.
            hosts = {next((e["host"] for e in of(n, "moved") if e["at"] >= since), "nobody") for n in stay}
            say(len(hosts) == 1, "everyone has the same new host: %s" % ", ".join(sorted(hosts)))
            clocks = [back[n][0]["clock"] for n in stay]
            say(max(abs(c - gone["clock"]) for c in clocks) <= 1.5, "clock kept: %.1f s before, %.1f to %.1f s after" % (gone["clock"], min(clocks), max(clocks)))
            old = {r[0]: r for r in gone["table"] if r[1] != "P01"}
            same = 0
            for n in stay:
                new = {r[0]: r for r in back[n][0]["table"]}
                # Kills may go up between the two pictures, never down, and nobody may vanish.
                same += all(i in new and new[i][1:3] == r[1:3] and all(new[i][k] >= r[k] for k in (3, 4, 5, 6)) and new[i][3] - r[3] <= 2 for i, r in old.items())
            say(same == len(stay), "scores and teams kept on %d of %d (%d kills on the board)" % (same, len(stay), sum(r[3] for r in old.values())))
            say(all(back[n][0]["length"] == a.length and back[n][0]["mode"] == gone["mode"] for n in stay), "rules kept")

    results = {n: [e for e in of(n, "result") if e["match"] == 1] for n in stay}
    say(all(results[n] for n in stay), "%d of %d saw the first match's results" % (sum(1 for n in stay if results[n]), len(stay)))
    if all(results[n] for n in stay):
        tables = {json.dumps(sorted(r[:7] for r in results[n][0]["table"])) for n in stay}
        say(len(tables) == 1, "all copies agree on the final scores (%d kills)" % sum(r[3] for r in results[stay[0]][0]["table"]))
        say(all(results[n][0]["why"] == 0 for n in stay) or len({results[n][0]["why"] for n in stay}) == 1, "ended for the same reason everywhere")
        q = [results[n][0]["quality"] for n in stay]
        lines.append("      corrections per copy %s, biggest move to correct %.1f u a tick" % (sorted(x["fixes"] for x in q), max(x["worst_ease"] for x in q)))
        lines.append("      in %.0f kB/s, out %.0f kB/s at the busiest copy; longest frame %d ms" % (
            max(x["in"] for x in q) / a.length / 1000, max(x["out"] for x in q) / a.length / 1000, max(x["worst_frame_ms"] for x in q)))
    if a.matches > 1:
        again = [n for n in stay if any(e["match"] == 2 for e in of(n, "live"))]
        say(len(again) == len(stay), "%d of %d played the rematch" % (len(again), len(stay)))
    closed = {n: of(n, "closed")[0]["text"] for n in stay if of(n, "closed")}
    say(not closed, "nobody was thrown out" + (": %s" % closed if closed else ""))
    errors = 0
    for n in names:
        with open(os.path.join(a.out, n + ".log")) as f:
            errors += sum(1 for x in f if "SCRIPT ERROR" in x)
    say(errors == 0, "no script errors" + (": %d" % errors if errors else ""))
    lines.append("PASS" if not bad else "FAILED: %d" % len(bad))
    return not bad, lines


if __name__ == "__main__":
    sys.exit(main())
