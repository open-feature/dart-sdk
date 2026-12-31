import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import server_aot_smoke
from server_aot_smoke import (EXPECTED_CHECKS, MARKER, STEP_TIMEOUT_SECONDS, parse_result,
                              problems, run_steps)

FIXTURE = Path(__file__).resolve().parents[1]/'test/fixtures/server_aot_consumer.dart.txt'


def result(mode):
    return {'compilation': mode, 'ok': True, 'checks': [
        {'name': name, 'pass': True, 'observed': {'value': True}} for name in EXPECTED_CHECKS]}


def check(run, name):
    return next(check for check in run['checks'] if check['name'] == name)


class ParseResultTests(unittest.TestCase):
    def test_reads_the_marker_line_among_other_output(self):
        stdout = f'provider log\n{MARKER}{json.dumps(result("jit"))}\n'
        self.assertEqual(parse_result(stdout)['compilation'], 'jit')

    def test_missing_or_repeated_marker_is_rejected(self):
        line = f'{MARKER}{json.dumps(result("jit"))}\n'
        for stdout in ('', 'no result\n', line + line):
            with self.subTest(stdout=stdout):
                with self.assertRaisesRegex(ValueError, 'Expected one'):
                    parse_result(stdout)


class ParityTests(unittest.TestCase):
    def test_identical_passing_runs_have_no_problems(self):
        self.assertEqual(problems({'jit': result('jit'), 'aot': result('aot')}), [])

    def test_failing_check_is_reported_even_when_both_runs_agree(self):
        jit, aot = result('jit'), result('aot')
        for run in (jit, aot):
            run['ok'] = False
            check(run, 'clean-shutdown')['pass'] = False
        self.assertEqual(problems({'jit': jit, 'aot': aot}),
                         ['jit: clean-shutdown failed', 'aot: clean-shutdown failed'])

    def test_differing_observations_break_parity(self):
        aot = result('aot')
        check(aot, 'typed-evaluations')['observed'] = {'value': False}
        self.assertEqual(problems({'jit': result('jit'), 'aot': aot}),
                         ['typed-evaluations: VM and AOT results differ'])

    def test_missing_checks_and_runs_are_reported(self):
        aot = result('aot')
        aot['checks'].remove(check(aot, 'clean-shutdown'))
        self.assertEqual(problems({'jit': result('jit'), 'aot': aot}),
                         ['aot: clean-shutdown not reported',
                          'clean-shutdown: missing from the AOT run'])
        self.assertEqual(problems({'jit': result('jit')}), ['aot: no result'])

    def test_a_check_missing_from_both_runs_is_reported(self):
        runs = {'jit': result('jit'), 'aot': result('aot')}
        for run in runs.values():
            run['checks'].remove(check(run, 'request-context-isolation'))
        self.assertEqual(problems(runs), ['jit: request-context-isolation not reported',
                                          'aot: request-context-isolation not reported'])

    def test_a_repeated_check_cannot_hide_a_mismatch(self):
        jit = result('jit')
        jit['checks'].insert(0, dict(check(jit, 'typed-evaluations'), observed={'value': False}))
        self.assertEqual(problems({'jit': jit, 'aot': result('aot')}),
                         ['jit: typed-evaluations reported 2 times'])

    def test_expected_checks_match_the_fixture(self):
        recorded = re.findall(r"record\(\s*'([^']+)'", FIXTURE.read_text(encoding='utf-8'))
        self.assertEqual(tuple(name for name in dict.fromkeys(recorded)
                               if name != 'unexpected-exception'), EXPECTED_CHECKS)

    def test_a_run_must_report_its_own_compilation_mode(self):
        self.assertIn("aot: consumer reported compilation 'jit'",
                      problems({'jit': result('jit'), 'aot': result('jit')}))

    def test_not_ok_without_a_failing_check_is_reported(self):
        jit = result('jit')
        jit['ok'] = False
        self.assertIn('jit: consumer reported ok=False',
                      problems({'jit': jit, 'aot': result('aot')}))


