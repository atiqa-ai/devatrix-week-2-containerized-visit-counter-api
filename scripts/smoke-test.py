#!/usr/bin/env python3
"""Integration tests against this project's local Compose stack; synthetic traffic only."""
import json
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def command(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True, stderr=subprocess.STDOUT).strip()


def compose(*args):
    return command('docker', 'compose', *args)


def request(path, method='GET'):
    try:
        with urllib.request.urlopen(urllib.request.Request(BASE + path, method=method), timeout=8) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


def expect(condition, label):
    if not condition:
        raise AssertionError(label)
    print('PASS:', label, flush=True)


def wait_for(predicate, timeout=75):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            if predicate():
                return
        except (OSError, subprocess.CalledProcessError, ValueError):
            pass
        time.sleep(2)
    raise AssertionError('Timed out waiting for service state')


def healthy(service):
    cid = compose('ps', '-q', service)
    return bool(cid) and command('docker', 'inspect', '-f', '{{.State.Health.Status}}', cid) == 'healthy'


def main():
    global BASE
    compose('config', '--quiet')
    compose('up', '-d', '--build', '--wait', '--wait-timeout', '90')
    mapping = compose('port', 'api', '5000').splitlines()[0]
    BASE = 'http://127.0.0.1:' + mapping.rsplit(':', 1)[1]
    expect(healthy('api') and healthy('redis'), 'TC-01 both containers healthy')
    expect(request('/')[0] == 200, 'TC-02 root returns 200')
    expect(request('/health') == (200, {'status': 'healthy', 'redis': 'connected'}), 'TC-03 health returns 200')
    status, body = request('/visits')
    assert status == 200
    baseline = body['visits']
    expect(request('/visits', 'POST') == (200, {'visits': baseline + 1}), 'TC-04 increment by one')
    for n in range(2, 4):
        assert request('/visits', 'POST') == (200, {'visits': baseline + n})
    expected = baseline + 3
    expect(request('/visits') == (200, {'visits': expected}), 'TC-05 accumulated count')
    compose('stop', 'redis')
    try:
        expect(request('/health') == (503, {'status': 'unhealthy', 'redis': 'unavailable'}), 'TC-06 Redis outage detected')
        expect(all(request('/visits', method) == (503, {'error': 'counter unavailable'}) for method in ('GET', 'POST')), 'TC-07 outage responses sanitized')
    finally:
        compose('start', 'redis')
    wait_for(lambda: healthy('redis'))
    expect(healthy('redis'), 'TC-08 Redis recovered')
    wait_for(lambda: healthy('api') and request('/health')[0] == 200)
    expect(request('/visits') == (200, {'visits': expected}), 'TC-09 API recovered with count intact')
    compose('restart')
    wait_for(lambda: healthy('redis') and healthy('api'))
    expect(request('/visits') == (200, {'visits': expected}), 'TC-10 count survives restart')
    compose('down')  # Deliberately retain named volume.
    compose('up', '-d', '--wait', '--wait-timeout', '90')
    expect(request('/visits') == (200, {'visits': expected}), 'TC-11 count survives container recreation')
    expect(compose('exec', '-T', 'api', 'id', '-u') == '10001', 'TC-12 non-root runtime UID')
    cid = compose('ps', '-q', 'redis')
    bindings = json.loads(command('docker', 'inspect', '-f', '{{json .HostConfig.PortBindings}}', cid))
    networks = json.loads(command('docker', 'inspect', '-f', '{{json .NetworkSettings.Networks}}', cid))
    expect(not bindings and len(networks) == 1 and all(command('docker', 'network', 'inspect', '-f', '{{.Internal}}', name) == 'true' for name in networks), 'TC-13 Redis unpublished and internal network')
    if (ROOT / '.git').exists():
        subprocess.run(['git', 'check-ignore', '-q', '.env'], cwd=ROOT, check=True)
        tracked = command('git', 'ls-files', '.env')
        expect(not tracked, 'TC-14 local .env ignored and untracked')
    else:
        print('SKIP: TC-14 initialize Git and rerun to verify ignore rules', flush=True)
    for _ in range(3):
        assert request('/health')[0] == 200
    expect(request('/visits') == (200, {'visits': expected}), 'TC-15 health checks do not increment')
    print(f'Counter before test: {baseline}; after test: {expected}', flush=True)
    print('Integration sequence completed; review any SKIP lines.', flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        # Avoid dumping raw command output or internal details into public evidence.
        print('FAIL:', type(exc).__name__, str(exc) if isinstance(exc, AssertionError) else 'inspect locally; details omitted', flush=True)
        raise SystemExit(1)
