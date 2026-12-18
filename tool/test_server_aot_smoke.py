import copy
import json
import unittest
from server_aot_smoke import MARKER, parse_result, problems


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


if __name__ == '__main__':
    unittest.main()
