# MiniLang Compiler

## 1. Project Title
**MiniLang Compiler: Lexer, Parser, Semantic Analyzer and Interpreter**

## 2. Group Members
Add the names and roll numbers of all project members here before submission.

## 3. Problem Statement
To develop an original browser-based compiler that accepts programs written in a small custom language, detects lexical and syntax errors, builds an abstract syntax tree, checks and manages variables and functions, and executes valid programs.

## 4. Objectives
- Demonstrate the stages of a compiler using an easy-to-understand implementation.
- Convert source code into tokens and an abstract syntax tree.
- Support variables, conditions, loops, arithmetic and functions.
- Detect and clearly display lexical, syntax, semantic and runtime errors.
- Provide an interactive interface suitable for a final demonstration.

## 5. Introduction and Project Overview
MiniLang Compiler is a Python desktop educational compiler using Tkinter. The user enters source code in the editor and presses **Run** or uses **Ctrl+Enter**. The application lexes, parses, analyzes and interprets the source without requiring a server or third-party package.

The project supports:
- Integer and decimal numbers
- Strings and booleans
- Variable declarations and assignments
- Printing values
- `if/else` statements
- `while` loops
- User-defined functions
- Arithmetic and logical expressions
- `//` comments

## 6. Software and Hardware Requirements

### Software
- Windows, Linux or macOS
- Python 3.x
- Tkinter desktop GUI library
- Visual Studio Code (optional)
- Python 3 or Node.js for local HTTP preview (optional)

### Hardware
- Any laptop or desktop computer
- Minimum 4 GB RAM recommended
- Keyboard and mouse

## 7. System Architecture

```text
Source Code
    |
    v
Lexer
    |
    v
Token Stream
    |
    v
Recursive-Descent Parser
    |
    v
Abstract Syntax Tree
    |
    v
Environment / Symbol Table
    |
    v
Interpreter
    |
    v
Program Output
```

## 8. Compiler Design Concepts Used
- Lexical analysis and token classification
- Keywords and identifiers
- Operator and delimiter recognition
- Recursive-descent parsing
- Abstract syntax tree representation
- Variable declarations and assignments
- Scope and symbol environment
- Function call semantics
- Expression evaluation
- Error handling
- AST interpretation

## 9. Algorithms and Implementation Details

### Lexical Analysis
The lexer scans the source character by character. Whitespace and comments are ignored. Multi-character operators such as `==`, `!=`, `<=` and `>=` are recognized. Numbers, strings, identifiers and keywords are converted to tokens.

### Parsing
The parser uses recursive-descent methods. Each grammar construct has a method that consumes the required tokens and builds an AST node.

### Symbol Table
The `Environment` class stores identifiers and values. A new environment is created for blocks and function calls, while the parent environment supports lexical scope.

### Interpretation
The interpreter evaluates AST nodes recursively. Statements update the environment or produce output. Function calls create a child environment and bind arguments to parameters.

## 10. Source Files
- `minilang_compiler.py` - complete Python compiler and Tkinter interface
- `test_minilang.py` - automated test cases
- `README.md` - setup and usage instructions
- `TEST_CASES.md` - input and output test cases

## 11. Test Cases
See `TEST_CASES.md`.

Insert screenshots of the running project below:
1. Main compiler interface
2. Successful execution output
3. Token view
4. AST view
5. Error output

## 12. Results and Discussion
The application successfully accepts and executes programs containing variables, conditions, loops and functions. Token and AST views allow students to inspect the compiler pipeline. Clear status messages and error locations help identify invalid source code.

## 13. Conclusion
This project demonstrates the major stages of compiler implementation in a practical and interactive form. MiniLang provides a working compiler while remaining small enough for students to explain and modify.

## 14. Future Scope
- Add arrays and strings operations
- Add more built-in functions
- Add break and continue statements
- Generate bytecode or JavaScript
- Add syntax highlighting
- Store and load source files
- Add unit tests and debugging tools
- Add static type checking

## 15. References
- Alfred V. Aho, Monica S. Lam, Ravi Sethi and Jeffrey D. Ullman, *Compilers: Principles, Techniques, and Tools*
- MDN Web Docs: JavaScript and Web APIs
- Course materials on lexical analysis and parsing
