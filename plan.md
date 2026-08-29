# plan.md — ClearanceGuard Engine (React + FastAPI + MongoDB)

## 1) Objectives
- Deliver a **clean, minimal, user-friendly** demo app for **ClearanceGuard Engine** (predictive preemption + immune memory) with **seeded data** and **end-to-end flow**.
- Prove the core engine workflow: **simulate → fixes/checklist → approve draft fix → record_outcome → graph grows live**.
- Integrate v1 essentials: **LLM reasoning**, **voice Q&A**, **Razorpay checkout (test mode)**, **Resend outbound email (test mode)**.
- Keep backend lean (MVP-grade), clearly label **seeded/mocked data** + **out-of-scope** in UI.

---

## 2) Implementation Steps

### Phase 1 — Core workflow POC (isolation; do not proceed until green)
**User stories**
1. As a developer, I can run one script and see a valid JSON risk response from the LLM for a seeded shipment.
2. As a developer, I can create a Razorpay test order and get back an order_id.
3. As a developer, I can send a Resend email to a verified address and receive an email_id.
4. As a developer, I can run deterministic rule checks and see the 3 contradiction types detected on seeded docs.
5. As a developer, I can persist a “record_outcome” event and see nodes/edges appended in MongoDB.

**Steps**
- Create `/app/backend/scripts/poc_core.py` that:
  - Loads `.env` (`EMERGENT_LLM_KEY`, `RAZORPAY_KEY_ID/SECRET`, `RESEND_API_KEY`, `SENDER_EMAIL`, `MONGODB_URI`).
  - Seeds one shipment + 4 docs (CI/PL/BL/COO) with intentionally planted defects.
  - Runs deterministic checks for:
    - Unit mismatch (autofix-eligible)
    - HS code mismatch
    - Missing certificate (human-approve only)
  - Calls Emergent LLM (streaming internally, assembled to final text) to produce **strict JSON**:
    `{score:0-100, reasons:[...], checklist:[{item,status,auto_fixable,action}], draft_fixes:[...]}`
  - Creates a Razorpay test order (small amount) and stores transaction stub.
  - Sends a Resend email containing the risk summary.
  - Writes a minimal “immune memory” graph update into MongoDB (new Pattern node + edges).
- Iterate prompt + JSON parsing until stable (hard fail if JSON invalid).
- Quick websearch/check: Razorpay order + signature verification best practice + Resend test-mode constraints.

**Exit criteria**
- Script returns: valid risk JSON, Razorpay order_id, Resend email_id; MongoDB shows inserted nodes/edges/outcome.

---

### Phase 2 — V1 app development (polished UI + minimal backend, seeded end-to-end)
**User stories**
1. As an ops/compliance user, I see a dashboard of shipments with clear hold-risk badges and statuses.
2. As a user, I can open a shipment and run **Simulate** to get a score, reasons, and a red/green checklist.
3. As a user, I can click **Approve draft fix** for auto-fixable defects and watch the checklist flip to green.
4. As a user, I can **Record Outcome** (cleared/held/rejected) and immediately see the graph gain a new node/edge.
5. As a user, I can ask via voice: “What’s this shipment’s hold risk?” and get a spoken answer.
6. As a user, I can view pricing and complete a **Razorpay test checkout**.
7. As a user, I can send an **email escalation draft/receipt** and see a success state + log.

**Backend (FastAPI + MongoDB; minimal but real)**
- Collections (MVP): `shipments, documents, rules, simulations, outcomes, graph_nodes, graph_edges, transactions, email_log`.
- Seed script `/app/backend/scripts/seed.py`:
  - ~10–18 shipments, 3 seeded contradiction cases (repeatable), initial rules (HS+country→certs), initial graph.
