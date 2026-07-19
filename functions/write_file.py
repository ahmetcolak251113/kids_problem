# functions/write_file.py
import os
from google.genai import types

def write_file(working_directory, file_path, content):
    """
    Safely write `content` to a file under `working_directory`.
    Always returns a string. Errors are returned as strings prefixed with "Error:".
    """
    try:
        # Normalize paths
        abs_working = os.path.abspath(working_directory)
        target_path = os.path.join(abs_working, file_path)   # treat file_path as *relative* to working_directory
        abs_target = os.path.abspath(target_path)

        # Guardrail: stay within working_directory
        if os.path.commonpath([abs_working, abs_target]) != abs_working:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        # Ensure parent directories exist (create if missing)
        parent_dir = os.path.dirname(abs_target)
        if parent_dir and not os.path.exists(parent_dir):
            os.makedirs(parent_dir, exist_ok=True)

        # Write (overwrite) the file
        # Note: if abs_target is a directory, this will raise and be caught below.
        with open(abs_target, "w", encoding="utf-8") as f:
            f.write(content)

        # Success message
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {e}"


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes or overwrites a file with given content (scoped to the working directory).",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to write to, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write into the file.",
            ),
        },
    ),
)

