"""Validate one evidence record against the schema and check it against a revision.

Strict by design: a record that claims more than its fields prove is invalid, and
malformed input is rejected, never crashed on.
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

SCHEMA = 'ren-security-evidence/1'
KINDS = {'exploit-run', 'test-run', 'environment-setup', 'external-validation'}
OBSERVED_BY = {'runtime-execution', 'ai-reasoning', 'static-analysis', 'external-report'}
OUTCOMES = {'impact-confirmed', 'impact-not-demonstrated', 'insufficient-evidence', 'error', 'skipped',
            'passed', 'failed', 'not-checked'}
ACTORS = {'verify', 'fixer', 'scanner', 'owner', 'external'}
ISO = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})')
SHA256 = re.compile(r'[0-9a-f]{64}')
REVISION = re.compile(r'[0-9a-f]{40}(?:[0-9a-f]{24})?')
RUN_ID = re.compile(r'[A-Za-z0-9._:-]{1,100}')
USER_ID = re.compile(r'^usr_[A-Za-z0-9]{10,30}$')
SECRET_PATTERNS = (re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
                   re.compile(r'AKIA[0-9A-Z]{16}'),
                   re.compile(r'gh[pousr]_[A-Za-z0-9]{20,}'),
                   re.compile(r'(?i)authorization["\']?\s*[:=]\s*["\']?bearer\s+[A-Za-z0-9._+/-]{8,}'))
SECRET_HEADER = re.compile(r'^(authorization|proxy-authorization|cookie|x-api-.*|x-auth-.*|x-csrf-.*|x-session.*)$', re.IGNORECASE)


def instant(value):
    try:
        return datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except (TypeError, ValueError):
        return None


def secret_material(value):
    if not isinstance(value, str):
        return False
    return any(pattern.search(value) for pattern in SECRET_PATTERNS)


def walk_secrets(value, found):
    if isinstance(value, str):
        if secret_material(value):
            found.append('possible unredacted credential material')
    elif isinstance(value, list):
        for item in value:
            walk_secrets(item, found)
    elif isinstance(value, dict):
        for item in value.values():
            walk_secrets(item, found)


def validate(record, commit, finding=None):
    """Return (issues, warnings); a nonempty issues list means the record is not usable."""
    issues, warnings = [], []
    try:
        require = lambda condition, message: None if condition else issues.append(message)
        require(isinstance(record, dict), 'the record must be an object')
        if issues:
            return issues, warnings
        require(record.get('schema') == SCHEMA, f'the record must use schema {SCHEMA}')
        require(isinstance(record.get('kind'), str) and record['kind'] in KINDS, f'kind must be one of {sorted(KINDS)}')
        require(isinstance(record.get('observedBy'), str) and record['observedBy'] in OBSERVED_BY,
                f'observedBy must be one of {sorted(OBSERVED_BY)}')
        require(record.get('sanitized') is True, 'the record must be marked sanitized')
        require(isinstance(record.get('finding'), str) and 0 < len(record['finding']) <= 200,
                'the record needs a finding fingerprint')
        require(isinstance(record.get('revision'), str) and REVISION.fullmatch(record['revision']),
                'the record needs a full revision')
        require(isinstance(record.get('runId'), str) and RUN_ID.fullmatch(record['runId']),
                'the record needs a runId')
        require(record.get('actor') in ACTORS, 'unknown actor')
        require(isinstance(record.get('status'), str) and record['status'] in ('complete', 'incomplete'),
                'status must be complete or incomplete')
        started, finished = instant(record.get('startedAt')), instant(record.get('finishedAt'))
        require(started is not None, 'startedAt must be an ISO timestamp')
        require(finished is not None, 'finishedAt must be an ISO timestamp')
        if started is not None and finished is not None:
            require(finished >= started, 'finishedAt must not precede startedAt')
        outcome = record.get('outcome')
        require(outcome is None or (isinstance(outcome, str) and outcome in OUTCOMES),
                f'outcome must be one of {sorted(OUTCOMES)}')
        require(record['kind'] not in ('exploit-run', 'test-run') or isinstance(outcome, str) and outcome in OUTCOMES,
                'exploit and test runs need a known outcome')

        observed = record.get('observedBy')
        if outcome == 'impact-confirmed':
            require(record['status'] == 'complete',
                    'an incomplete run cannot claim impact-confirmed')
        if observed == 'runtime-execution':
            require(record['kind'] == 'exploit-run', 'runtime observations come from exploit runs')
            environment = record.get('environment')
            require(isinstance(environment, dict) and environment.get('type') == 'disposable-sandbox',
                    'runtime observations need a disposable-sandbox environment')
            require(isinstance(environment, dict) and environment.get('instance') == 'started',
                    'runtime confirmation requires an instance started by the helper')
            require(isinstance(environment, dict) and environment.get('isolation') == 'network-namespace',
                    'runtime confirmation requires network-namespace isolation')
            approval = record.get('approval')
            require(isinstance(approval, dict), 'runtime confirmation needs the plan approval block')
            if isinstance(approval, dict):
                require(isinstance(approval.get('approver'), str) and USER_ID.fullmatch(approval['approver']),
                        'approval.approver must be a Ren user id')
                require(isinstance(approval.get('taskId'), str) and 0 < len(approval['taskId']) <= 128,
                        'approval.taskId must name the approving task')
                require(isinstance(approval.get('decidedAt'), str) and ISO.fullmatch(approval['decidedAt']),
                        'approval.decidedAt must be an ISO timestamp')
        if record.get('outcome') == 'impact-confirmed' and observed not in ('runtime-execution', 'external-report'):
            require(False, 'impact-confirmed requires a runtime execution or external observation, never reasoning')
        if observed == 'external-report':
            provenance = record.get('provenance')
            require(isinstance(provenance, dict) and isinstance(provenance.get('reference'), str)
                    and provenance['reference'], 'external observations need a provenance reference')
            require(isinstance(provenance, dict) and instant(provenance.get('receivedAt')) is not None,
                    'external observations need a receivedAt timestamp')
        if record['kind'] == 'external-validation':
            provenance = record.get('provenance')
            require(isinstance(provenance, dict) and isinstance(provenance.get('reference'), str)
                    and provenance['reference'], 'external evidence needs a provenance reference')

        fix_validated = record.get('fixValidated')
        if fix_validated is not None:
            require(isinstance(fix_validated, bool), 'fixValidated must be a boolean')
            if fix_validated is True:
                require(record['kind'] == 'exploit-run' and observed == 'runtime-execution',
                        'fix validation claims come only from runtime exploit runs')
                require(record['status'] == 'complete', 'an incomplete run cannot claim fixValidated')
                transition = record.get('transition')
                baseline = transition.get('baseline', {}).get('outcome') if isinstance(transition, dict) else None
                candidate = transition.get('candidate', {}).get('outcome') if isinstance(transition, dict) else None
                baseline_status = transition.get('baseline', {}).get('status') if isinstance(transition, dict) else None
                candidate_status = transition.get('candidate', {}).get('status') if isinstance(transition, dict) else None
                require(isinstance(record.get('patch'), dict) and SHA256.fullmatch(str(record['patch'].get('sha256') or '')),
                        'fixValidated requires the candidate patch digest')
                require(baseline == 'impact-confirmed' and candidate == 'impact-not-demonstrated',
                        'fixValidated requires a baseline impact-confirmed to candidate impact-not-demonstrated transition')
                require(baseline_status == 'complete' and candidate_status == 'complete',
                        'fixValidated requires both runs to have completed')

        artifacts = record.get('artifacts')
        require(artifacts is None or isinstance(artifacts, list), 'artifacts must be a list')
        if isinstance(artifacts, list):
            for artifact in artifacts:
                if not isinstance(artifact, dict) or not isinstance(artifact.get('name'), str) or not artifact['name']:
                    issues.append('each artifact needs a name')
                    continue
                digest = artifact.get('sha256')
                require(isinstance(digest, str) and SHA256.fullmatch(digest), f'artifact {artifact["name"]} needs a sha256 checksum')
                path = artifact.get('path')
                if isinstance(digest, str) and SHA256.fullmatch(digest) and isinstance(path, str) and path:
                    location = Path(path)
                    if location.is_file():
                        digest_of = hashlib.sha256()
                        with location.open('rb') as handle:
                            # The whole artifact is hashed, streaming in chunks: size never weakens the check.
                            for chunk in iter(lambda: handle.read(1024 * 1024), b''):
                                digest_of.update(chunk)
                        require(digest_of.hexdigest() == digest,
                                f'artifact {artifact["name"]} does not match its checksum')
                    else:
                        warnings.append(f'artifact {artifact["name"]} is not present for checksum verification')

        steps = record.get('steps')
        require(steps is None or (isinstance(steps, list) and all(isinstance(step, dict) for step in steps)),
                'steps must be a list of objects')
        if record['kind'] == 'exploit-run' and isinstance(steps, list):
            # Credential-ish headers may only ever carry redaction markers, never literals.
            for step in steps:
                headers = step.get('request', {}).get('headers') if isinstance(step.get('request'), dict) else None
                if isinstance(headers, dict):
                    for header, value in headers.items():
                        if isinstance(header, str) and SECRET_HEADER.fullmatch(header):
                            require(isinstance(value, str) and value.startswith('<redacted'),
                                    f'credential header {header} holds an unredacted literal')
        walk_secrets(record, issues)
        if commit and record.get('revision') != commit:
            issues.append(f'stale: recorded against {record.get("revision")}, not {commit}')
        if finding and record.get('finding') != finding:
            issues.append(f'the record belongs to finding {record.get("finding")}')
        return issues, warnings
    except Exception:  # malformed input is rejected, never crashed on
        return ['the record is malformed and could not be validated'], warnings


def main():
    argv = sys.argv[1:]
    if argv and argv[0] == 'validate':
        argv = argv[1:]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('record', type=Path)
    parser.add_argument('--commit', required=True)
    parser.add_argument('--finding')
    args = parser.parse_args(argv)
    if not REVISION.fullmatch(args.commit):
        parser.error('Use a full Git revision')
    try:
        record = json.loads(args.record.read_text('utf8'))
    except (OSError, json.JSONDecodeError, UnicodeError):
        record = None
    issues, warnings = validate(record, args.commit, args.finding)
    verdict = 'invalid' if any(not issue.startswith(('stale:', 'the record belongs')) for issue in issues) \
        else 'stale' if issues else 'valid'
    print(json.dumps({'status': verdict, 'revision': record.get('revision') if isinstance(record, dict) else None,
                      'observedBy': record.get('observedBy') if isinstance(record, dict) else None,
                      'outcome': record.get('outcome') if isinstance(record, dict) else None,
                      'issues': issues, 'warnings': warnings}))
    return 0 if verdict == 'valid' else 1


if __name__ == '__main__':
    raise SystemExit(main())
