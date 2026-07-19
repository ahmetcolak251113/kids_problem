# functions/get_files_info.py
import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    """
    Return a string listing the contents of `directory` (relative to `working_directory`).
    Errors start with 'Error:'.
    """
    try:
        abs_working = os.path.abspath(working_directory)
        target_path = os.path.join(abs_working, directory)
        abs_target = os.path.abspath(target_path)

        if os.path.commonpath([abs_working, abs_target]) != abs_working:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(abs_target):
            return f'Error: "{directory}" is not a directory'

        try:
            entries = sorted(os.listdir(abs_target))
        except Exception as e:
            return f"Error: {e}"

        lines = []
        for name in entries:
            entry_path = os.path.join(abs_target, name)
            is_dir = os.path.isdir(entry_path)
            try:
                size_bytes = os.path.getsize(entry_path)
            except Exception as e:
                return f"Error: {e}"
            lines.append(f" - {name}: file_size={size_bytes} bytes, is_dir={is_dir}")

        return "\n".join(lines)
    except Exception as e:
        return f"Error: {e}"


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. Use '.' for root.",
            ),
        },
    ),
)
