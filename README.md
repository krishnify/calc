# Calculator

A simple calculator API built with FastAPI.

## Features

- Add two numbers
- Subtract two numbers
- Multiply two numbers
- Divide two numbers

## Requirements

- Python 3.10+
- FastAPI
- Uvicorn

## Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install fastapi uvicorn
   ```

## Run the server

```bash
python calculator.py
```

The API will be available at:
- http://127.0.0.1:8000/docs

## Example endpoints

- `GET /add?a=5&b=3`
- `GET /subtract?a=5&b=3`
- `GET /multiply?a=5&b=3`
- `GET /divide?a=10&b=2`
