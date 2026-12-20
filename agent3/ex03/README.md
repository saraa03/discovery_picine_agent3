# Agentic 3x0 — Feed the Machine

## Data vs Invention

**Tool used:** ChatGPT

### Test A — No Data, Generic Prompt

Hi [Prospect Name],

I hope you're doing well.

I'm reaching out to introduce our software solutions, designed to help healthcare organizations streamline operations, improve efficiency, and enhance patient experiences.

We'd love to learn more about your organization's needs and explore how our technology could support your goals.

Would you be available for a brief 15-minute call next week?

Looking forward to hearing from you.

Best regards,
[Your Name]
Sales Representative
[Company Name]

### Test B — With Real Data

Hi Sophie,

I hope you're doing well.

I’m reaching out because I understand that MediCare Solutions currently relies on Excel and paper-based patient records, which can create a heavy manual workload and make centralized data management challenging.

Our software solutions are designed to help businesses streamline their data management processes and reduce manual work.

With your Q3 audit approaching, I’d love to discuss how a centralized patient data system could support your operations.

Would you be available for a short conversation?

Best regards,
Sales Representative

---

## Reading the Room

### Step 2 — Without System Prompt

Hi Sophie,

I noticed that MediCare Solutions currently relies on Excel and paper-based patient records to manage patient data.
With 120 employees, the lack of a centralized system may contribute to your team's heavy manual workload.
We’d love to explore how a centralized patient data solution could help simplify your operations.
Would you be open to discussing your needs ahead of the Q3 audit?

Best regards,
[Your Name]

### Step 2 — With System Prompt

Hi Sophie,

I’m reaching out regarding MediCare Solutions’ current use of Excel and paper-based patient records.
With 120 employees, managing patient data without a centralized system can create a heavy manual workload.
We’d be interested in discussing how a centralized solution could help address these challenges.
I understand you’re looking for a solution before your Q3 audit.
Would you be available for a brief conversation to explore this further?

Best regards,
[Your Name]

---

## First Email

### System Prompt

```text
You are a professional sales representative at a software company.
Write natural, personalized outreach emails based only on client data.

Never invent client information or company capabilities.
No information about our products or services has been provided.
Do not describe our platform, software features, security, or expertise.
Discuss the client's needs and potential improvements without making claims.
If information is missing, do not guess.
Return only the email.
```

### User Prompt Template

```text
Here is the client profile:

{client_profile}

Write a personalized outreach email for this client.
Address the client by name.
Reference at least 2 specific details from the profile.
Focus on the client's current situation and pain point.
Write 5 to 8 non-empty lines, including the greeting.
Invite the client to discuss their needs.
End with a clear call to action in the form of a question.
Do not add a signature after the call to action.
Do not invent any information about the client or our company.
```

---

---

## Three Clients No Excuses

### Which client was the hardest to write for and why?

Client 3 was the hardest because the profile contained almost no usable information. The company name, industry, company size, current tools, pain points, and contact details were all marked as unknown. This made personalization challenging because the AI had to write a professional email without inventing information.

### Original System Prompt

```text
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
```

### System Prompt Addition for Outdated Data

```text
The client data may be incomplete, uncertain, or outdated.

- Do not present potentially outdated information as confirmed current facts.
- When mentioning information that may have changed,
  use natural wording to check whether it is still relevant.
- Ask polite questions to confirm the prospect's current situation.
- If company details or pain points are missing,
  ask open-ended questions instead of making assumptions.
- Do not apologize or add formal disclaimers about data uncertainty.
- Keep the email concise, professional, and conversational.
```

### Generated Emails

The original and improved versions for all three clients are generated automatically in `index.html`.

- Version A: Original System Prompt.
- Version B: Improved System Prompt with data uncertainty handling.