class StepTests(unittest.TestCase):
    STEPS = [
        ('pub-get', ['dart', 'pub', 'get'], None),
        ('run-vm', ['dart', 'run', 'consumer.dart'], 'jit'),
        ('compile-exe', ['dart', 'compile', 'exe', 'consumer.dart'], None),
        ('run-aot', ['./consumer'], 'aot'),
    ]

    def run_with(self, exit_codes):
        """Run the steps with a fake runner; exit_codes maps a step to its code or None."""
        modes = {name: mode for name, _, mode in self.STEPS}
        calls = []

        def fake_step(name, args, cwd, out):
            calls.append(name)
            mode = modes[name]
            stdout = f'{MARKER}{json.dumps(result(mode))}\n' if mode else ''
            return {'step': name, 'exit_code': exit_codes.get(name, 0)}, stdout

        report = {'steps': [], 'results': {}, 'problems': []}
        setup_failed = run_steps(self.STEPS, None, None, report, step=fake_step)
        return setup_failed, calls, report

    def test_timed_out_setup_step_stops_before_the_aot_run(self):
        setup_failed, calls, report = self.run_with({'compile-exe': None})
        self.assertTrue(setup_failed)
        self.assertEqual(calls, ['pub-get', 'run-vm', 'compile-exe'])
        self.assertIn(f'compile-exe: did not exit within {STEP_TIMEOUT_SECONDS} s',
                      report['problems'])

    def test_failed_setup_step_stops_the_run(self):
        setup_failed, calls, report = self.run_with({'pub-get': 1})
        self.assertTrue(setup_failed)
        self.assertEqual(calls, ['pub-get'])
        self.assertEqual(report['problems'], ['pub-get: exit code 1'])

    def test_timed_out_consumer_run_still_runs_the_other_runtime(self):
        setup_failed, calls, report = self.run_with({'run-vm': None})
        self.assertFalse(setup_failed)
        self.assertEqual(calls, ['pub-get', 'run-vm', 'compile-exe', 'run-aot'])
        self.assertEqual(set(report['results']), {'jit', 'aot'})
        self.assertIn(f'run-vm: did not exit within {STEP_TIMEOUT_SECONDS} s',
                      report['problems'])


class TimeoutReportTests(unittest.TestCase):
    def test_timed_out_compile_keeps_its_output_and_still_writes_the_report(self):
        def fake_run(args, **kwargs):
            if args[1:] == ['--version']:
                return subprocess.CompletedProcess(args, 0, stdout='Dart SDK version: test\n')
            if args[1:3] == ['compile', 'exe']:
                raise subprocess.TimeoutExpired(args, kwargs['timeout'], output=bytes([226, 130]),
                                                stderr=b'compiler diagnostic')
            stdout = f'{MARKER}{json.dumps(result("jit"))}\n' if args[1:2] == ['run'] else ''
            return subprocess.CompletedProcess(args, 0, stdout=stdout, stderr='')

        with (tempfile.TemporaryDirectory() as directory,
              mock.patch.object(sys, 'argv', ['server_aot_smoke.py', '--output', directory]),
              mock.patch.object(server_aot_smoke.shutil, 'which', return_value='dart'),
              mock.patch.object(server_aot_smoke.subprocess, 'run', side_effect=fake_run),
              mock.patch.object(server_aot_smoke, 'checkout_commit', return_value=None),
              contextlib.redirect_stdout(io.StringIO())):
            self.assertEqual(server_aot_smoke.run(), 1)
            report = json.loads((Path(directory)/'aot-smoke.json').read_text(encoding='utf-8'))
            log = (Path(directory)/'aot-smoke-compile-exe.log').read_text(encoding='utf-8')
        self.assertEqual([step['step'] for step in report['steps']],
                         ['pub-get', 'analyze', 'run-vm', 'compile-exe'])
        self.assertEqual(report['problems'],
                         [f'compile-exe: did not exit within {STEP_TIMEOUT_SECONDS} s'])
        self.assertIn('--- stdout\n�\n--- stderr\ncompiler diagnostic\nTimed out after', log)


if __name__ == '__main__':
    unittest.main()
