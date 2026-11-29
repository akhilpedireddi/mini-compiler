import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json
import re


class CompilerError(Exception):
    pass


class Lexer:
    KEYWORDS = {
        "let": "LET",
        "print": "PRINT",
        "if": "IF",
        "else": "ELSE",
        "while": "WHILE",
        "function": "FUNCTION",
        "return": "RETURN",
        "true": "TRUE",
        "false": "FALSE",
    }

    def __init__(self, source):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1

    def peek(self):
        return self.source[self.pos] if self.pos < len(self.source) else "\0"

    def advance(self):
        char = self.peek()
        self.pos += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def error(self, message):
        raise CompilerError(
            f"Lexical Error at {self.line}:{self.column}: {message}"
        )

    def tokenize(self):
        tokens = []
        while self.peek() != "\0":
            char = self.peek()

            if char.isspace():
                self.advance()
                continue

            if char == "/" and self.source[self.pos:self.pos + 2] == "//":
                while self.peek() not in ("\0", "\n"):
                    self.advance()
                continue

            start_line = self.line
            start_column = self.column

            if char.isdigit():
                value = ""
                while self.peek().isdigit():
                    value += self.advance()
                if self.peek() == "." and (
                    self.pos + 1 < len(self.source)
                    and self.source[self.pos + 1].isdigit()
                ):
                    value += self.advance()
                    while self.peek().isdigit():
                        value += self.advance()
                tokens.append({
                    "type": "NUMBER", "value": float(value) if "." in value else int(value),
                    "line": start_line, "column": start_column
                })
                continue

            if char.isalpha() or char == "_":
                value = ""
                while self.peek().isalnum() or self.peek() == "_":
                    value += self.advance()
                tokens.append({
                    "type": self.KEYWORDS.get(value, "IDENTIFIER"),
                    "value": value,
                    "line": start_line,
                    "column": start_column,
                })
                continue

            if char in ('"', "'"):
                quote = self.advance()
                value = ""
                while self.peek() not in ("\0", quote):
                    if self.peek() == "\n":
                        self.error("Unterminated string")
                    if self.peek() == "\\":
                        self.advance()
                        escaped = self.advance()
                        value += {
                            "n": "\n", "t": "\t", "\\": "\\",
                            '"': '"', "'": "'"
                        }.get(escaped, escaped)
                    else:
                        value += self.advance()
                if self.peek() != quote:
                    self.error("Unterminated string")
                self.advance()
                tokens.append({
                    "type": "STRING", "value": value,
                    "line": start_line, "column": start_column
                })
                continue

            two_char = self.source[self.pos:self.pos + 2]
            if two_char in ("==", "!=", "<=", ">=", "&&", "||"):
                self.advance()
                self.advance()
                tokens.append({
                    "type": "OPERATOR", "value": two_char,
                    "line": start_line, "column": start_column
                })
                continue

            char = self.advance()
            token_types = {
                "(": "LPAREN", ")": "RPAREN", "{": "LBRACE", "}": "RBRACE",
                ";": "SEMICOLON", ",": "COMMA",
            }
            if char in "+-*/%=<>!":
                tokens.append({
                    "type": "OPERATOR", "value": char,
                    "line": start_line, "column": start_column
                })
            elif char in token_types:
                tokens.append({
                    "type": token_types[char], "value": char,
                    "line": start_line, "column": start_column
                })
            else:
                self.error(f"Unexpected character '{char}'")

        tokens.append({
            "type": "EOF", "value": "", "line": self.line, "column": self.column
        })
        return tokens


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos]

    def advance(self):
        token = self.tokens[self.pos]
        self.pos += 1
        return token

    def match(self, token_type):
        if self.peek()["type"] == token_type:
            return self.advance()
        return None

    def expect(self, token_type, description):
        token = self.peek()
        if token["type"] != token_type:
            raise CompilerError(
                f"Syntax Error at {token['line']}:{token['column']}: "
                f"Expected {description}"
            )
        return self.advance()

    def parse(self):
        body = []
        while self.peek()["type"] != "EOF":
            body.append(self.statement())
        return {"type": "Program", "body": body}

    def statement(self):
        if self.match("LET"):
            return self.variable_declaration()
        if self.match("IF"):
            return self.if_statement()
        if self.match("WHILE"):
            return self.while_statement()
        if self.match("FUNCTION"):
            return self.function_declaration()
        if self.match("RETURN"):
            return self.return_statement()
        if self.peek()["type"] == "PRINT":
            return self.print_statement()
        if self.peek()["type"] == "LBRACE":
            return self.block()
        return self.expression_statement()

    def variable_declaration(self):
        name = self.expect("IDENTIFIER", "variable name")["value"]
        equals = self.expect("OPERATOR", "'='")
        if equals["value"] != "=":
            raise CompilerError(
                f"Syntax Error at {equals['line']}:{equals['column']}: "
                "Expected '='"
            )
        value = self.expression()
        self.expect("SEMICOLON", "';'")
        return {"type": "VariableDeclaration", "name": name, "value": value}

    def if_statement(self):
        self.expect("LPAREN", "'('")
        test = self.expression()
        self.expect("RPAREN", "')'")
        consequent = self.block()
        alternate = None
        if self.match("ELSE"):
            alternate = self.block()
        return {
            "type": "IfStatement", "test": test,
            "consequent": consequent, "alternate": alternate
        }

    def while_statement(self):
        self.expect("LPAREN", "'('")
        test = self.expression()
        self.expect("RPAREN", "')'")
        return {
            "type": "WhileStatement",
            "test": test,
            "body": self.block(),
        }

    def function_declaration(self):
        name = self.expect("IDENTIFIER", "function name")["value"]
        self.expect("LPAREN", "'('")
        params = []
        if self.peek()["type"] != "RPAREN":
            params.append(self.expect("IDENTIFIER", "parameter")["value"])
            while self.match("COMMA"):
                params.append(self.expect("IDENTIFIER", "parameter")["value"])
        self.expect("RPAREN", "')'")
        return {
            "type": "FunctionDeclaration",
            "name": name,
            "params": params,
            "body": self.block(),
        }

    def return_statement(self):
        value = self.expression()
        self.expect("SEMICOLON", "';'")
        return {"type": "ReturnStatement", "value": value}

    def print_statement(self):
        self.advance()
        self.expect("LPAREN", "'('")
        argument = self.expression()
        self.expect("RPAREN", "')'")
        self.expect("SEMICOLON", "';'")
        return {"type": "PrintStatement", "argument": argument}

    def block(self):
        self.expect("LBRACE", "'{'")
        body = []
        while self.peek()["type"] not in ("RBRACE", "EOF"):
            body.append(self.statement())
        self.expect("RBRACE", "'}'")
        return {"type": "BlockStatement", "body": body}

    def expression_statement(self):
        expression = self.expression()
        self.expect("SEMICOLON", "';'")
        return {"type": "ExpressionStatement", "expression": expression}

    def expression(self):
        return self.assignment()

    def assignment(self):
        left = self.logical_or()
        if (
            left["type"] == "Identifier"
            and self.peek()["type"] == "OPERATOR"
            and self.peek()["value"] == "="
        ):
            self.advance()
            return {
                "type": "AssignmentExpression",
                "name": left["name"],
                "value": self.assignment(),
            }
        return left

    def logical_or(self):
        left = self.logical_and()
        while self.peek()["value"] == "||":
            operator = self.advance()["value"]
            left = {
                "type": "BinaryExpression", "operator": operator,
                "left": left, "right": self.logical_and()
            }
        return left

    def logical_and(self):
        left = self.equality()
        while self.peek()["value"] == "&&":
            operator = self.advance()["value"]
            left = {
                "type": "BinaryExpression", "operator": operator,
                "left": left, "right": self.equality()
            }
        return left

    def equality(self):
        left = self.comparison()
        while self.peek()["value"] in ("==", "!=", "<", ">", "<=", ">="):
            operator = self.advance()["value"]
            left = {
                "type": "BinaryExpression", "operator": operator,
                "left": left, "right": self.comparison()
            }
        return left

    def comparison(self):
        left = self.term()
        while self.peek()["value"] in ("+", "-"):
            operator = self.advance()["value"]
            left = {
                "type": "BinaryExpression", "operator": operator,
                "left": left, "right": self.term()
            }
        return left

    def term(self):
        left = self.unary()
        while self.peek()["value"] in ("*", "/", "%"):
            operator = self.advance()["value"]
            left = {
                "type": "BinaryExpression", "operator": operator,
                "left": left, "right": self.unary()
            }
        return left

    def unary(self):
        if self.peek()["value"] in ("!", "-"):
            operator = self.advance()["value"]
            return {
                "type": "UnaryExpression",
                "operator": operator,
                "argument": self.unary(),
            }
        return self.primary()

    def primary(self):
        token = self.peek()
        if self.match("NUMBER"):
            return {"type": "Literal", "value": token["value"]}
        if self.match("STRING"):
            return {"type": "Literal", "value": token["value"]}
        if self.match("TRUE"):
            return {"type": "Literal", "value": True}
        if self.match("FALSE"):
            return {"type": "Literal", "value": False}
        if self.match("IDENTIFIER"):
            name = token["value"]
            if self.match("LPAREN"):
                arguments = []
                if self.peek()["type"] != "RPAREN":
                    arguments.append(self.expression())
                    while self.match("COMMA"):
                        arguments.append(self.expression())
                self.expect("RPAREN", "')'")
                return {
                    "type": "CallExpression",
                    "name": name,
                    "arguments": arguments,
                }
            return {"type": "Identifier", "name": name}
        if self.match("LPAREN"):
            value = self.expression()
            self.expect("RPAREN", "')'")
            return value
        raise CompilerError(
            f"Syntax Error at {token['line']}:{token['column']}: "
            f"Unexpected token '{token['value']}'"
        )


