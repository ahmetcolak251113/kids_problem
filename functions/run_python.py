# functions/run_python.py

import os  # Path işlemleri / Path operations
import sys  # Python yorumlayıcısı yolu / Python interpreter path
import subprocess  # Harici süreç çalıştırma / Run external processes
from google.genai import types  # Gemini SDK tipleri / Types from Google GenAI


def run_python_file(working_directory, file_path, args=[]):
    """
    Safely execute a Python file under `working_directory` with optional CLI args.
    Always returns a string. Errors start with 'Error:'.
    Timeout is 30 seconds; captures both stdout and stderr.
    """
    try:
        # --- Path guard: stay inside working_directory ---
        abs_working = os.path.abspath(working_directory)
        target_path = os.path.join(abs_working, file_path)
        abs_target = os.path.abspath(target_path)

        if os.path.commonpath([abs_working, abs_target]) != abs_working:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        # --- Existence & type checks ---
        if not os.path.exists(abs_target):
            return f'Error: File "{file_path}" not found.'

        if not abs_target.lower().endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'

        # --- Build command ---
        safe_args = [str(a) for a in (args or [])]
        cmd = [sys.executable, abs_target] + safe_args

        # --- Run process with timeout and capture output ---
        completed = subprocess.run(
            cmd,
            cwd=abs_working,
            capture_output=True,
            text=True,
            timeout=30,
            shell=False,
        )

        stdout = completed.stdout or ""
        stderr = completed.stderr or ""

        # If nothing was produced and exit code is 0
        if not stdout and not stderr and completed.returncode == 0:
            return "No output produced."

        # Format result with required prefixes
        result = f"STDOUT:\n{stdout}\nSTDERR:\n{stderr}"

        # Include exit code on non-zero
        if completed.returncode != 0:
            result += f"\nProcess exited with code {completed.returncode}"

        return result

    except Exception as e:
        return f"Error: executing Python file: {e}"


# --- Function schema (declaration) for the LLM ---
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional string arguments (scoped to the working directory).",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of string arguments to pass to the Python file.",
            ),
        },
    ),
)


