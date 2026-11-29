class Lexer {
  constructor(source) {
    this.source = source;
    this.pos = 0;
    this.line = 1;
    this.column = 1;
  }

  peek() { return this.source[this.pos] ?? "\0"; }

  advance() {
    const char = this.source[this.pos++];
    if (char === "\n") { this.line++; this.column = 1; }
    else { this.column++; }
    return char;
  }

  error(message) {
    throw new CompilerError(`Lexical Error at ${this.line}:${this.column}: ${message}`);
  }

  tokenize() {
    const tokens = [];
    const keywords = new Set(["let", "print", "if", "else", "while", "function", "return", "true", "false"]);
    while (this.peek() !== "\0") {
      if (/\s/.test(this.peek())) { this.advance(); continue; }
      if (this.peek() === "/" && this.source[this.pos + 1] === "/") {
        while (this.peek() !== "\0" && this.peek() !== "\n") this.advance();
        continue;
      }
      const startLine = this.line, startColumn = this.column;

      if (/[0-9]/.test(this.peek())) {
        let value = "";
        while (/[0-9]/.test(this.peek())) value += this.advance();
        if (this.peek() === "." && /[0-9]/.test(this.source[this.pos + 1] ?? "")) {
          value += this.advance();
          while (/[0-9]/.test(this.peek())) value += this.advance();
        }
        tokens.push({ type: "NUMBER", value: Number(value), line: startLine, column: startColumn });
        continue;
      }

      if (/[A-Za-z_]/.test(this.peek())) {
        let value = "";
        while (/[A-Za-z0-9_]/.test(this.peek())) value += this.advance();
        tokens.push({ type: keywords.has(value) ? value.toUpperCase() : "IDENTIFIER", value, line: startLine, column: startColumn });
        continue;
      }

      if (this.peek() === '"' || this.peek() === "'") {
        const quote = this.advance();
        let value = "";
        while (this.peek() !== "\0" && this.peek() !== quote) {
          if (this.peek() === "\n") this.error("Unterminated string");
          if (this.peek() === "\\") {
            this.advance();
            const escaped = this.advance();
            value += ({ n: "\n", t: "\t", "\\": "\\", '"': '"', "'": "'" }[escaped] ?? escaped);
          } else value += this.advance();
        }
        if (this.peek() !== quote) this.error("Unterminated string");
        this.advance();
        tokens.push({ type: "STRING", value, line: startLine, column: startColumn });
        continue;
      }

      const twoChar = this.source.slice(this.pos, this.pos + 2);
      if (["==", "!=", "<=", ">=", "&&", "||"].includes(twoChar)) {
        this.advance(); this.advance();
        tokens.push({ type: "OPERATOR", value: twoChar, line: startLine, column: startColumn });
        continue;
      }

      const char = this.advance();
      if ("+-*/%=<>!".includes(char)) tokens.push({ type: "OPERATOR", value: char, line: startLine, column: startColumn });
      else if (char === "(") tokens.push({ type: "LPAREN", value: char, line: startLine, column: startColumn });
      else if (char === ")") tokens.push({ type: "RPAREN", value: char, line: startLine, column: startColumn });
      else if (char === "{") tokens.push({ type: "LBRACE", value: char, line: startLine, column: startColumn });
      else if (char === "}") tokens.push({ type: "RBRACE", value: char, line: startLine, column: startColumn });
      else if (char === ";") tokens.push({ type: "SEMICOLON", value: char, line: startLine, column: startColumn });
      else if (char === ",") tokens.push({ type: "COMMA", value: char, line: startLine, column: startColumn });
      else this.error(`Unexpected character '${char}'`);
    }
    tokens.push({ type: "EOF", value: "", line: this.line, column: this.column });
    return tokens;
  }
}

class CompilerError extends Error {
  constructor(message) { super(message); this.name = "CompilerError"; }
}

