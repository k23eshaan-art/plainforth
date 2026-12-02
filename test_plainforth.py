import unittest
from plainforth import VM, ForthError, Incomplete


class LanguageTests(unittest.TestCase):
    def test_equivalent_definitions(self):
        a, b = VM(), VM()
        self.assertEqual(a.run("define square copy top multiply end definition 7 square print top"), ["49"])
        b.run(": square dup * ;")
        self.assertEqual(a.dictionary, b.dictionary)

    def test_nested_branches_and_calls(self):
        vm = VM()
        vm.run(": sign dup 0 < if drop -1 else 0 = if 0 else 1 then then ;")
        self.assertEqual(vm.run("-8 sign 0 sign 4 sign show stack"), ["[-1 0 1]"])

    def test_failed_submission_rolls_back(self):
        vm = VM()
        vm.run("9")
        for program in [": temp 4 ; print top drop", "1 0 divide", "5 missing"]:
            with self.assertRaises(ForthError):
                vm.run(program)
            self.assertEqual(vm.stack, [9])
            self.assertEqual(vm.dictionary, {})

    def test_incomplete(self):
        for program in [":", ": square dup", "1 if 2"]:
            with self.assertRaises(Incomplete):
                VM().run(program)

    def test_operands_and_comments(self):
        vm = VM()
        self.assertEqual(vm.run("-7 3 DIVIDE \\ comment\n 5 swap top two subtract ."), ["7"])

    def test_bad_control(self):
        for program in ["else", "then", "1 if 2 else 3 else 4 then"]:
            with self.assertRaises(ForthError):
                VM().run(program)


if __name__ == "__main__":
    unittest.main()
