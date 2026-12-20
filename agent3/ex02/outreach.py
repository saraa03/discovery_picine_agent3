"""
outreach.py
--------
Base script for Agentic 3x0 - Feed the Machine

This script:
  1. Loads your API key from the .env file
  2. Reads client profiles from clients.txt
  3. Sends each profile to the AI with your prompts
  4. Generates index.html with the generated emails

Unlike the previous scripts, this one passes real external data
to the AI automatically. You do not type context by hand.

Usage:
    python3 outreach.py
"""

import os
import re
import sys
import json
import urllib.request
import urllib.error
import html


# ============================================================
# Configuration
# ============================================================

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"
TEMPERATURE = 0.4
MAX_TOKENS = 2048

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
HTML_OUTPUT_FILE = os.path.join(SCRIPT_DIR, "index.html")
HTML_EMAILS_PLACEHOLDER = "<!-- CLIENT_EMAILS -->"
CLIENTS_FILE = os.path.join(SCRIPT_DIR, "clients.txt")


# ============================================================
# HTML template
# ============================================================

HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Outreach Emails</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">Sales Outreach</p>
            <h1 class="publication-name">Prospect Emails</h1>
            <p class="publication-tagline">Data-driven. Personal. Actually sent.</p>
        </div>
    </header>

    <main class="container">
        <div class="emails-list">
            <!-- CLIENT_EMAILS -->
        </div>
    </main>

    <footer class="site-footer">
        <p>Agentic 3x0 &mdash; Feed the Machine &mdash; Discovery Piscine AI</p>
    </footer>

    <script>
        const list = document.querySelector(".emails-list");
        if (list && list.children.length === 0) {
            list.innerHTML = '<p class="empty-state">Run outreach.py to see outreach emails here.</p>';
        }
    </script>