class Parser {
  constructor(tokens) { this.tokens = tokens; this.pos = 0; }
  peek() { return this.tokens[this.pos]; }
  advance() { return this.tokens[this.pos++]; }
  match(type) { if (this.peek().type === type) return this.advance(); return null; }
  expect(type, description) {
    if (this.peek().type !== type) {
      throw new CompilerError(`Syntax Error at ${this.peek().line}:${this.peek().column}: Expected ${description}`);
    }
    return this.advance();
  }
  parse() {
    const body = [];
    while (this.peek().type !== "EOF") body.push(this.statement());
    return { type: "Program", body };
  }
  statement() {
    if (this.match("LET")) return this.variableDeclaration();
    if (this.match("IF")) return this.ifStatement();
    if (this.match("WHILE")) return this.whileStatement();
    if (this.match("FUNCTION")) return this.functionDeclaration();
    if (this.match("RETURN")) return this.returnStatement();
    if (this.peek().type === "PRINT") return this.printStatement();
    if (this.peek().type === "LBRACE") return this.block();
    return this.expressionStatement();
  }
  variableDeclaration() {
    const name = this.expect("IDENTIFIER", "variable name").value;
    this.expect("OPERATOR", "'='");
    const value = this.expression();
    this.expect("SEMICOLON", "';'");
    return { type: "VariableDeclaration", name, value };
  }
  ifStatement() {
    this.expect("LPAREN", "'('");
    const test = this.expression();
    this.expect("RPAREN", "')'");
    const consequent = this.block();
    let alternate = null;
    if (this.match("ELSE")) alternate = this.block();
    return { type: "IfStatement", test, consequent, alternate };
  }
  whileStatement() {
    this.expect("LPAREN", "'('");
    const test = this.expression();
    this.expect("RPAREN", "')'");
    return { type: "WhileStatement", test, body: this.block() };
  }
  functionDeclaration() {
    const name = this.expect("IDENTIFIER", "function name").value;
    this.expect("LPAREN", "'('");
    const params = [];
    if (this.peek().type !== "RPAREN") {
      params.push(this.expect("IDENTIFIER", "parameter").value);
      while (this.match("COMMA")) params.push(this.expect("IDENTIFIER", "parameter").value);
    }
    this.expect("RPAREN", "')'");
    return { type: "FunctionDeclaration", name, params, body: this.block() };
  }
  returnStatement() {
    const value = this.expression();
    this.expect("SEMICOLON", "';'");
    return { type: "ReturnStatement", value };
  }
  printStatement() {
    this.advance();
    this.expect("LPAREN", "'('");
    const argument = this.expression();
    this.expect("RPAREN", "')'");
    this.expect("SEMICOLON", "';'");
    return { type: "PrintStatement", argument };
  }
  block() {
    this.expect("LBRACE", "'{'");
    const body = [];
    while (this.peek().type !== "RBRACE" && this.peek().type !== "EOF") body.push(this.statement());
    this.expect("RBRACE", "'}'");
    return { type: "BlockStatement", body };
  }
  expressionStatement() {
    const expression = this.expression();
    if (expression.type === "AssignmentExpression") {
      this.expect("SEMICOLON", "';'");
      return expression;
    }
    this.expect("SEMICOLON", "';'");
    return { type: "ExpressionStatement", expression };
  }
  expression() { return this.assignment(); }
  assignment() {
    const left = this.logicalOr();
    if (left.type === "Identifier" && this.peek().type === "OPERATOR" && this.peek().value === "=") {
      this.advance();
      return { type: "AssignmentExpression", name: left.name, value: this.assignment() };
    }
    return left;
  }
  logicalOr() {
    let left = this.logicalAnd();
    while (this.peek().value === "||") { const operator = this.advance().value; left = { type: "BinaryExpression", operator, left, right: this.logicalAnd() }; }
    return left;
  }
  logicalAnd() {
    let left = this.equality();
    while (this.peek().value === "&&") { const operator = this.advance().value; left = { type: "BinaryExpression", operator, left, right: this.equality() }; }
    return left;
  }
  equality() {
    let left = this.comparison();
    while (["==", "!=", "<", ">", "<=", ">="].includes(this.peek().value)) {
      const operator = this.advance().value;
      left = { type: "BinaryExpression", operator, left, right: this.comparison() };
    }
    return left;
  }
  comparison() {
    let left = this.term();
    while (["+", "-"].includes(this.peek().value)) { const operator = this.advance().value; left = { type: "BinaryExpression", operator, left, right: this.term() }; }
    return left;
  }
  term() {
    let left = this.unary();
    while (["*", "/", "%"].includes(this.peek().value)) { const operator = this.advance().value; left = { type: "BinaryExpression", operator, left, right: this.unary() }; }
    return left;
  }
  unary() {
    if (this.peek().value === "!" || this.peek().value === "-") {
      const operator = this.advance().value;
      return { type: "UnaryExpression", operator, argument: this.unary() };
    }
    return this.primary();
  }
  primary() {
    const token = this.peek();
    if (this.match("NUMBER")) return { type: "Literal", value: token.value };
    if (this.match("STRING")) return { type: "Literal", value: token.value };
    if (this.match("TRUE")) return { type: "Literal", value: true };
    if (this.match("FALSE")) return { type: "Literal", value: false };
    if (this.match("IDENTIFIER")) {
      const name = token.value;
      if (this.match("LPAREN")) {
        const args = [];
        if (this.peek().type !== "RPAREN") {
          args.push(this.expression());
          while (this.match("COMMA")) args.push(this.expression());
        }
        this.expect("RPAREN", "')'");
        return { type: "CallExpression", name, arguments: args };
      }
      return { type: "Identifier", name };
    }
    if (this.match("LPAREN")) {
      const value = this.expression();
      this.expect("RPAREN", "')'");
      return value;
    }
    throw new CompilerError(`Syntax Error at ${token.line}:${token.column}: Unexpected token '${token.value}'`);
  }
}

