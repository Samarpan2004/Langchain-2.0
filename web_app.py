"""Browser interface for the LangChain examples."""

from importlib import import_module

from flask import Flask, render_template_string

app = Flask(__name__)

EXAMPLES = {
    1: ("Basics", "part_01_basics"),
    2: ("Models and structured output", "part_02_models"),
    3: ("Prompts", "part_03_prompts"),
    4: ("Runnable chains", "part_04_chains"),
    5: ("Tools", "part_05_tools"),
    6: ("Agents", "part_06_agents"),
    7: ("Memory", "part_07_memory"),
    8: ("RAG", "part_08_rag"),
}

PAGE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>LangChain Examples</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 900px; margin: 3rem auto;
           padding: 0 1rem; background: #111827; color: #e5e7eb; }
    h1 { color: #67e8f9; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 1rem; }
    button { padding: 1rem; border: 0; border-radius: 0.75rem; cursor: pointer;
             background: #2563eb; color: white; font-size: 1rem; }
    button:hover { background: #1d4ed8; }
    button:disabled { cursor: wait; opacity: 0.65; }
    pre { white-space: pre-wrap; background: #030712; padding: 1rem;
          border-radius: 0.75rem; min-height: 8rem; overflow-wrap: anywhere; }
    .error { color: #fca5a5; }
  </style>
</head>
<body>
  <h1>LangChain Examples</h1>
  <p>Choose an example. It will call Google Gemini and display the result here.</p>
  <div class="grid">
    {% for number, (name, _) in examples.items() %}
      <button data-part="{{ number }}">{{ number }}. {{ name }}</button>
    {% endfor %}
  </div>
  <h2>Result</h2>
  <pre id="result">Select an example to run it.</pre>
  <script>
    const result = document.getElementById("result");
    document.querySelectorAll("button[data-part]").forEach((button) => {
      button.addEventListener("click", async () => {
        button.disabled = true;
        result.className = "";
        result.textContent = "Running...";
        try {
          const response = await fetch(`/run/${button.dataset.part}`, {
            method: "POST"
          });
          const data = await response.json();
          result.textContent = data.output;
          if (!response.ok) result.className = "error";
        } catch (error) {
          result.className = "error";
          result.textContent = `Browser error: ${error.message}`;
        } finally {
          button.disabled = false;
        }
      });
    });
  </script>
</body>
</html>
"""


@app.get("/")
def index() -> str:
    return render_template_string(PAGE, examples=EXAMPLES)


@app.post("/run/<int:part>")
def run_example(part: int) -> tuple[dict[str, str], int]:
    if part not in EXAMPLES:
        return {"output": f"Unknown example: {part}"}, 404

    _, module_name = EXAMPLES[part]
    module = import_module(f"updatedlangchain.{module_name}")
    return {"output": str(module.run())}, 200


@app.errorhandler(Exception)
def handle_error(exc: Exception) -> tuple[dict[str, str], int]:
    return {"output": f"{type(exc).__name__}: {exc}"}, 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
