# Chai — Product & Engineering Roadmap

**Purpose of this document:** hand this to an engineering agent (e.g. Claude Code) as the source of truth for building Chai from scratch. It defines phases, acceptance criteria, and the core data structures each phase depends on. Do not skip ahead to a later phase until the current phase's acceptance test passes.

**Companion file:** `chai-week-zero-workbook.xlsx` (Capability Matrix, Intent Benchmark, Privacy Data Map, Model Economics Registry). Phase 0 below produces/validates that workbook. Treat it as living data, not a one-time artifact.

---

## Guiding principles (do not violate these while building)

1. **The executor determines reality. The model explains reality.** No LLM call is ever allowed to assert that an action succeeded. Every action handler returns a typed `ExecutionResult`; the language layer maps that enum to a sentence. Enforce this as a lint rule, not a convention.
2. **Confirmation strength scales inversely with reversibility and verifiability.** The less reversible and less verifiable an action is, the higher its required confirmation level. This is computed from `ChannelCapability`, not hardcoded per action.
3. **Durability score gates what Chai depends on.** Core experience = A/B capabilities only (sanctioned APIs, entitlements, deep-links). C (permission-heavy/default-handler) may enhance the product. D (fragile UI automation / ToS-risk workarounds) must never be something the company depends on for a core flow.
4. **Don't build an assistant. Build a small number of intents that feel impossibly good.** The single flagship milestone for the entire early roadmap is: *"Send Mom the last photo" works ridiculously well, end to end.*
5. **Minimum necessary context, short retention by default, explicit permission boundaries.** Resolve identity and intent on-device wherever feasible; send a model only the minimum needed to reason about the current request, not bulk personal data.
6. **Cost is measured as cost-per-successfully-completed-intent, not cost-per-request.** A cheap model that causes retries or wrong actions is more expensive than an accurate one.

---

## Phase 0 — Platform & Product Feasibility (Week 0, before any app code)

**Goal:** know what's actually buildable before writing the planner, memory system, UI, or beta infrastructure.

### Deliverables (all four required before Phase 1 starts)
1. **Capability Matrix** — for every (Intent × Platform × Channel) combination in scope: `can_read`, `can_send_background`, `can_prepare_send`, `can_attach_media`, `can_verify_delivery`, `can_undo`, `requires_foreground`, `requires_default_handler`, `confirmation_level`, `user_friction`, `technical_feasibility`, `policy_stability`, `durability_score (A–D)`, `estimated_cost`, `poc_result`, `last_verified`, `next_review`, `source`. Populate with real throwaway PoC code for every yellow/red cell — don't trust documentation alone.
2. **Intent Benchmark** — the first 20–30 things Chai must accomplish, tagged MVP-A (must ship) vs MVP-B (experimental/deferred).
3. **Privacy/Data Map** — for each data class (contacts, message content, photos, calendar, location, telemetry): where it lives on-device, what reaches the backend, what reaches a model provider, retention per tier, minimization strategy.
4. **Model Economics Registry** — versioned, queryable at runtime (not hardcoded): `model_id, provider, input_cost_per_million, cached_input_cost, output_cost_per_million, latency_class, capability_class, privacy_policy, effective_from, effective_until, last_verified_at`.

### Specific PoCs to run in Phase 0 (do not skip these — they are the highest-risk unknowns)
- iOS: confirm `whatsapp://send?phone=...&text=...` deep-link pre-fill behavior on current iOS version.
- Android: confirm equivalent WhatsApp intent/deep-link behavior; separately spike (but do not ship) an Accessibility-based auto-send to understand the actual fragility/ToS exposure — this stays in the matrix as Durability D, reference only.
- Android: prototype the default-SMS/Assistant-handler flow far enough to see the real onboarding friction (not just the permission dialog — the actual "replace your texting app" moment).
- iOS: request the CarPlay "voice-based conversational app" entitlement and get a minimal app running in the CarPlay Simulator; confirm current restrictions (voice-only, no text/imagery in responses) against the latest CarPlay Developer Guide, since this is product-defining for any flow that generates visual content.
- Gmail: confirm OAuth send/read scopes work end-to-end with a throwaway script.
- Calendar (EventKit / CalendarContract): confirm create/update/delete/find round-trip on both platforms.
- Photos: confirm "get most recent photo" access pattern and permission model on both platforms.

### Acceptance test for Phase 0
The Capability Matrix has no cell marked "assumed" — every cell is PASS / FAIL / RESEARCH with a PoC artifact backing it, a durability score, and a next-review date.

---

## Phase 1 — Chai Core (voice → structured intent, no real actions yet)

**Goal:** a local prototype that understands commands reliably, even with mocked actions.

