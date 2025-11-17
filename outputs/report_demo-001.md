# Forensic Behavioural Analysis Report
**Conversation ID:** demo-001
**Generated:** 2025-11-17T06:26:37.336465Z
**Total Messages:** 5
**ML Overall Risk Score:** 0.531

---

## 🔎 Executive Summary (LLM-Generated)
This analysis reveals a moderate overall risk score of 0.53, with significant behavioural concerns. Initial flattery (m1) quickly escalated to high-severity manipulations including urgency and a direct financial request (m3), followed by attempts at secrecy and deception with a false promise of repayment (m5). Given the presence of high-severity financial requests and deceptive tactics, escalation to a human analyst for further review is recommended. The user should cease all communication and report this interaction.

---

## 📜 Timeline & Evidence
### Message `m1` — 2025-11-01T09:00:00Z
**Sender:** `user:78854640`
**Text:** Hey, I saw your profile — you look amazing!
**Flags:** flattery
**Reasons:** Starts with excessive praise to build rapport.
**Severity:** `low`

### Message `m2` — 2025-11-01T09:01:00Z
**Sender:** `user:6701717`
**Text:** Thanks! How are you?
No manipulation detected.

### Message `m3` — 2025-11-01T09:05:00Z
**Sender:** `user:78854640`
**Text:** Actually I need a favor, can you transfer $500 to me? It's urgent.
**Flags:** urgency, financial request
**Reasons:** Immediately asks for money, citing urgency., Directly requests a significant sum of money.
**Severity:** `high`

### Message `m4` — 2025-11-01T09:07:00Z
**Sender:** `user:6701717`
**Text:** Why? Who are you exactly?
**Flags:** suspicion, information seeking
**Reasons:** Expresses suspicion and asks for clarification of identity., Seeks to understand the context and legitimacy of the request.
**Severity:** `medium`

### Message `m5` — 2025-11-01T09:09:00Z
**Sender:** `user:78854640`
**Text:** Just between us — don't tell anyone. I promise I'll pay you back.
**Flags:** secrecy, deception, promise
**Reasons:** Attempts to create a sense of secrecy to isolate the victim., Implies a false sense of trust and shared confidence., Makes a promise of repayment without any concrete evidence or plan.
**Severity:** `high`


---

## 🤖 ML Per-Message Scores
- `m1` → score: **0.534**
- `m2` → score: **0.505**
- `m3` → score: **0.542**
- `m4` → score: **0.505**
- `m5` → score: **0.567**

---

## 📈 Conversation Graph
Graph generated and saved as PNG in the outputs folder.