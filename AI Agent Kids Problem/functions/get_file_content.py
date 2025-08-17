# functions/get_file_content.py
import os
from .config import MAX_CHARS
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads a file's contents (scoped to the working directory).",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to read, relative to the working directory.",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    """
    Safely read a file under `working_directory` and return its contents as a string.
    Always returns a string. Any error must be returned as a string prefixed with "Error:".
    Truncates long files to MAX_CHARS and appends a truncation note.
    """
    try:
        # Normalize working directory and target file paths
        abs_working = os.path.abspath(working_directory)
        target_path = os.path.join(abs_working, file_path)  # treats file_path as relative
        abs_target = os.path.abspath(target_path)

        # Guardrail: stay within working_directory boundaries
        if os.path.commonpath([abs_working, abs_target]) != abs_working:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        # Must be a regular file
        if not os.path.isfile(abs_target):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        # Read file with a safe limit
        with open(abs_target, "r", encoding="utf-8", errors="replace") as f:
            # Read MAX_CHARS + 1 to detect if file is longer than the limit
            chunk = f.read(MAX_CHARS + 1)

        # Truncate if longer than MAX_CHARS and append note
        if len(chunk) > MAX_CHARS:
            chunk = chunk[:MAX_CHARS] + f' [...File "{file_path}" truncated at {MAX_CHARS} characters]'

        return chunk

    except Exception as e:
        return f"Error: {e}"



