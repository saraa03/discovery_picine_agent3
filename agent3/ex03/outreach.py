"""
outreach.py
--------
Agentic 3x0 - Feed the Machine
Exercise 03 - Three Clients No Excuses

Generates two versions of outreach emails for all three clients.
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
CLIENTS_FILE = os.path.join(SCRIPT_DIR, "clients.txt")

HTML_EMAILS_PLACEHOLDER = "<!-- CLIENT_EMAILS -->"
HTML_IMPROVED_PLACEHOLDER = "<!-- IMPROVED_EMAILS -->"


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

    <main class="container comparison-container">
        <div class="comparison-grid">

            <section class="comparison-column">
                <h2 class="version-title">Version A</h2>
                <p class="version-description">Original System Prompt</p>

                <div class="emails-list">
                    <!-- CLIENT_EMAILS -->
                </div>
            </section>

            <section class="comparison-column">
                <h2 class="version-title">Version B</h2>
                <p class="version-description">With Data Uncertainty Handling</p>

                <div class="emails-list">
                    <!-- IMPROVED_EMAILS -->
                </div>
            </section>

        </div>
    </main>

    <footer class="site-footer">
        <p>Agentic 3x0 &mdash; Feed the Machine &mdash; Discovery Piscine AI</p>
    </footer>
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
        print("  [ERROR] .env file not found.")
        print("  Create a .env file containing your GROQ_API_KEY.")
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if "=" not in line:
                print(f"  [WARNING] Invalid .env line {line_number}.")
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
        print("  [ERROR] GROQ_API_KEY is missing or invalid.")
        sys.exit(1)

    return key


# ============================================================
# Groq API call
# ============================================================

def call_ai(system_prompt: str, user_prompt: str) -> str:
    """Send prompts to Groq and return the generated email."""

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
            print("  [ERROR] Authentication failed (HTTP 401).")

        elif status == 429:
            print("  [ERROR] Too many requests (HTTP 429).")
            print("  Wait 60 seconds and try again.")

        else:
            print(f"  [ERROR] Unexpected API response (HTTP {status}).")
            print(f"  Details: {body}")

        sys.exit(1)

    except OSError:
        print("  [ERROR] Could not connect to api.groq.com.")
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
    Read client profiles from clients.txt.
    Profiles are separated by --- on its own line.
    """

    if not os.path.exists(filepath):
        print(f"  [ERROR] '{filepath}' not found.")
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
        print("  [ERROR] No client profiles found.")
        sys.exit(1)

    return clients


# ============================================================
# Generate index.html
# ============================================================

def generate_html(
    emails: list,
    placeholder: str,
    template: str
) -> str:
    """Inject generated emails into the selected HTML placeholder."""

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

    return template.replace(placeholder, all_emails)


# ============================================================
# Original System Prompt
# ============================================================

SYSTEM_PROMPT_ORIGINAL = """
You are a professional sales representative at a software company.

Write natural, professional, and personalized outreach emails
using only the information explicitly provided in each client profile.

Rules:
- Never invent client information.
- Never invent company products, services, or capabilities.
- Do not make unsupported claims.
- Use available client details to personalize the message.
- If a contact name is unknown, use a neutral greeting.
- If information is missing, do not guess.
- Do not assume why a prospect rejected previous solutions.
- Keep the email concise and conversational.
- Return only the email.
"""

# ============================================================
# Improved System Prompt
# ============================================================
SYSTEM_PROMPT_IMPROVED = """
You are a professional sales representative at a software company.

Write natural, professional, and personalized outreach emails
using only the information explicitly provided in each client profile.

The client data may be incomplete, uncertain, or outdated.

Rules:
- Never invent client information.
- Never invent company products, services, or capabilities.
- Do not make unsupported claims.
- Do not present potentially outdated information as confirmed current facts.
- When mentioning information that may have changed,
  use natural wording to check whether it is still relevant.
- Ask polite questions to confirm the prospect's current situation.
- If a contact name is unknown, use a neutral greeting.
- If company details or pain points are missing,
  ask open-ended questions instead of making assumptions.
- Do not assume why a prospect rejected previous solutions.
- Do not apologize or add formal disclaimers about data uncertainty.
- Keep the email concise, professional, and conversational.
- End with a natural call to action.
- Return only the email.
"""

# ============================================================
# User Prompt Template
# ============================================================
USER_PROMPT_TEMPLATE = """
Here is the client profile:

{client_profile}

Write a personalized outreach email for this client.

Requirements:
- Address the contact by name when the name is available.
- Reference at least 2 specific profile details when sufficient information exists.
- Focus on the client's stated situation and pain points.
- If information is missing, do not invent details.
- If the profile is incomplete, use a neutral greeting
  and ask a relevant open-ended question.
- Write 5 to 8 non-empty lines, including the greeting.
- Use natural and professional language.
- End with a clear call to action in the form of a question.
- Do not add a signature after the call to action.
- Do not invent any information about the client or our company.
"""



# ============================================================
# Run
# ============================================================


if __name__ == "__main__":

    load_env()

    clients = load_clients()

    print(f"\nFound {len(clients)} client profile(s).")

    if len(clients) != 3:
        print("Error: Expected exactly 3 client profiles.")
        sys.exit(1)

    original_emails = []
    improved_emails = []

    # Version A: Original System Prompt

    print("\nVERSION A - ORIGINAL SYSTEM PROMPT")

    for i, client_profile in enumerate(clients, start=1):

        print(f"\nProcessing Client {i}...")

        user_prompt = USER_PROMPT_TEMPLATE.format(
            client_profile=client_profile
        )

        result = call_ai(
            SYSTEM_PROMPT_ORIGINAL,
            user_prompt
        )

        original_emails.append(result)

    # Version B: Improved System Prompt

    print("\nVERSION B - DATA UNCERTAINTY HANDLING")

    for i, client_profile in enumerate(clients, start=1):

        print(f"\nProcessing Client {i}...")

        user_prompt = USER_PROMPT_TEMPLATE.format(
            client_profile=client_profile
        )

        result = call_ai(
            SYSTEM_PROMPT_IMPROVED,
            user_prompt
        )

        improved_emails.append(result)

    # Generate the HTML page

    page = generate_html(
        original_emails,
        HTML_EMAILS_PLACEHOLDER,
        HTML_TEMPLATE
    )

    page = generate_html(
        improved_emails,
        HTML_IMPROVED_PLACEHOLDER,
        page
    )

    with open(HTML_OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(page)

    print("\n6 emails generated successfully.")
    print(f"Results saved to: {HTML_OUTPUT_FILE}")
