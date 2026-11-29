# MiniLang Compiler - Test Cases

## TC-01: Variable declaration and printing

**Input**
```text
let age = 20;
print(age);
```

**Expected Output**
```text
20
```

**Result:** Pass

## TC-02: Arithmetic and function call

**Input**
```text
function add(a, b) {
  return a + b;
}
print(add(10, 20));
```

**Expected Output**
```text
30
```

**Result:** Pass

## TC-03: Conditional statement

**Input**
```text
let score = 75;
if (score >= 50) {
  print("Pass");
} else {
  print("Fail");
}
```

**Expected Output**
```text
Pass
```

**Result:** Pass

## TC-04: While loop

**Input**
```text
let i = 1;
while (i <= 3) {
  print(i);
  i = i + 1;
}
```

**Expected Output**
```text
1
2
3
```

**Result:** Pass

## TC-05: Undefined variable

**Input**
```text
print(total);
```

**Expected Error**
```text
Semantic Error: Undefined variable 'total'
```

**Result:** Pass

## TC-06: Missing semicolon

**Input**
```text
let x = 10
```

**Expected Error**
```text
Syntax Error at 1:12: Expected ';'
```

**Result:** Pass

## TC-07: Division by zero

**Input**
```text
print(10 / 0);
```

**Expected Error**
```text
Runtime Error: Division by zero
```

**Result:** Pass
