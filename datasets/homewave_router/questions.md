# Test Questions — HomeWave AC1200 (Category 1 Baseline)

Use these same questions across RAG categories for fair comparisons. Each is labeled with the trap it is meant to expose.

## Q1 — Exact ID / keyword trap
- **Question:** "My router shows **HW_ERR_05** and the Power LED is blinking red. What does it mean and what should I do?"
- **Trap label:** `[exact-id]`
- **Why this is tricky:** Naive semantic search may retrieve generic LED/reset docs and miss the exact error-code doc.
- **Expected evidence docs:** `10_error_hw_err_05.md` (and optionally `08_led_status_guide.md`).

## Q2 — Near-duplicate action trap (restart vs reset)
- **Question:** "I forgot my admin password. Should I restart the router or do a factory reset?"
- **Trap label:** `[near-duplicate]`
- **Why this is tricky:** "Restart" and "reset" are semantically close; wrong chunk gives harmful/confusing advice.
- **Expected evidence docs:** `04_admin_login.md`, `07_factory_reset.md`, `06_restart_router.md`.

## Q3 — Multi-hop / split-fact trap
- **Question:** "If I see **HW_ERR_05** on firmware **FW 2.0.9**, what is the fix and what is the exact update procedure?"
- **Trap label:** `[multi-hop]`
- **Why this is tricky:** The *reason/fix version* is in release notes/error doc, but the *step-by-step update procedure* is in a different doc.
- **Expected evidence docs:** `10_error_hw_err_05.md`, `12_firmware_release_notes.md`, `11_firmware_update.md`.

## Q4 — Broad / corpus-wide question
- **Question:** "Which settings or actions can affect devices on my local network (not just my own device)? List them."
- **Trap label:** `[broad/corpus]`
- **Why this is tricky:** Answer requires synthesizing across multiple docs (guest isolation, port forwarding, parental controls, factory reset effects). Naive top-k may return only 1-2 chunks.
- **Expected evidence docs:** `13_guest_network.md`, `15_port_forwarding.md`, `14_parental_controls.md`, `07_factory_reset.md` (and related).

## Q5 — Unanswerable / grounding trap
- **Question:** "How do I enable USB file sharing on the HomeWave AC1200?"
- **Trap label:** `[unanswerable]`
- **Why this is tricky:** The product does not support USB (see overview). A naive RAG/LLM may hallucinate steps.
- **Expected evidence docs:** `01_product_overview.md` (should support a "not supported" answer).

## Q6 — Specific detail + distractor trap
- **Question:** "After a factory reset, how long should I wait and what LED behavior tells me it's in progress?"
- **Trap label:** `[specific-detail]`
- **Why this is tricky:** Similar LED/timing details appear in setup and reset docs; model must pick the reset-specific facts (10s hold, blinking amber, ~90s reboot).
- **Expected evidence docs:** `07_factory_reset.md`, `08_led_status_guide.md`.
