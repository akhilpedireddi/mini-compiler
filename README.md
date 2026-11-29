# MiniLang Compiler

MiniLang is an original mini compiler and interpreter created for a Compiler Design project. It demonstrates lexical analysis, parsing, AST construction, symbol management, semantic checking and execution. This repository includes a browser version for live demonstrations and a Python desktop version.

## Browser Version

Open `index.html` in a modern browser. It requires no packages or internet connection.

To run it locally over HTTP:

```powershell
python -m http.server 8080
```

Then open `http://localhost:8080`.

### Deploy on Render

Create a **Static Site** connected to this GitHub repository. Set the publish directory to `.` and leave the build command empty. The site serves `index.html` from the repository root.

- **Live site:** https://mini-compiler-zion.onrender.com
- **Render service:** `mini-compiler` (Static Site, `main` branch, publish directory `.`)
- **Deploys:** Render automatically deploys when changes are pushed to `main`.

## Python Desktop Version

Run:

```powershell
python minilang_compiler.py
```

Tkinter is included with standard Python installations on Windows. No third-party packages are required.

## Language Features

- Variables: `let name = value;`
- Printing: `print(expression);`
- Conditions: `if (...) { ... } else { ... }`
- Loops: `while (...) { ... }`
- Functions: `function add(a, b) { return a + b; }`
- Numbers, strings, booleans
- Arithmetic, comparison and logical operators
- Comments beginning with `//`

## Compiler Pipeline

1. `Lexer` converts source text into tokens.
2. `Parser` applies recursive-descent grammar rules and creates an AST.
3. `Environment` implements lexical variable scope and the symbol table.
4. `Interpreter` traverses the AST and executes statements.

## Test the Program

In the browser app, use `Ctrl+Enter` or click **Run**. The **Tokens** and **AST** tabs show compiler output.

Run automated tests with:

```powershell
python -m unittest -v test_minilang.py
```
