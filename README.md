# HW2: Meeting Notes → Action Items (GenAI Workflow)

## Business Workflow
Automatically extract structured action items from raw meeting notes using a Gemini LLM.

**User**: A project manager or team lead who takes rough meeting notes and needs a clean, shareable list of action items after every meeting.

**Input**: Raw, unstructured meeting notes (plain text file)

**Output**: A structured list of action items, each with:
- Task description
- Owner (who is responsible)
- Deadline (if mentioned)
- Priority (High / Medium / Low)
- Clarification flag if the item is ambiguous

**Why automate this**: Writing up meeting action items is repetitive, time-consuming, and prone to human error or omission. A consistent LLM-based pipeline saves 10–20 minutes per meeting and ensures nothing is missed.

---

## Setup

### Requirements
```
pip install google-generativeai
```

### API Key
Set your Gemini API key as an environment variable:
```bash
export GEMINI_API_KEY="your_api_key_here"
```
Or pass it directly via `--api-key`.

### Usage
```bash
python app.py --input meeting.txt
python app.py --input meeting.txt --output results.md --prompt-version v3
python app.py --input meeting.txt --prompt-version v1 --api-key YOUR_KEY
```

**Arguments**:
- `--input`        Path to meeting notes text file (required)
- `--output`       Path to save output (default: `output.md`)
- `--prompt-version` Which prompt to use: `v1`, `v2`, `v3` (default: `v3`)
- `--api-key`      Gemini API key (falls back to `GEMINI_API_KEY` env var)
- `--model`        Gemini model to use (default: `gemini-2.5-flash`)

---

## Files
| File | Description |
|------|-------------|
| `app.py` | Main Python prototype |
| `prompts.md` | All prompt versions with iteration notes |
| `eval_set.json` | 5 evaluation test cases |
| `report.md` | Full evaluation report |
| `sample_meeting.txt` | Sample input for quick demo |

---

## Video Walkthrough
*[Link to be added after recording]*

---

## Repository
Commit history documents each step of the workflow build.
