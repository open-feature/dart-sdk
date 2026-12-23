import copy
import json
import unittest
from server_aot_smoke import MARKER, STEP_TIMEOUT_SECONDS, parse_result, problems, run_steps


def result(mode, checks=None):
    return {'compilation': mode, 'ok': True, 'checks': copy.deepcopy(checks or [
        {'name': 'typed-evaluations', 'pass': True, 'observed': {'value': True}},
        {'name': 'clean-shutdown', 'pass': True, 'observed': {'shutdownCalls': 1}},
    ])}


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
            run['checks'][1]['pass'] = False
        self.assertEqual(problems({'jit': jit, 'aot': aot}),
                         ['jit: clean-shutdown failed', 'aot: clean-shutdown failed'])

    def test_differing_observations_break_parity(self):
        aot = result('aot')
        aot['checks'][0]['observed'] = {'value': False}
        self.assertEqual(problems({'jit': result('jit'), 'aot': aot}),
                         ['typed-evaluations: VM and AOT results differ'])

    def test_missing_checks_and_runs_are_reported(self):
        aot = result('aot')
        del aot['checks'][1]
        self.assertEqual(problems({'jit': result('jit'), 'aot': aot}),
                         ['clean-shutdown: missing from the AOT run'])
        self.assertEqual(problems({'jit': result('jit')}), ['aot: no result'])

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


if __name__ == '__main__':
    unittest.main()