class Environment {
  constructor(parent = null) { this.parent = parent; this.values = new Map(); }
  define(name, value) { this.values.set(name, value); }
  get(name) {
    if (this.values.has(name)) return this.values.get(name);
    if (this.parent) return this.parent.get(name);
    throw new CompilerError(`Semantic Error: Undefined variable '${name}'`);
  }
  set(name, value) {
    if (this.values.has(name)) { this.values.set(name, value); return; }
    if (this.parent) { this.parent.set(name, value); return; }
    throw new CompilerError(`Semantic Error: Undefined variable '${name}'`);
  }
}

class Interpreter {
  constructor(output = []) { this.output = output; }
  execute(ast) {
    const globals = new Environment();
    this.executeBlock(ast.body, globals);
  }
  executeBlock(statements, env) {
    for (const statement of statements) {
      const result = this.executeStatement(statement, env);
      if (result && result.returning) return result;
    }
  }
  executeStatement(node, env) {
    switch (node.type) {
      case "VariableDeclaration": env.define(node.name, this.evaluate(node.value, env)); return null;
      case "AssignmentExpression": {
        const value = this.evaluate(node.value, env);
        env.set(node.name, value);
        return null;
      }
      case "PrintStatement": this.output.push(String(this.evaluate(node.argument, env))); return null;
      case "ExpressionStatement": this.evaluate(node.expression, env); return null;
      case "BlockStatement": this.executeBlock(node.body, env); return null;
      case "IfStatement":
        if (this.evaluate(node.test, env)) this.executeBlock(node.consequent.body, new Environment(env));
        else if (node.alternate) this.executeBlock(node.alternate.body, new Environment(env));
        return null;
      case "WhileStatement": {
        while (this.evaluate(node.test, env)) this.executeBlock(node.body.body, new Environment(env));
        return null;
      }
      case "FunctionDeclaration":
        env.define(node.name, { params: node.params, body: node.body, closure: env });
        return null;
      case "ReturnStatement": return { returning: true, value: this.evaluate(node.value, env) };
      default: throw new CompilerError(`Internal Error: Unknown statement ${node.type}`);
    }
  }
  evaluate(node, env) {
    switch (node.type) {
      case "Literal": return node.value;
      case "Identifier": return env.get(node.name);
      case "AssignmentExpression": {
        const value = this.evaluate(node.value, env);
        env.set(node.name, value);
        return value;
      }
      case "UnaryExpression": {
        const value = this.evaluate(node.argument, env);
        if (node.operator === "!") return !value;
        if (node.operator === "-") return -value;
      }
      case "BinaryExpression": {
        const left = this.evaluate(node.left, env);
        const right = this.evaluate(node.right, env);
        if (node.operator === "+") return left + right;
        if (node.operator === "-") return left - right;
        if (node.operator === "*") return left * right;
        if (node.operator === "/") {
          if (right === 0) throw new CompilerError("Runtime Error: Division by zero");
          return left / right;
        }
        if (node.operator === "%") return left % right;
        if (node.operator === "==") return left === right;
        if (node.operator === "!=") return left !== right;
        if (node.operator === "<") return left < right;
        if (node.operator === ">") return left > right;
        if (node.operator === "<=") return left <= right;
        if (node.operator === ">=") return left >= right;
        if (node.operator === "&&") return Boolean(left && right);
        if (node.operator === "||") return Boolean(left || right);
      }
      case "CallExpression": {
        const fn = env.get(node.name);
        if (!fn || !fn.params) throw new CompilerError(`Semantic Error: '${node.name}' is not a function`);
        if (fn.params.length !== node.arguments.length) throw new CompilerError(`Semantic Error: '${node.name}' expects ${fn.params.length} arguments`);
        const callEnv = new Environment(fn.closure);
        node.arguments.forEach((arg, index) => callEnv.define(fn.params[index], this.evaluate(arg, env)));
        for (const statement of fn.body.body) {
          const result = this.executeStatement(statement, callEnv);
          if (result && result.returning) return result.value;
        }
        return null;
      }
      default: throw new CompilerError(`Internal Error: Unknown expression ${node.type}`);
    }
  }
}

window.MiniLang = {
  compile(source) {
    const tokens = new Lexer(source).tokenize();
    const ast = new Parser(tokens).parse();
    const output = [];
    new Interpreter(output).execute(ast);
    return { tokens, ast, output };
  }
};