- REST endpoints:
  - `POST /api/simulate` (shipment_id + docs refs) → deterministic checks + LLM reasoning → store simulation.
  - `POST /api/approve-fix` (simulation_id + fix_ids) → apply draft fixes to stored docs → recompute checklist.
  - `POST /api/outcome` (shipment_id + actual_result + reason) → store outcome + append Pattern node/edges.
  - `GET /api/shipments` / `GET /api/shipments/{id}` (include latest simulation summary)
  - `GET /api/graph` (graph_snapshot: nodes+edges)
  - `POST /api/voice` (text question + shipment_id) → LLM answer text
  - `POST /api/payments/order` (Razorpay create order)
  - `POST /api/payments/verify` (verify signature for client callback)
  - `POST /api/email/send` (Resend send + log)
- LLM integration:
  - Use `emergentintegrations.llm.chat.LlmChat` with `stream_message()`.
  - Enforce JSON schema via prompt + server-side JSON parse + retry once.

**Frontend (React + Tailwind + shadcn; clean/minimal)**
- Call `design_agent` for a compact UI system (layout, typography, status colors, table patterns).
- Pages:
  - **Dashboard**: shipments table, risk badge, quick “Simulate” button.
  - **Shipment detail**: docs list, Simulate results panel (score + reasons), checklist with auto-fix toggles, Approve fix CTA.
  - **Graph panel** (right side): live nodes/edges; animate “add node/edge” on outcome record.
  - **Outcome modal**: record cleared/held/rejected; updates cost-avoided ticker.
  - **Voice drawer**: press-to-talk (Web Speech API STT), play spoken answer (TTS), transcript history.
  - **Pricing/Checkout**: tier card(s), ROI comparison, Razorpay button.
  - **Email**: send escalation draft/receipt; show log.
  - **Integrations (minimal)**: show REST endpoints + sample curl (no deep docs).
- Data honesty banners: “Seeded demo data; no real customs integration; certificates never auto-submitted.”

**Exit criteria**
- Full demo flow works from UI with seeded data and produces consistent outcomes; no broken states.

**Conclude Phase 2**
- Run `testing_agent_v3`: dashboard load → simulate → approve fix → outcome → graph update → voice Q&A → checkout test → send email.

---

### Phase 3 — Polish + robustness (still MVP, production-friendly structure)
**User stories**
1. As a user, I always understand what happened (clear errors, empty states, loading states).
2. As a user, I can replay the 3 seeded cases reliably without manual DB resets.
3. As a user, I can export the simulation dossier (JSON/PDF-lite) for a shipment.
4. As a user, I can filter/sort the dashboard by risk and status.
5. As a user, I can view “Immune memory” history for a shipment (matched patterns + outcomes).

**Steps**
- Improve resilience:
  - Idempotent seeding, consistent IDs, optimistic UI updates for graph.
  - LLM fallback copy if parsing fails (and log the failure).
  - Add server-side validation + tighter schemas.
- Visual polish:
  - Better graph layout, clearer legend, tooltips for node/edge types.
- Add “Dossier” export (download JSON + a simple printable view).

**Conclude Phase 3**
- Run `testing_agent_v3` again end-to-end + regression on 3 seeded contradiction cases.

---

## 3) Next Actions
1. Request user to provide test credentials:
   - `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET` (+ optional `RAZORPAY_WEBHOOK_SECRET` if we wire webhooks)
   - `RESEND_API_KEY`, `SENDER_EMAIL`, and 1–2 **verified recipient emails**
2. Start Phase 1 POC script implementation and iterate until exit criteria passes.
3. Call `design_agent` before building Phase 2 UI.

---

## 4) Success Criteria
- POC passes: LLM returns valid structured JSON; Razorpay order created; Resend email sent; MongoDB graph updated.
- V1 app: user can complete the full demo loop in under ~2 minutes:
  **Dashboard → Simulate → Approve fix → Record outcome → Graph grows → Voice answer → Checkout → Email sent**.
- Seeded 3 contradiction types are repeatable and clearly explained; auto-fix vs human-approve rules enforced.
- UI is clean/minimal: no clutter, strong status clarity, excellent empty/loading/error states.