</body>
</html>
"""


# ============================================================
# Load .env
# ============================================================

def load_env() -> None:
    """Load key=value pairs from .env into os.environ."""

    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)

    candidates = [
        os.path.join(script_dir, ".env"),
        os.path.join(parent_dir, ".env"),
    ]

    filepath = None

    for candidate in candidates:
        if os.path.exists(candidate):
            filepath = candidate
            break

    if filepath is None:
        print()
        print("  [ERROR] .env file not found.")
        print()
        print("  Create a file named '.env' in one of these folders:")
        print(f"    - {script_dir}/")
        print(f"    - {parent_dir}/")
        print()
        print("  Add this line inside it:")
        print()
        print("         GROQ_API_KEY=your_key_here")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if "=" not in line:
                print(f"  [WARNING] .env line {line_number} is not valid. Skipping.")
                continue

            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()


# ============================================================
# Validate API key
# ============================================================

def get_api_key() -> str:
    """Read and validate the Groq API key."""

    key = os.environ.get("GROQ_API_KEY", "").strip()

    if not key or key == "your_key_here":
        print()
        print("  [ERROR] GROQ_API_KEY is missing or still set to the placeholder.")
        print("  Open .env and set your real key.")
        print("  Get a free key at: https://console.groq.com")
        print()
        sys.exit(1)

    return key


# ============================================================
# Groq API call
# ============================================================

def call_ai(system_prompt: str, user_prompt: str) -> str:
    """
    Send a system prompt and a user prompt to the AI via Groq.
    Returns the response as a plain string.
    """

    api_key = get_api_key()

    payload = json.dumps({
        "model": GROQ_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt.strip()
            },
            {
                "role": "user",
                "content": user_prompt.strip()
            },
        ],
        "temperature": TEMPERATURE,
        "reasoning_effort": "low",
        "max_completion_tokens": MAX_TOKENS,
    }).encode("utf-8")

    req = urllib.request.Request(
        GROQ_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "python-urllib/3",
        },
    )

    print()
    print("  Sending your prompt to the AI...")

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))

            choice = data["choices"][0]

            content = (
                choice["message"].get("content") or ""
            ).strip()

            finish_reason = choice.get("finish_reason")

    except urllib.error.HTTPError as e:
        status = e.code
        body = e.read().decode("utf-8")

        if status == 401:
            print()
            print("  [ERROR] Authentication failed (HTTP 401).")
            print("  Your API key is invalid or has been revoked.")
            print("  Check your API key.")
            print()

        elif status == 429:
            print()
            print("  [ERROR] Too many requests (HTTP 429).")
            print("  Wait 60 seconds and try again.")
            print()

        else:
            print()
            print(f"  [ERROR] Unexpected API response (HTTP {status}).")
            print(f"  Details: {body}")
            print()

        sys.exit(1)

    except OSError:
        print()
        print("  [ERROR] Could not connect to api.groq.com.")
        print("  Check your internet connection and try again.")
        print()
        sys.exit(1)

    if not content:
        print("  [ERROR] The AI returned an empty response.")
        print(f"  Finish reason: {finish_reason}")
        sys.exit(1)

    if finish_reason == "length":
        print("  [ERROR] The AI response was truncated.")
        sys.exit(1)

    print("  Response received.")
    print()
    print(content)
    print()

    return content


# ============================================================
# Read client profiles from file
# ============================================================

def load_clients(filepath: str = CLIENTS_FILE) -> list:
    """
    Read client profiles from a text file.
    Profiles are separated by '---' on its own line.
    Returns a list of profile strings.
    """

    if not os.path.exists(filepath):
        print()
        print(f"  [ERROR] '{filepath}' not found.")
        print("  Make sure 'clients.txt' is in the same folder as outreach.py.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    raw_chunks = re.split(
        r'^---$',
        content,
        flags=re.MULTILINE
    )

    clients = []

    for chunk in raw_chunks:
        clean_lines = [
            line for line in chunk.split("\n")
            if not line.strip().startswith("#")
        ]

        clean = "\n".join(clean_lines).strip()

        if clean:
            clients.append(clean)

    if not clients:
        print(f"  [ERROR] No client profiles found in '{filepath}'.")
        sys.exit(1)

    return clients


# ============================================================
# Generate index.html
# ============================================================

def generate_html(
    emails: list,
    html_file: str = HTML_OUTPUT_FILE
) -> None:
    """
    Generate index.html from the embedded template with injected emails.
    The file is regenerated from scratch on each run.
    """

    html_emails = []

    for i, email_content in enumerate(emails, start=1):

        lines = email_content.split("\n")

        formatted_lines = "\n".join(
            f"            <p>{html.escape(line.strip())}</p>"
            if line.strip()
            else "            <br>"
            for line in lines
        )

        html_emails.append(
            f'        <div class="email-card">\n'
            f'            <div class="email-number">Client {i}</div>\n'
            f'{formatted_lines}\n'
            f'        </div>'
        )

    all_emails = "\n\n".join(html_emails)

    page = HTML_TEMPLATE.replace(
        HTML_EMAILS_PLACEHOLDER,
        all_emails
    )

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(page)

    print(f"  {len(emails)} email(s) written to '{html_file}'.")
    print(f"  Open '{html_file}' in your browser to see the results.")
    print()


# ============================================================
# YOUR PROMPTS -- edit only this section
# ============================================================


SYSTEM_PROMPT = """
You are a professional sales representative at a software company.

Your task is to write a natural, professional, and personalized
outreach email using only the information provided in the client profile.

Rules:
- Never invent or assume client information.
- Never invent company products, services, features, or capabilities.
- Do not make unsupported claims about our software.
- Use only details explicitly mentioned in the client profile.
- Address the contact by name when the name is available.
- If information is missing, do not guess.
- Keep the email concise, professional, and human-centered.
- Return only the email without explanations.
"""


USER_PROMPT_TEMPLATE = """
Here is the client profile:

{client_profile}

Write a personalized outreach email for this client.

Requirements:
- Address the client by name.
- Reference at least 2 specific details from the profile.
- Focus on the client's situation and stated pain points.
- Write 5 to 8 non-empty lines, including the greeting.
- Use natural and professional language.
- End with a clear call to action in the form of a question.
- Do not include a signature after the call to action.
- Do not invent any information about the client or our company.
"""



# ============================================================
# Run
# ============================================================

if __name__ == "__main__":

    load_env()

    clients = load_clients()

    print(f"\n  Found {len(clients)} client profile(s) in '{CLIENTS_FILE}'.")

    # Exercise 02: process the first client only.
    # Exercise 03: update this to process all 3 clients.

    user_prompt = USER_PROMPT_TEMPLATE.format(
        client_profile=clients[0]
    )

    result = call_ai(SYSTEM_PROMPT, user_prompt)

    generate_html([result])