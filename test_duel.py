import unittest

from duel import search


class SearchTests(unittest.TestCase):
    def test_demo_reduces_to_one_negative_value(self):
        calls = []

        def compare(case):
            calls.append(tuple(case))
            return [max(case), max(0, max(case))]

        result = search(compare)
        self.assertEqual(result["original"], [-7, -4, -9])
        self.assertEqual(result["reduced"], [-1])
        self.assertEqual(result["outputs"], [-1, 0])
        self.assertEqual(result["comparisons"], len(calls))
        self.assertEqual(len(set(calls)), len(calls))

    def test_duplicate_inputs_run_once_per_search(self):
        for _ in range(2):
            calls = []

            def agree(case):
                calls.append(tuple(case))
                return ["ok", "ok"]

            result = search(agree, [[42], [42], [42, 42]])
            self.assertEqual(calls.count((42,)), 1)
            self.assertIn((42, 42), calls)
            self.assertEqual(result["comparisons"], len(set(calls)))
            self.assertNotIn("reduced", result)

    def test_extra_case_keeps_order_and_is_not_mutated(self):
        original = [9, 4]
        result = search(lambda a: [a == [9, 4], False], [[4, 9], original])
        self.assertEqual(result["reduced"], [9, 4])
        self.assertEqual(original, [9, 4])