class Environment:
    def __init__(self, parent=None):
        self.parent = parent
        self.values = {}

    def define(self, name, value):
        self.values[name] = value

    def get(self, name):
        if name in self.values:
            return self.values[name]
        if self.parent:
            return self.parent.get(name)
        raise CompilerError(f"Semantic Error: Undefined variable '{name}'")

    def set(self, name, value):
        if name in self.values:
            self.values[name] = value
            return
        if self.parent:
            self.parent.set(name, value)
            return
        raise CompilerError(f"Semantic Error: Undefined variable '{name}'")


class Interpreter:
    def __init__(self):
        self.output = []

    def execute(self, ast):
        globals_env = Environment()
        self.execute_block(ast["body"], globals_env)

    def execute_block(self, statements, env):
        for statement in statements:
            result = self.execute_statement(statement, env)
            if result and result.get("returning"):
                return result
        return None

    def execute_statement(self, node, env):
        node_type = node["type"]
        if node_type == "VariableDeclaration":
            env.define(node["name"], self.evaluate(node["value"], env))
        elif node_type == "AssignmentExpression":
            value = self.evaluate(node["value"], env)
            env.set(node["name"], value)
        elif node_type == "PrintStatement":
            value = self.evaluate(node["argument"], env)
            self.output.append(str(value).lower() if isinstance(value, bool) else str(value))
        elif node_type == "ExpressionStatement":
            self.evaluate(node["expression"], env)
        elif node_type == "BlockStatement":
            self.execute_block(node["body"], env)
        elif node_type == "IfStatement":
            if self.evaluate(node["test"], env):
                self.execute_block(node["consequent"]["body"], Environment(env))
            elif node["alternate"]:
                self.execute_block(node["alternate"]["body"], Environment(env))
        elif node_type == "WhileStatement":
            while self.evaluate(node["test"], env):
                self.execute_block(node["body"]["body"], Environment(env))
        elif node_type == "FunctionDeclaration":
            env.define(node["name"], {
                "params": node["params"],
                "body": node["body"],
                "closure": env,
            })
        elif node_type == "ReturnStatement":
            return {
                "returning": True,
                "value": self.evaluate(node["value"], env),
            }
        else:
            raise CompilerError(f"Internal Error: Unknown statement {node_type}")
        return None

    def evaluate(self, node, env):
        node_type = node["type"]
        if node_type == "Literal":
            return node["value"]
        if node_type == "Identifier":
            return env.get(node["name"])
        if node_type == "AssignmentExpression":
            value = self.evaluate(node["value"], env)
            env.set(node["name"], value)
            return value
        if node_type == "UnaryExpression":
            value = self.evaluate(node["argument"], env)
            if node["operator"] == "!":
                return not value
            if node["operator"] == "-":
                return -value
        if node_type == "BinaryExpression":
            left = self.evaluate(node["left"], env)
            right = self.evaluate(node["right"], env)
            operator = node["operator"]
            if operator == "+": return left + right
            if operator == "-": return left - right
            if operator == "*": return left * right
            if operator == "/":
                if right == 0:
                    raise CompilerError("Runtime Error: Division by zero")
                return left / right
            if operator == "%": return left % right
            if operator == "==": return left == right
            if operator == "!=": return left != right
            if operator == "<": return left < right
            if operator == ">": return left > right
            if operator == "<=": return left <= right
            if operator == ">=": return left >= right
            if operator == "&&": return bool(left and right)
            if operator == "||": return bool(left or right)
        if node_type == "CallExpression":
            function = env.get(node["name"])
            if not isinstance(function, dict) or "params" not in function:
                raise CompilerError(
                    f"Semantic Error: '{node['name']}' is not a function"
                )
            if len(function["params"]) != len(node["arguments"]):
                raise CompilerError(
                    f"Semantic Error: '{node['name']}' expects "
                    f"{len(function['params'])} arguments"
                )
            call_env = Environment(function["closure"])
            for parameter, argument in zip(function["params"], node["arguments"]):
                call_env.define(parameter, self.evaluate(argument, env))
            result = self.execute_block(function["body"]["body"], call_env)
            if result:
                return result["value"]
            return None
        raise CompilerError(f"Internal Error: Unknown expression {node_type}")


