# functions/dispatcher.py
from google.genai import types

# Gerçek fonksiyonları (şemalar değil) içe aktar
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.run_python import run_python_file
from functions.write_file import write_file


def call_function(function_call_part, verbose: bool = False) -> types.Content:
    """
    Given a types.FunctionCall from the model, dispatch to the correct Python function.
    Returns a types.Content with a Part.from_function_response wrapping the result.
    """
    function_name = getattr(function_call_part, "name", None)
    function_args = getattr(function_call_part, "args", {}) or {}

    # Verbose / non-verbose log
    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    # Ad -> fonksiyon eşlemesi
    registry = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }

    # Geçersiz isimse, tool cevabı olarak hata döndür
    if function_name not in registry:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name or "unknown",
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    # LLM working_directory'yi vermez; biz enjekte ederiz
    try:
        kwargs = dict(function_args)
    except Exception:
        kwargs = {}
        kwargs.update(function_args)
    kwargs["working_directory"] = "./calculator"

    # Fonksiyonu çağır ve sonucu sar
    try:
        result_str = registry[function_name](**kwargs)  # tüm fonk. string döndürür
    except Exception as e:
        result_str = f"Error: {e}"

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": result_str},
            )
        ],
    )


