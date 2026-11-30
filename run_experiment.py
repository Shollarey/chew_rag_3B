"""Run the experiment with a preflight check and post-run validation.

    python run_experiment.py

Same effect as `python experiment.py`, plus two guards:

1. Refuses to start if Ollama is unreachable, or if the configured
   model has not been pulled. Turns a 64-call silent failure into a
   two-second exit.
2. After the run ends - including on Ctrl-C - annotates every record
   in the results log with the parsed JSON, or names the parse error.
   Malformed replies stay visible and countable instead of being
   cached as silently complete.

experiment.py itself is not modified.
"""

import json
import runpy
import urllib.request
from pathlib import Path

import config

from export_results import parse_json_response


EXPERIMENT = Path(__file__).with_name("experiment.py")


def require_ollama():
    url = "http://127.0.0.1:11434/api/tags"

    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            payload = json.loads(response.read())
    except Exception as error:
        raise SystemExit(
            f"Ollama is not reachable on 127.0.0.1:11434 ({error}).\n"
            "Start the Ollama app, or run 'ollama serve' in its own window,\n"
            "then run this again."
        )

    names = [model.get("name", "") for model in payload.get("models", [])]
    wanted = getattr(config, "LLM_MODEL", None)

    print(f"Ollama up. Pulled models: {', '.join(filter(None, names)) or 'none'}")

    if wanted and names and not any(name.startswith(wanted) for name in names):
        raise SystemExit(f"{wanted} is not pulled. Run:  ollama pull {wanted}")


def annotate_results():
    if not config.RESULT_FILE.exists():
        return

    records = []
    with open(config.RESULT_FILE, "r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    malformed = []
    for record in records:
        if record.get("success") is not True:
            continue
        parsed = parse_json_response(record.get("response"))
        record["parsed"] = parsed
        if parsed is None:
            record["parse_error"] = "response is not valid JSON"
            malformed.append(
                f"{record.get('vignette_id')} / {record.get('arm')}"
            )
        else:
            record.pop("parse_error", None)

    with open(config.RESULT_FILE, "w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    done = sum(1 for record in records if record.get("success") is True)
    print(f"\nAnnotated {done} completed records in {config.RESULT_FILE.name}")

    if malformed:
        print(f"  {len(malformed)} response(s) were not valid JSON:")
        for entry in malformed[:10]:
            print(f"    {entry}")
    else:
        print("  All completed responses parsed as valid JSON.")


def main():
    require_ollama()

    try:
        runpy.run_path(str(EXPERIMENT), run_name="__main__")
    except SystemExit:
        raise
    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        annotate_results()


if __name__ == "__main__":
    main()
