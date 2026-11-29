const editor = document.getElementById("codeEditor");
const lineNumbers = document.getElementById("lineNumbers");
const lineCount = document.getElementById("lineCount");
const output = document.getElementById("output");
const statusText = document.getElementById("statusText");
const tokensOutput = document.getElementById("tokens");
const astOutput = document.getElementById("ast");

const sample = `// MiniLang: variables, conditions, loops and functions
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
print(add(10, 20));`;

editor.value = sample;
updateLines();

function updateLines() {
  const count = editor.value.split("\n").length;
  lineNumbers.textContent = Array.from({ length: count }, (_, i) => i + 1).join("\n");
  lineCount.textContent = `${count} ${count === 1 ? "line" : "lines"}`;
}

editor.addEventListener("input", updateLines);
editor.addEventListener("scroll", () => { lineNumbers.scrollTop = editor.scrollTop; });
editor.addEventListener("keydown", (event) => {
  if (event.key === "Tab") {
    event.preventDefault();
    const start = editor.selectionStart;
    const end = editor.selectionEnd;
    editor.setRangeText("  ", start, end, "end");
    updateLines();
  }
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") runCompiler();
});

document.getElementById("runBtn").addEventListener("click", runCompiler);
document.getElementById("clearBtn").addEventListener("click", () => {
  editor.value = "";
  updateLines();
  output.className = "";
  output.textContent = "Editor cleared.";
  statusText.textContent = "Ready";
  tokensOutput.textContent = "";
  astOutput.textContent = "";
});

document.getElementById("themeToggle").addEventListener("click", () => {
  document.body.classList.toggle("dark");
});

document.querySelectorAll(".tab").forEach(tab => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach(item => item.classList.remove("active"));
    document.querySelectorAll(".tab-pane").forEach(item => item.classList.remove("active"));
    tab.classList.add("active");
    document.getElementById(`${tab.dataset.tab}Pane`).classList.add("active");
  });
});

function runCompiler() {
  const started = performance.now();
  statusText.textContent = "Compiling...";
  try {
    const result = window.MiniLang.compile(editor.value);
    const elapsed = (performance.now() - started).toFixed(2);
    output.className = "success";
    output.textContent = result.output.length ? result.output.join("\n") : "(No output)";
    statusText.textContent = `Compiled successfully in ${elapsed} ms`;

    tokensOutput.textContent = result.tokens.map((token, i) =>
      `${String(i + 1).padStart(2, "0")}  ${token.type.padEnd(12)} ${JSON.stringify(token.value)}  [${token.line}:${token.column}]`
    ).join("\n");
    astOutput.textContent = JSON.stringify(result.ast, null, 2);
  } catch (error) {
    output.className = "error";
    output.textContent = `Compilation failed\n\n${error.message}`;
    statusText.textContent = "Compilation failed";
  }
}
