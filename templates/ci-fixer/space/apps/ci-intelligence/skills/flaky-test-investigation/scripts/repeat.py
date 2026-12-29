"""Run one test command repeatedly from the same state and measure how often it fails.

Usage: python3 -I repeat.py --runs 20 [--timeout 300] [--budget 1200] [--baseline 7/20] [--env KEY=VALUE]
                            [--out DIR] -- COMMAND [ARG ...]

Prints JSON: runs, failures, timeouts, distinct failure signatures, durations and, with --baseline, how likely
the observed passes would be if the failure rate had not changed. The command runs without a shell.
"""

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

NOISE = re.compile(r'0x[0-9a-f]+|\b\d+(\.\d+)?(ms|s)\b|\b\d{4}-\d\d-\d\d[T ][\d:.]+Z?\b|/tmp/\S+|:\d+:\d+|\b\d+\b', re.I)
FAILURE = re.compile(r'error|fail|assert|expected|traceback|exception|panic|timeout|timed out', re.I)


def signature(output):
    """A stable fingerprint of the first failure lines, ignoring numbers, addresses, times and temp paths."""
    lines = [line.strip() for line in output.splitlines() if FAILURE.search(line)][:3]
    text = NOISE.sub('#', '\n'.join(lines))[:600]
    return hashlib.sha256(text.encode()).hexdigest()[:10], text


def miss_chance(rate, runs):
    """Probability that `runs` independent runs all pass at the given failure rate."""
    return (1 - rate) ** runs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runs', type=int, default=20)
    parser.add_argument('--timeout', type=float, default=300, help='Seconds per run')
    parser.add_argument('--budget', type=float, default=1800, help='Total seconds; stops early when spent')
    parser.add_argument('--baseline', help='Failures before the fix as K/N, such as 7/20')
    parser.add_argument('--env', action='append', default=[], help='KEY=VALUE for this run, such as TZ=UTC')
    parser.add_argument('--out', help='Directory for the output tail of each failed run')
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command or not 1 <= args.runs <= 1000:
        sys.exit('Give 1-1000 --runs and a command after --')
    env = dict(os.environ)
    for item in args.env:
        key, sep, value = item.partition('=')
        if not sep or not re.fullmatch(r'[A-Z_][A-Z0-9_]*', key):
            sys.exit(f'Invalid --env {item}')
        env[key] = value
    out = Path(args.out) if args.out else None
    if out:
        out.mkdir(parents=True, exist_ok=True)

    started = time.monotonic()
    results, signatures = [], {}
    for index in range(1, args.runs + 1):
        if time.monotonic() - started > args.budget:
            break
        begin = time.monotonic()
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env,
                                   start_new_session=True)
        try:
            output, _ = process.communicate(timeout=args.timeout)
            code, timed_out = process.returncode, False
        except subprocess.TimeoutExpired:
            # Stop the whole process group so a hung test server cannot leak into the next run.
            os.killpg(process.pid, signal.SIGKILL)
            output, _ = process.communicate()
            code, timed_out = None, True
        text = output.decode('utf-8', errors='replace')
        result = {'run': index, 'exit': code, 'timedOut': timed_out, 'seconds': round(time.monotonic() - begin, 2)}
        if timed_out or code != 0:
            key, lines = signature(text) if not timed_out else ('timeout', 'timed out')
            result['signature'] = key
            entry = signatures.setdefault(key, {'count': 0, 'firstRun': index, 'lines': lines})
            entry['count'] += 1
            if out:
                (out / f'run-{index:03}.log').write_text(text[-20000:])
        results.append(result)

    completed = len(results)
    failures = sum(1 for result in results if result['exit'] != 0)
    report = {
        'command': command, 'env': args.env, 'runsRequested': args.runs, 'runsCompleted': completed,
        'failures': failures, 'timeouts': sum(1 for result in results if result['timedOut']),
        'failureRate': round(failures / completed, 4) if completed else None,
        'signatures': signatures, 'seconds': [result['seconds'] for result in results],
        'stoppedByBudget': completed < args.runs,
    }
    if args.baseline:
        match = re.fullmatch(r'(\d+)/(\d+)', args.baseline)
        if not match or int(match.group(2)) == 0 or int(match.group(1)) > int(match.group(2)):
            sys.exit('Use --baseline K/N')
        rate = int(match.group(1)) / int(match.group(2))
        report['baseline'] = {'failures': int(match.group(1)), 'runs': int(match.group(2)), 'rate': round(rate, 4)}
        if failures == 0 and completed and rate > 0:
            # How often an unchanged test would still have passed every run by chance.
            report['baseline']['chanceUnchanged'] = round(miss_chance(rate, completed), 6)
            report['baseline']['runsFor95'] = math.ceil(math.log(0.05) / math.log(1 - rate)) if rate < 1 else 1
    print(json.dumps(report, indent=1))
    sys.exit(0 if completed else 2)


if __name__ == '__main__':
    main()
