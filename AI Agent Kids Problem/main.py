# main.py
import sys, os
from dotenv import load_dotenv
from agent_core import run_agent

def main():
    load_dotenv()
    argv = sys.argv[1:]
    verbose = False
    args = []
    for a in argv:
        if a == "--verbose":
            verbose = True
        else:
            args.append(a)

    if not args:
        print("Please provide a prompt.")
        print('Usage: uv run main.py "your prompt here" [--verbose]')
        raise SystemExit(1)

    user_prompt = " ".join(args).strip()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found. Check your .env file.")

    result = run_agent(user_prompt, api_key, verbose=verbose)
    # Tool çağrıları konsola düşsün istiyorsan:
    for s in result["steps"]:
        print(f" - Calling function: {s['name']}({s['args']})")
    print("Final response:")
    print(result["final_text"] or "")

if __name__ == "__main__":
    main()