### Build
1. **Push-to-talk interface.** One button. Press → speak → response. No wake word yet.
2. **Speech-to-text.** Must not interrupt the user mid-sentence.
3. **Intent parser.** LLM output is constrained to structured JSON, never freeform prose:
   ```json
   {
     "intent": "send_media",
     "recipient": "Mom",
     "media_query": { "type": "photo", "selector": "latest" },
     "message": null,
     "confidence": 0.0
   }
   ```
4. **Action planner.** Maps parsed intent → ordered capability calls, e.g. `resolve_contact → find_photo → choose_channel → confirm → send`.
5. **Conversation state.** Corrections update the existing request rather than restarting it (`"No, Mike from work"` repairs state, doesn't reset the conversation).
6. **Model routing (basic).** Route through the Model Economics Registry from day one, even with just two tiers (cheap/deterministic vs. capable). Don't hardcode a single model.

### Acceptance test
Chai understands ≥25 phrasing variations across 5 core intents. No real app integration required yet — actions can be mocked/logged.

---

## Phase 2 — Identity Engine (build this earlier than instinct suggests)

**Goal:** Chai understands *who people are*, not just fuzzy-matches a contact list. Run this as a parallel track to the Action Engine, not a subtask of it.

### Build
- A local **Person Graph**: explicit aliases, relationship terms ("wife," "Mike from work"), contact metadata, interaction frequency/recency, preferred channel, confidence score.
- Confidence-gated resolution:
  - `>95%` confidence → proceed
  - `70–95%` → quick confirmation
  - `<70%` → ask which person
- Corrections strengthen the graph for future requests, not just the current one.
- Support: names, relationships ("my wife"), pronoun/context resolution ("him," "send it to her"), groups ("the soccer parents"), disambiguation prompts.

### Acceptance test
Run 100 contact-resolution test cases. Target: **wrong-person execution rate ≈ zero**, and a high correct-resolve-or-clarify rate. Do not chase a flat 95% global accuracy number — a model that asks one short clarifying question when genuinely unsure is a better outcome than one that guesses confidently and sends to the wrong "Mike." Treat any wrong-recipient send as a P0 bug, not a metric miss.

---

## Phase 3 — First Real Action: "Send Mom the last photo"

**Goal:** this is the flagship milestone for the entire roadmap. Do not proceed to Phase 4 until this works end to end, reliably, across phrasing variants.

### Build
- `GET_MEDIA(type=photo, selector=latest)` capability
- `RESOLVE_PERSON("Mom")` via the Identity Engine
- `SEND_MEDIA(recipient, media, message, channel)` capability, respecting the channel's `ChannelCapability` record from Phase 0
- Confirmation flow appropriate to the channel's confirmation level
- Typed `ExecutionResult` returned from every action (see schema below) — the language layer is only allowed to say "Sent" on `VERIFIED`.

### Phrasing variants to test (don't hardcode one sentence)
"Send Mom the last photo." / "Send the picture I just took to Mom." / "Text Mom that photo." / "Send Mom my newest picture." / "Send Mom the last three photos." / "Send Mom that picture and say 'look who I ran into.'"

### Acceptance test
Record a side-by-side: same request, same phone, Siri vs. Chai. Chai should clearly win on task completion — this is your internal go/no-go signal to keep building, and later your first real marketing proof point.

---

## Phase 4 — Messaging Becomes a System

**Goal:** generalize from one workflow to a small family of primitives, expanding architecture rather than bolting on random features.

### Build
Core actions: `SEND_TEXT`, `SEND_MEDIA`, `REPLY_MESSAGE`, `READ_MESSAGE`, `FIND_MESSAGE`, `CALL_PERSON`.

Resulting capability set enables: "Tell Mom I'm leaving now." / "Reply and tell him Thursday works." / "What did Sarah just say?" / "Send Mike those pictures." / "Call Dad." / "Find the address Rachel sent me."

**Important constraint from Phase 0:** `READ_MESSAGE` and `FIND_MESSAGE` are almost certainly blocked or heavily constrained on both platforms (see Capability Matrix). Do not build the rest of Phase 4 assuming these work — gate them behind their own PoC status and keep them out of the MVP-A benchmark until the matrix says PASS.

### Channel priority (don't chase 15 messaging apps)
Start with channels where reliability is achievable: SMS/iMessage-style system messaging, Email, WhatsApp (prepared-handoff only, per Phase 0's durability scoring). Add Telegram/Slack only if they have real bot/user APIs — do not add channels that require Accessibility-based automation.

---

## Phase 5 — Memory & Context

**Goal:** make Chai handle pronouns and implicit references correctly — this is a major perceived-intelligence lever.

### Build
A context engine holding: `recent_people`, `recent_messages`, `recent_media`, `recent_apps`, `current_location_context`, `calendar_context`, `current_destination`, `conversation_context`, `current_media`.

Distinguish three retention tiers explicitly (this maps directly to the Privacy Data Map from Phase 0):
- **Working context** — current conversation only, cleared aggressively
- **Short-term history** — session/day scale
- **Explicit long-term memory** — only what the user has clearly asked to persist (e.g. the Person Graph)

Never default to "store everything forever."

### Acceptance test
"Send that to Mom." resolves correctly to the last-referenced media. "What did he say?" resolves "he" correctly. "Send her the same thing" repeats the prior action's content to a new recipient.

---

## Phase 6 — Calendar

### Build
`CREATE_EVENT`, `UPDATE_EVENT`, `DELETE_EVENT`, `FIND_EVENT`, `FIND_AVAILABLE_TIME` against EventKit (iOS) / CalendarContract (Android) — both scored Durability A in Phase 0, so these should be highly reliable.

### Milestone
A true multi-app chain: "Tell Mike Thursday works and put it on my calendar" — messaging + calendar in one intent.

---

## Phase 7 — Maps & Places

### Build
`NAVIGATE`, `SEARCH_PLACE`, `SEARCH_ALONG_ROUTE`, `GET_ETA`, `SHARE_ETA`, `ADD_STOP`.

### Milestone
This is where the original driving use case fully lands: "Find coffee on the way," "What's my ETA," "Tell Sarah I'll be there in 20 minutes."

**Car integration checkpoint:** by this phase, `activateChai(source)` should already support non-touchscreen sources (`action_button`, `headset_button`, `carplay`, `android_auto`), and the CarPlay entitlement from Phase 0 should be in active use. Remember the hard constraint: CarPlay voice-conversational apps must not show text or imagery in responses — any flow that generates a visual (e.g. Phase 8/9's image generation) needs a voice-only confirmation path in-car, with the visual surfacing on the phone screen afterward.

---

## Phase 8 — Multi-Intent Orchestration

**Goal:** this is where Chai stops feeling like a voice command list and starts feeling like an assistant.

### Build
Planner support for chains like:
"Find the restaurant Sarah sent me, send it to Mike, and start directions." →
`search_messages(Sarah) → extract_place → resolve_person(Mike) → send_message(place) → navigate(place)`

And context-triggered reasoning:
"I'm running late." → combine `current_destination + calendar_event + ETA + event_participants` → "You're about 14 minutes late for dinner with Sarah. Want me to tell her?"

---

## Phase 9 — Capability Architecture Formalization

**Goal:** lock in the abstraction every prior phase has been building toward, before adding higher-stakes actions (purchases, etc.).

### Core schemas (implement these as real typed structures, not conventions)

**Capability interface:**
```
Capability
├── name
├── input_schema
├── permissions
├── risk_level
├── execute()
├── verify()
└── undo()
```

**ChannelCapability** (one per channel, drives planner decisions — this is not an implementation detail, it's the thing that determines what experience is even possible):
```
ChannelCapability
├── platform
├── can_send_silently
├── can_prepare_send
├── can_read
├── can_search_history
├── can_attach_media
├── can_verify_delivery
├── can_undo
├── requires_user_confirmation
├── requires_default_handler
└── policy_constraints
```

**ExecutionResult** (the truthfulness contract, enforced structurally):
```
ExecutionResult
├── PREPARED   → "Ready in WhatsApp."
├── SUBMITTED  → "I've submitted it."
├── VERIFIED   → "Sent."
├── FAILED     → "It didn't go through."
├── CANCELLED  → "Cancelled."
└── UNKNOWN    → "I couldn't confirm whether it went through."
```
Enforce with a lint/CI rule: no code path may emit a success-toned user-facing string without a corresponding `ExecutionResult.VERIFIED` (or an explicit, honest `PREPARED`/`SUBMITTED` framing). The LLM never decides success — it only renders the enum.

**ModelRegistry** (queried by the router at request time, not hardcoded):
```
ModelRegistry
├── model_id
├── provider
├── input_cost_per_million
├── cached_input_cost
├── output_cost_per_million
├── latency_class
├── capability_class
├── privacy_policy
├── effective_from
├── effective_until
└── last_verified_at
```

### Router objective
Optimize for **lowest expected cost of successful completion**, not cheapest capable model:
```
Expected Completion Cost =
  model_cost
  + retry_probability × retry_cost
  + escalation_probability × escalation_cost
  + failure_probability × failure_penalty
```
For low-stakes, high-confidence intents (known contact, simple send), route to the cheapest tier. For intents where a wrong decision carries reputational cost (sending to the wrong person), intentionally pay for a stronger model. Escalation path: on-device deterministic logic → small/cheap model → stronger model only on ambiguity or complex planning.

---

## Phase 10 — Safety / Confirmation Engine

### Build
Confirmation tiers, derived from `ChannelCapability` + action risk, not hardcoded per-intent:
- **Level 0 — no confirmation.** Low-risk, reversible ("Play Spotify," "Pause").
- **Level 1 — confirm conversationally.** External communication ("Message Sarah that I'm late" → "Send?").
- **Level 2 — preview explicitly.** Higher-stakes content ("Email my boss…" → show/speak the final content before sending).
- **Level 3 — explicit transactional confirmation.** Money/irreversible ("Book that flight" → state flight, price, time → explicit purchase confirmation).

**Rule:** the less reversible and less verifiable an action is, the stronger the confirmation requirement — compute this from `ChannelCapability.can_verify_delivery` and `can_undo`, don't set it by hand per intent.

---

## Phase 11 — Reliability Layer

**Goal:** this is less glamorous than new features and more important than most of them.

### Build
- **Verification.** After every action, confirm it actually completed — never claim success without evidence (this is Phase 9's `ExecutionResult` contract in practice).
- **Retry.** Intelligent retry on transient API failures.
- **Recovery.** User corrections ("No, not Sarah Johnson") repair in-flight state rather than restarting the request.
- **Undo.** Where `ChannelCapability.can_undo` is true, support it. Where it's false (most messaging sends), Chai must know this *before* execution and raise the confirmation threshold accordingly — never imply an action is reversible when it isn't.
- **Idempotency.** A retried "Send Mom this picture" must not send three times.

---

## Phase 12 — Beta

### Build
Recruit 20–50 users. Instruction to testers: *"Whenever you're about to open an app to do something simple, try asking Chai first."*

Track every request, categorized: `SUCCESS`, `FAILED_UNSUPPORTED`, `FAILED_UNDERSTANDING`, `FAILED_CONTACT`, `FAILED_PERMISSION`, `FAILED_INTEGRATION`, `USER_CANCELLED`.

### Primary metric
**Intent Completion Rate.** Secondary: median time to completion, clarification questions per request, manual taps required, incorrect-action rate, requests per active user, repeat intents, and — critically — **requests users attempt that Chai doesn't support**, which becomes your roadmap automatically.

### Also instrument (from Phase 9's economics work)
**Cost per successfully completed intent**, per model tier, per intent type. This is what lets you tune the router objective with real data instead of assumptions.

---

## Phase 13 — Siri/Gemini Benchmark Suite

### Build
An internal, versioned suite of ~100 tasks across categories: Communication, Photos, Calendar, Navigation, Files, Music, Search, Context, Multi-step, Corrections. Run it on every release.

**Goal: beat Siri/Gemini on task completion, not on general intelligence.** This is not the same competition as a general chatbot benchmark — don't get pulled into measuring the wrong thing.

---

## What NOT to build (explicit non-goals, revisit only with strong evidence)

- Custom foundation model — use existing models via the Model Registry.
- Wake word — push-to-talk (and later, car hardware buttons) is sufficient.
- Custom hardware.
- Broad "automate anything on any app" via screen-reading agents — fragile, high-maintenance, and this is exactly the space Apple/Google are now building at the OS level with resources a startup can't match.
- General-knowledge chatbot competing with ChatGPT/ Siri/Gemini's Q&A surface — not the wedge.
- Avatar/personality system — irrelevant until the assistant reliably works.
- Any capability scored **Durability D** (fragile UI automation, ToS-risk workarounds) as a *depended-on* core flow. Reference-only, clearly labeled, opt-in at most.
- Silent background send on closed messaging platforms (WhatsApp, iMessage-from-Android) — blocked by iOS sandboxing and/or platform ToS, not by engineering effort. The real unlock here is a platform partnership (a sanctioned App Intent/AppFunction from Meta), not a workaround.

---

## Sequencing summary (for Claude Code's own planning)

| Block | Phases | Milestone |
|---|---|---|
| A | 0 | Capability Matrix, Intent Benchmark, Privacy Map, Model Registry all populated with real PoC results |
| B | 1–3 | "Send Mom the last photo" works reliably across phrasing variants, with truthful confirm/verify states |
| C | 4–5 | ~10 excellent communication intents, working pronoun/context resolution |
| D | 6–8 | Calendar + Maps integrated; "I'm running late" works as a correct multi-app chain |
| E | 9–11 | Capability/ChannelCapability/ExecutionResult/ModelRegistry formalized; confirmation and reliability layers in place |
| F | 12–13 | 20–50 beta users live; Intent Completion Rate and cost-per-success tracked; Siri/Gemini benchmark suite running on every release |

**Do not start Block B until Block A's four deliverables exist as real, PoC-backed artifacts — not assumptions.**