def compile_source(source):
    tokens = Lexer(source).tokenize()
    ast = Parser(tokens).parse()
    interpreter = Interpreter()
    interpreter.execute(ast)
    return tokens, ast, interpreter.output


SAMPLE = '''// MiniLang: variables, conditions, loops and functions
let count = 5;

if (count >= 5) {
  print("Count is high");
} else {
  print("Count is low");
}

let i = 1;
while (i <= 3) {
  print(i);
  i = i + 1;
}

function add(a, b) {
  return a + b;
}

print("Sum:");
print(add(10, 20));'''


class MiniLangApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MiniLang Compiler")
        self.root.geometry("1180x720")
        self.root.minsize(820, 560)
        self.root.configure(bg="#eef3f8")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Toolbar.TFrame", background="#f7f9fc")
        style.configure("Status.TLabel", background="#f7f9fc", foreground="#728095")
        style.configure("Title.TLabel", background="#ffffff", foreground="#728095")

        self.build_ui()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#ffffff", height=78)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = tk.Frame(header, bg="#ffffff")
        brand.place(x=22, y=14)
        tk.Label(
            brand, text=">_ MiniLang Compiler", bg="#ffffff",
            fg="#172033", font=("Segoe UI", 17, "bold")
        ).pack(anchor="w")
        tk.Label(
            brand, text="Lexer, parser, semantic analyzer and interpreter",
            bg="#ffffff", fg="#728095", font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(2, 0))

        toolbar = ttk.Frame(self.root, style="Toolbar.TFrame", height=54)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)
        tk.Label(
            toolbar, text="●", bg="#f7f9fc", fg="#18a058", font=("Segoe UI", 10)
        ).pack(side="left", padx=(22, 7), pady=12)
        tk.Label(
            toolbar, text="main.mini", bg="#f7f9fc", fg="#172033",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left")
        self.status = tk.Label(
            toolbar, text="  Ready", bg="#f7f9fc", fg="#728095",
            font=("Segoe UI", 10)
        )
        self.status.pack(side="left", padx=(10, 0))

        tk.Button(
            toolbar, text="Run  ▶", command=self.run_compiler,
            bg="#2f80ed", fg="white", activebackground="#1d64c9",
            activeforeground="white", relief="flat", padx=16, pady=7,
            font=("Segoe UI", 10, "bold")
        ).pack(side="right", padx=(8, 16), pady=8)
        tk.Button(
            toolbar, text="Open", command=self.open_file,
            bg="#ffffff", fg="#172033", relief="solid", bd=1,
            padx=12, pady=6
        ).pack(side="right", pady=8)
        tk.Button(
            toolbar, text="Clear", command=self.clear_editor,
            bg="#ffffff", fg="#172033", relief="solid", bd=1,
            padx=12, pady=6
        ).pack(side="right", padx=(0, 8), pady=8)

        workspace = tk.PanedWindow(
            self.root, orient="horizontal", sashwidth=5,
            sashrelief="flat", bg="#dce4ed"
        )
        workspace.pack(fill="both", expand=True)

        editor_frame = tk.Frame(workspace, bg="#151d2b")
        editor_title = tk.Frame(editor_frame, bg="#ffffff", height=42)
        editor_title.pack(fill="x")
        editor_title.pack_propagate(False)
        tk.Label(
            editor_title, text="Source Code", bg="#ffffff", fg="#728095",
            font=("Segoe UI", 10)
        ).pack(side="left", padx=16)
        self.line_count = tk.Label(
            editor_title, text="1 line", bg="#ffffff", fg="#728095",
            font=("Segoe UI", 10)
        )
        self.line_count.pack(side="right", padx=16)

        editor_inner = tk.Frame(editor_frame, bg="#151d2b")
        editor_inner.pack(fill="both", expand=True)
        self.line_numbers = tk.Text(
            editor_inner, width=5, padx=8, pady=12, takefocus=0,
            border=0, bg="#111827", fg="#65758c",
            font=("Consolas", 12), state="disabled"
        )
        self.line_numbers.pack(side="left", fill="y")
        self.editor = tk.Text(
            editor_inner, wrap="none", padx=12, pady=12,
            undo=True, border=0, bg="#151d2b", fg="#dce9f8",
            insertbackground="#61dafb",
            font=("Consolas", 12), tabs=("1c",)
        )
        self.editor.pack(side="left", fill="both", expand=True)
        self.editor.insert("1.0", SAMPLE)
        self.editor.bind("<KeyRelease>", lambda event: self.update_line_numbers())
        self.editor.bind("<<Modified>>", lambda event: self.update_line_numbers())
        self.editor.bind("<Control-Return>", lambda event: self.run_compiler())
        self.editor.bind("<Tab>", self.insert_tab)
        workspace.add(editor_frame, minsize=400)

        output_frame = tk.Frame(workspace, bg="#ffffff")
        notebook = ttk.Notebook(output_frame)
        notebook.pack(fill="both", expand=True)

        self.output_text = tk.Text(
            output_frame, bg="#ffffff", fg="#172033", padx=16, pady=14,
            border=0, wrap="word", font=("Consolas", 11)
        )
        self.token_text = tk.Text(
            output_frame, bg="#ffffff", fg="#172033", padx=16, pady=14,
            border=0, wrap="none", font=("Consolas", 10)
        )
        self.ast_text = tk.Text(
            output_frame, bg="#ffffff", fg="#172033", padx=16, pady=14,
            border=0, wrap="none", font=("Consolas", 10)
        )
        notebook.add(self.output_text, text="Output")
        notebook.add(self.token_text, text="Tokens")
        notebook.add(self.ast_text, text="AST")
        self.output_text.insert("1.0", "Ready. Press Run to compile and execute.")

        workspace.add(output_frame, minsize=300)
        self.update_line_numbers()

    def insert_tab(self, event):
        self.editor.insert(tk.INSERT, "  ")
        return "break"

    def update_line_numbers(self):
        try:
            text = self.editor.get("1.0", "end-1c")
            count = text.count("\n") + 1
            self.line_numbers.configure(state="normal")
            self.line_numbers.delete("1.0", "end")
            self.line_numbers.insert("1.0", "\n".join(str(i) for i in range(1, count + 1)))
            self.line_numbers.configure(state="disabled")
            self.line_count.configure(text=f"{count} {'line' if count == 1 else 'lines'}")
            self.editor.edit_modified(False)
        except tk.TclError:
            pass

    def clear_editor(self):
        self.editor.delete("1.0", "end")
        self.update_line_numbers()
        self.status.configure(text="  Ready")
        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", "Editor cleared.")
        self.token_text.delete("1.0", "end")
        self.ast_text.delete("1.0", "end")

    def open_file(self):
        path = filedialog.askopenfilename(
            title="Open MiniLang source",
            filetypes=[("MiniLang files", "*.mini"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        if path:
            with open(path, "r", encoding="utf-8") as file:
                self.editor.delete("1.0", "end")
                self.editor.insert("1.0", file.read())
            self.update_line_numbers()

    def run_compiler(self):
        import time
        started = time.perf_counter()
        source = self.editor.get("1.0", "end-1c")
        self.output_text.delete("1.0", "end")
        self.token_text.delete("1.0", "end")
        self.ast_text.delete("1.0", "end")
        try:
            tokens, ast, output = compile_source(source)
            elapsed = (time.perf_counter() - started) * 1000
            self.output_text.configure(fg="#18a058")
            self.output_text.insert(
                "1.0",
                "\n".join(output) if output else "(No output)"
            )
            self.status.configure(
                text=f"  Compiled successfully in {elapsed:.2f} ms"
            )

            token_lines = []
            for index, token in enumerate(tokens, start=1):
                token_lines.append(
                    f"{index:02d}  {token['type']:<12} "
                    f"{json.dumps(token['value'])}  "
                    f"[{token['line']}:{token['column']}]"
                )
            self.token_text.insert("1.0", "\n".join(token_lines))
            self.ast_text.insert("1.0", json.dumps(ast, indent=2))
        except CompilerError as error:
            self.output_text.configure(fg="#d64545")
            self.output_text.insert("1.0", f"Compilation failed\n\n{error}")
            self.status.configure(text="  Compilation failed")


def main():
    root = tk.Tk()
    MiniLangApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
