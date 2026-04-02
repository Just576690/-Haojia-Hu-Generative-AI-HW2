"""
app.py - Meeting Notes → Action Items
Week 2 GenAI Workflow Assignment

Usage:
    python app.py --input meeting.txt
    python app.py --input meeting.txt --output results.md --prompt-version v3
    python app.py --input meeting.txt --api-key YOUR_KEY
"""

import argparse
import os
import sys
import textwrap
from datetime import datetime

from google import genai

# ---------------------------------------------------------------------------
# Prompt versions (see prompts.md for full iteration notes)
# ---------------------------------------------------------------------------

PROMPTS = {
    "v1": (
        "Extract the action items from the following meeting notes.\n\n"
        "Meeting notes:\n{notes}"
    ),

    "v2": (
        "You are an executive assistant. Extract all action items from the meeting notes below.\n"
        "For each action item, identify:\n"
        "- Task description\n"
        "- Owner (person responsible)\n"
        "- Deadline (if mentioned)\n\n"
        "Format as a numbered list.\n\n"
        "Meeting notes:\n{notes}"
    ),

    "v3": textwrap.dedent("""\
        You are an executive assistant helping a team track every commitment made in a meeting.

        Extract all action items from the meeting notes below.
        For each action item output a block in exactly this format:

        ### Action Item N
        - **Task**: <specific description of what needs to be done>
        - **Owner**: <name of the person responsible, or "Unassigned" if unclear>
        - **Deadline**: <date or relative time if mentioned, otherwise "Not specified">
        - **Priority**: <High | Medium | Low — infer from urgency language or context>
        - **Notes**: <any relevant context, OR flag with [NEEDS CLARIFICATION] if ambiguous>

        Rules:
        1. Only include items that were explicitly committed to in the notes.
        2. Do NOT invent details (names, dates, numbers) not present in the notes.
        3. If a deadline or owner is genuinely unclear, write "Not specified" or "Unassigned" — do not guess.
        4. If an item is ambiguous or may require human judgment, add [NEEDS CLARIFICATION] in the Notes field.
        5. End with a one-line **Summary** of the total count: e.g., "Summary: 4 action items extracted."

        Meeting notes:
        {notes}"""),
}


def load_notes(path: str) -> str:
    """Read meeting notes from a text file."""
    if not os.path.isfile(path):
        sys.exit(f"Error: input file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def call_gemini(notes: str, prompt_version: str, api_key: str, model_name: str) -> str:
    """Send notes to Gemini and return the response text."""
    client = genai.Client(api_key=api_key)

    prompt_template = PROMPTS.get(prompt_version)
    if prompt_template is None:
        sys.exit(f"Error: unknown prompt version '{prompt_version}'. Choose v1, v2, or v3.")

    prompt = prompt_template.format(notes=notes)
    response = client.models.generate_content(model=model_name, contents=prompt)
    return response.text


def save_output(output_text: str, input_path: str, prompt_version: str, output_path: str) -> None:
    """Save the model output with metadata header to a file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    header = (
        f"# Action Items Output\n\n"
        f"- **Generated**: {timestamp}\n"
        f"- **Input file**: {input_path}\n"
        f"- **Prompt version**: {prompt_version}\n\n"
        f"---\n\n"
    )
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(header + output_text)
    print(f"\n[Saved to {output_path}]")


def main():
    parser = argparse.ArgumentParser(description="Extract action items from meeting notes using Gemini.")
    parser.add_argument("--input", required=True, help="Path to meeting notes text file")
    parser.add_argument("--output", default="output.md", help="Path to save output (default: output.md)")
    parser.add_argument("--prompt-version", default="v3", choices=["v1", "v2", "v3"],
                        help="Prompt version to use (default: v3)")
    parser.add_argument("--api-key", default=None, help="Gemini API key (overrides GEMINI_API_KEY env var)")
    parser.add_argument("--model", default="gemini-2.5-flash", help="Gemini model name (default: gemini-2.5-flash)")
    args = parser.parse_args()

    # Resolve API key
    api_key = args.api_key or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        sys.exit("Error: No API key found. Set GEMINI_API_KEY or use --api-key.")

    # Load notes
    notes = load_notes(args.input)
    print(f"Loaded notes from: {args.input} ({len(notes)} chars)")
    print(f"Using prompt version: {args.prompt_version}")
    print(f"Calling model: {args.model} ...")

    # Call Gemini
    result = call_gemini(notes, args.prompt_version, api_key, args.model)

    # Print to terminal
    print("\n" + "="*60)
    print(result)
    print("="*60)

    # Save to file
    save_output(result, args.input, args.prompt_version, args.output)


if __name__ == "__main__":
    main()
