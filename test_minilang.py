import unittest

from minilang_compiler import compile_source, CompilerError


class MiniLangTests(unittest.TestCase):
    def test_variable_output(self):
        _, _, output = compile_source('let age = 20;\nprint(age);')
        self.assertEqual(output, ["20"])

    def test_function_call(self):
        source = '''
        function add(a, b) {
            return a + b;
        }
        print(add(10, 20));
        '''
        _, _, output = compile_source(source)
        self.assertEqual(output, ["30"])

    def test_if_else(self):
        source = '''
        let score = 75;
        if (score >= 50) {
            print("Pass");
        } else {
            print("Fail");
        }
        '''
        _, _, output = compile_source(source)
        self.assertEqual(output, ["Pass"])

    def test_while_loop(self):
        source = '''
        let i = 1;
        while (i <= 3) {
            print(i);
            i = i + 1;
        }
        '''
        _, _, output = compile_source(source)
        self.assertEqual(output, ["1", "2", "3"])

    def test_undefined_variable(self):
        with self.assertRaisesRegex(CompilerError, "Undefined variable"):
            compile_source("print(total);")

    def test_missing_semicolon(self):
        with self.assertRaisesRegex(CompilerError, "Expected ';'"):
            compile_source("let x = 10")

    def test_invalid_assignment_operator(self):
        with self.assertRaisesRegex(CompilerError, "Expected '='"):
            compile_source("let x + 10;")

    def test_division_by_zero(self):
        with self.assertRaisesRegex(CompilerError, "Division by zero"):
            compile_source("print(10 / 0);")


if __name__ == "__main__":
    unittest.main()
