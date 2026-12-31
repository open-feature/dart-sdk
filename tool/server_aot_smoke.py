"""Run one provider-neutral server consumer on the Dart VM and as an AOT executable.

Both runs must pass every check and report identical results. The consumer must
also exit by itself after shutdown. Evidence is written to
build/server-conformance/aot-smoke/.
"""
from pathlib import Path
import argparse
import json
import os
import platform
import shutil
import subprocess
import tempfile

MARKER = 'AOT_SMOKE_RESULT '
STEP_TIMEOUT_SECONDS = 300
# The checks the consumer records, in order. Each run must report each one exactly once.
EXPECTED_CHECKS = (
    'typed-evaluations',
    'defaults',
    'request-context-isolation',
    'invocation-context-precedence',
    'provider-errors-and-timeouts',
    'clean-shutdown',
    'bounded-shutdown-of-stuck-provider',
    'dispose',
)


def parse_result(stdout):
    """Return the single result payload a consumer printed."""
    payloads = [line[len(MARKER):] for line in stdout.splitlines() if line.startswith(MARKER)]
    if len(payloads) != 1:
        raise ValueError(f'Expected one {MARKER.strip()} line, found {len(payloads)}')
    return json.loads(payloads[0])


def problems(results):
    """Describe why the VM and AOT results are not both complete, passing and identical."""
    found = []
    for mode in ('jit', 'aot'):
        result = results.get(mode)
        if result is None:
            found.append(f'{mode}: no result')
            continue
        if result.get('compilation') != mode:
            found.append(f"{mode}: consumer reported compilation {result.get('compilation')!r}")
        checks = result.get('checks') or []
        names = [check.get('name') for check in checks]
        if not checks:
            found.append(f'{mode}: no checks reported')
        else:
            found.extend(f'{mode}: {name} not reported'
                         for name in EXPECTED_CHECKS if name not in names)
        # A repeated name would let the comparison below see only its last result.
        found.extend(f'{mode}: {name} reported {names.count(name)} times'
                     for name in dict.fromkeys(names) if names.count(name) > 1)
        found.extend(f"{mode}: {check.get('name')} failed"
                     for check in checks if check.get('pass') is not True)
        if result.get('ok') is not True and all(check.get('pass') is True for check in checks):
            found.append(f'{mode}: consumer reported ok={result.get("ok")!r}')
    if 'jit' in results and 'aot' in results:
        jit = {check.get('name'): check for check in results['jit'].get('checks') or []}
        aot = {check.get('name'): check for check in results['aot'].get('checks') or []}
        found.extend(f'{name}: missing from the AOT run' for name in jit if name not in aot)
        found.extend(f'{name}: missing from the VM run' for name in aot if name not in jit)
        found.extend(f'{name}: VM and AOT results differ'
                     for name in jit if name in aot and jit[name] != aot[name])
    return found


def as_text(output):
    """Return captured output as text that ends with a newline, if there is any.

    Output cut off by a timeout arrives as bytes and can end mid-character, so
    bytes that are not valid UTF-8 are replaced instead of raising.
    """
    if isinstance(output, bytes):
        output = output.decode('utf-8', errors='replace')
    if output and not output.endswith('\n'):
        output += '\n'
    return output or ''


def run_step(name, args, cwd, out):
    """Run one command, keep its log and return the record and its stdout."""
    shown = [Path(args[0]).name, *args[1:]]
    try:
        result = subprocess.run(args, cwd=cwd, encoding='utf-8', errors='replace',
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                timeout=STEP_TIMEOUT_SECONDS)
        exit_code = result.returncode
        stdout, stderr = as_text(result.stdout), as_text(result.stderr)
    except subprocess.TimeoutExpired as error:
        # Keep what the step printed before it was stopped, including its diagnostics.
        exit_code, stdout = None, as_text(error.stdout)
        stderr = as_text(error.stderr) + (
            f'Timed out after {STEP_TIMEOUT_SECONDS} s: did the process exit after shutdown?\n')
    log = f'aot-smoke-{name}.log'
    (out/log).write_text(f'$ {" ".join(shown)}\n--- stdout\n{stdout}--- stderr\n{stderr}',
                         encoding='utf-8')
    return {'step': name, 'command': shown, 'exit_code': exit_code, 'log': log}, stdout


def run_steps(steps, cwd, out, report, step=run_step):
    """Run the steps in order and return whether a setup step failed.

    A setup step that fails or times out stops the run, because later steps need
    its output. A consumer run that fails or times out still lets the other run go.
    """
    for name, args, mode in steps:
        record, stdout = step(name, args, cwd, out)
        report['steps'].append(record)
        if mode is not None:
            try:
                report['results'][mode] = parse_result(stdout)
            except ValueError as error:
                report['problems'].append(f'{name}: {error}')
        if record['exit_code'] is None:
            report['problems'].append(f'{name}: did not exit within {STEP_TIMEOUT_SECONDS} s')
        elif record['exit_code'] != 0:
            report['problems'].append(f"{name}: exit code {record['exit_code']}")
        else:
            continue
        if mode is None:
            return True
    return False


def checkout_commit(root):
    try:
        return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root,
                                       encoding='utf-8', stderr=subprocess.DEVNULL).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='build/server-conformance/aot-smoke')
    options = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    out = Path(options.output).resolve()
    out.mkdir(parents=True, exist_ok=True)
    dart = shutil.which('dart')
    if dart is None:
        raise SystemExit('dart is not on PATH')
    version = subprocess.run([dart, '--version'], encoding='utf-8', stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, check=True).stdout.strip()
    report = {
        'tested_commit': checkout_commit(root),
        'pr_head_sha': os.environ.get('PR_HEAD_SHA') or None,
        'dart_version': version,
        'platform': platform.platform(),
        'machine': platform.machine(),
        'steps': [],
        'results': {},
        'problems': [],
    }
    fixture = (root/'test/fixtures/server_aot_consumer.dart.txt').read_text(encoding='utf-8')
    executable = 'consumer.exe' if os.name == 'nt' else 'consumer'
    with tempfile.TemporaryDirectory(prefix='openfeature-aot-') as directory:
        cwd = Path(directory)
        package = (root/'packages/openfeature_dart_server_sdk').as_posix()
        (cwd/'pubspec.yaml').write_text(
            'name: aot_consumer_fixture\npublish_to: none\nenvironment:\n  sdk: ^3.12.2\n'
            f'dependencies:\n  openfeature_dart_server_sdk:\n    path: {package}\n', encoding='utf-8')
        (cwd/'consumer.dart').write_text(fixture, encoding='utf-8')
        steps = [
            ('pub-get', [dart, 'pub', 'get'], None),
            ('analyze', [dart, 'analyze', '--fatal-infos'], None),
            ('run-vm', [dart, 'run', 'consumer.dart'], 'jit'),
            ('compile-exe', [dart, 'compile', 'exe', 'consumer.dart', '-o', executable], None),
            ('run-aot', [str(cwd/executable)], 'aot'),
        ]
        setup_failed = run_steps(steps, cwd, out, report)
    if not setup_failed:
        report['problems'].extend(problems(report['results']))
    (out/'aot-smoke.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    if report['problems']:
        print('VM/AOT consumer smoke test failed:')
        for problem in report['problems']:
            print(f'  - {problem}')
        return 1
    checks = len(report['results']['jit']['checks'])
    print(f'VM and AOT consumer: {checks} checks passed with identical results ({version}).')
    return 0


if __name__ == '__main__':
    raise SystemExit(run())
