import ast
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Modern Calculator")


class CalcRequest(BaseModel):
    expression: str


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang=\"en\">
<head>
  <meta charset=\"UTF-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />
  <title>Modern Calculator</title>
  <style>
    :root {
      color-scheme: dark;
      --bg: #0f172a;
      --panel: #111827;
      --accent: #38bdf8;
      --accent-2: #818cf8;
      --text: #f8fafc;
      --muted: #94a3b8;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: Inter, system-ui, -apple-system, BlinkMacSystemFont, \"Segoe UI\", sans-serif;
      background: linear-gradient(135deg, var(--bg), #1e293b);
      color: var(--text);
      min-height: 100vh;
      display: grid;
      place-items: center;
      padding: 24px;
    }
    .card {
      width: min(100%, 380px);
      background: rgba(17, 24, 39, 0.95);
      border: 1px solid rgba(255,255,255,0.08);
      border-radius: 24px;
      box-shadow: 0 24px 60px rgba(15, 23, 42, 0.45);
      padding: 24px;
      backdrop-filter: blur(20px);
    }
    h1 {
      margin: 0 0 16px;
      font-size: 1.35rem;
      font-weight: 700;
      text-align: center;
      letter-spacing: 0.02em;
    }
    .display {
      width: 100%;
      min-height: 76px;
      border: 0;
      border-radius: 18px;
      background: #020617;
      color: var(--text);
      font-size: 1.6rem;
      padding: 16px 18px;
      text-align: right;
      margin-bottom: 16px;
      box-shadow: inset 0 0 0 1px rgba(255,255,255,0.05);
    }
    .buttons {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
    }
    button {
      border: 0;
      border-radius: 14px;
      padding: 14px 0;
      font-size: 1rem;
      font-weight: 600;
      cursor: pointer;
      color: var(--text);
      background: linear-gradient(145deg, #1f2937, #111827);
      box-shadow: 0 8px 18px rgba(2,6,23,0.25);
      transition: transform 120ms ease, box-shadow 120ms ease;
    }
    button:active { transform: scale(0.97); }
    button.operator { background: linear-gradient(145deg, var(--accent), var(--accent-2)); }
    button.equal { background: linear-gradient(145deg, #f59e0b, #fb923c); }
    button.clear { background: linear-gradient(145deg, #ef4444, #f97316); }
    .footer {
      margin-top: 12px;
      color: var(--muted);
      font-size: 0.92rem;
      text-align: center;
    }
  </style>
</head>
<body>
  <main class=\"card\">
    <h1>Modern Calculator</h1>
    <input id=\"display\" class=\"display\" value=\"0\" readonly />
    <div class=\"buttons\">
      <button class=\"clear\" data-action=\"clear\">C</button>
      <button data-value=\"(\">(</button>
      <button data-value=\")\">)</button>
      <button class=\"operator\" data-value=\"/\">÷</button>

      <button data-value=\"7\">7</button>
      <button data-value=\"8\">8</button>
      <button data-value=\"9\">9</button>
      <button class=\"operator\" data-value=\"*\">×</button>

      <button data-value=\"4\">4</button>
      <button data-value=\"5\">5</button>
      <button data-value=\"6\">6</button>
      <button class=\"operator\" data-value=\"-\">−</button>

      <button data-value=\"1\">1</button>
      <button data-value=\"2\">2</button>
      <button data-value=\"3\">3</button>
      <button class=\"operator\" data-value=\"+\">+</button>

      <button data-value=\"0\">0</button>
      <button data-value=\".\">.</button>
      <button class=\"equal\" data-action=\"evaluate\">=</button>
      <button class=\"clear\" data-action=\"backspace\">⌫</button>
    </div>
    <div class=\"footer\">Built with FastAPI</div>
  </main>
  <script>
    const display = document.getElementById('display');
    let expression = '';

    function updateDisplay() {
      display.value = expression || '0';
    }

    document.querySelectorAll('button').forEach((button) => {
      button.addEventListener('click', async () => {
        const value = button.dataset.value;
        const action = button.dataset.action;

        if (action === 'clear') {
          expression = '';
          updateDisplay();
          return;
        }

        if (action === 'backspace') {
          expression = expression.slice(0, -1);
          updateDisplay();
          return;
        }

        if (action === 'evaluate') {
          if (!expression) {
            return;
          }

          try {
            const response = await fetch('/api/calc', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ expression })
            });
            const data = await response.json();
            if (!response.ok) {
              display.value = data.detail || 'Error';
              return;
            }
            expression = String(data.result);
            updateDisplay();
          } catch (error) {
            display.value = 'Error';
          }
          return;
        }

        expression += value;
        updateDisplay();
      });
    });
  </script>
</body>
</html>
"""


def _evaluate_node(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)

    if isinstance(node, ast.BinOp):
        left = _evaluate_node(node.left)
        right = _evaluate_node(node.right)

        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            if right == 0:
                raise ValueError("Division by zero is not allowed")
            return left / right
        if isinstance(node.op, ast.Pow):
            return left ** right
        if isinstance(node.op, ast.Mod):
            return left % right
        raise ValueError("Unsupported operator")

    if isinstance(node, ast.UnaryOp):
        operand = _evaluate_node(node.operand)
        if isinstance(node.op, ast.UAdd):
            return operand
        if isinstance(node.op, ast.USub):
            return -operand
        raise ValueError("Unsupported unary operator")

    raise ValueError("Unsupported expression")


def evaluate_expression(expression: str) -> float:
    if not expression or not expression.strip():
        raise ValueError("Expression cannot be empty")

    parsed = ast.parse(expression, mode="eval")
    return _evaluate_node(parsed.body)


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    return HTMLResponse(content=HTML_TEMPLATE)


@app.get("/api/calc")
def calculate_get(expression: str) -> dict[str, Any]:
    try:
        result = evaluate_expression(expression)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {"expression": expression, "result": result}


@app.post("/api/calc")
def calculate(payload: CalcRequest) -> dict[str, Any]:
    try:
        result = evaluate_expression(payload.expression)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {"expression": payload.expression, "result": result}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("calculator:app", host="0.0.0.0", port=8000, reload=True)
