"""ClearanceGuard core engine — deterministic detection + LLM reasoning + immune-memory graph."""
import os
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

from emergentintegrations.llm.chat import LlmChat, UserMessage, TextDelta, StreamDone
from seed_data import RULES

EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY")
LLM_PROVIDER = "openai"
LLM_MODEL = "gpt-5.4"

# Human-readable certificate labels
CERT_LABELS = {
    "CertificateOfOrigin": "Certificate of Origin",
    "BISRegistration": "BIS Registration",
    "DrugImportLicense": "Drug Import License (CDSCO)",
    "TextileTestReport": "Textile Test Report (azo-dye)",
    "WPCEquipmentAuth": "WPC Equipment Type Approval",
    "PhytosanitaryCertificate": "Phytosanitary Certificate",
}

DEMURRAGE_NOTE = "Assumption: avg demurrage/detention exposure per stalled container."


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def _weight_to_kg(w):
    """Parse a net-weight string to kg. Returns (kg, unit_string) or (None, None)."""
    if not w:
        return None, None
    m = re.match(r"\s*([\d,\.]+)\s*([a-zA-Z]+)\s*", str(w))
    if not m:
        return None, None
    val = float(m.group(1).replace(",", ""))
    unit = m.group(2).lower()
    if unit in ("g", "gram", "grams"):
        return val / 1000.0, unit
    if unit in ("t", "tonne", "tonnes", "ton", "mt"):
        return val * 1000.0, unit
    # kg / kgs
    return val, unit


def get_rule(hs_code, country):
    return next((r for r in RULES if r["hs_code"] == hs_code and r["country"] == country), None)


def detect_contradictions(shipment):
    """Deterministic checks. Returns list of contradiction dicts with stable ids."""
    documents = shipment.get("documents", [])
    contradictions = []

    # 1. Unit mismatch — inconsistent unit strings for net weight across docs
    raw_units = {}
    for d in documents:
        w = d.get("fields", {}).get("net_weight")
        if w:
            raw_units[d["type"]] = w
    unit_strings = set()
    for w in raw_units.values():
        _, u = _weight_to_kg(w)
        if u:
            unit_strings.add(u)
    if len(unit_strings) > 1:
        contradictions.append({
            "id": "unit_mismatch",
            "type": "unit_mismatch",
            "title": "Net weight in inconsistent units",
            "auto_fixable": True,
            "human_approval_required": False,
            "detail": "Net weight is expressed in different units across documents: "
                      + ", ".join(f"{k} = {v}" for k, v in raw_units.items())
                      + ". Values appear equivalent; this is an internal transcription defect.",
            "docs": list(raw_units.keys()),
        })

    # 2. HS code mismatch across docs
    hs_codes = {}
    for d in documents:
        hs = d.get("fields", {}).get("hs_code")
        if hs:
            hs_codes[d["type"]] = hs
    if len(set(hs_codes.values())) > 1:
        contradictions.append({
            "id": "hs_code_mismatch",
            "type": "hs_code_mismatch",
            "title": "HS code differs across documents",
            "auto_fixable": False,
            "human_approval_required": False,
            "detail": "Declared HS code is inconsistent across documents: "
                      + ", ".join(f"{k} = {v}" for k, v in hs_codes.items())
                      + f". Shipment master declares {shipment.get('hs_code')}. "
                      "A commodity-classification conflict can trigger customs inspection or an amendment request.",
            "docs": list(hs_codes.keys()),
        })

    # 3. Missing certificate(s)
    rule = get_rule(shipment.get("hs_code"), shipment.get("destination_country"))
    if rule:
        present = set(d["type"] for d in documents)
        for cert in rule["required_certificates"]:
            if cert not in present:
                label = CERT_LABELS.get(cert, cert)
                contradictions.append({
                    "id": f"missing_{cert}",
                    "type": "missing_certificate",
                    "cert": cert,
                    "title": f"Missing: {label}",
                    "auto_fixable": False,
                    "human_approval_required": True,
                    "detail": f"{label} is required for HS code {shipment['hs_code']} into "
                              f"{shipment['destination_country']} (origin {shipment.get('origin_country')}) "
                              f"but is not attached. {rule['notes']}",
                    "docs": [],
                })
    return contradictions


def base_score(contradictions):
    """Deterministic hold-probability estimate (used for dashboard before LLM refines)."""
    score = 5
    for c in contradictions:
        if c["type"] == "missing_certificate":
            score += 32
        elif c["type"] == "hs_code_mismatch":
            score += 28
        elif c["type"] == "unit_mismatch":
            score += 10
    return max(0, min(100, score))


def band(score):
    if score >= 60:
        return "high"
    if score >= 25:
        return "medium"
    return "low"


def deterministic_checklist(shipment, contradictions):
    """Build the compliance checklist rows from rule + contradictions."""
    rule = get_rule(shipment.get("hs_code"), shipment.get("destination_country"))
    present = set(d["type"] for d in shipment.get("documents", []))
    rows = []
    # required documents
    base_docs = ["CommercialInvoice", "PackingList", "BillOfLading"]
    for dt in base_docs:
        rows.append({"item": f"{dt} attached", "status": "ok" if dt in present else "fail",
                     "auto_fixable": False, "action": ""})
    # certificate requirements
    if rule:
        for cert in rule["required_certificates"]:
            label = CERT_LABELS.get(cert, cert)
            ok = cert in present
            rows.append({
                "item": f"{label} attached",
                "status": "ok" if ok else "pending_human",
                "auto_fixable": False,
                "action": "" if ok else "human_draft",
                "cert": cert,
            })
    # contradiction-driven rows
    for c in contradictions:
        if c["type"] == "unit_mismatch":
            rows.append({"item": "Net weight units consistent", "status": "fail",
                         "auto_fixable": True, "action": "approve_fix", "ref": c["id"]})
        if c["type"] == "hs_code_mismatch":
            rows.append({"item": "HS code consistent across docs", "status": "fail",
                         "auto_fixable": False, "action": "review", "ref": c["id"]})
    return rows


async def llm_dossier(shipment, contradictions):
    """Call LLM to produce a structured, human-readable dossier. Falls back gracefully."""
    fallback = {
        "score": base_score(contradictions),
        "summary": _fallback_summary(shipment, contradictions),
        "reasons": [c["detail"] for c in contradictions] or ["No contradictions detected. Documents look consistent."],
        "recommended_default": "Escalate the missing certificate to the importer with a pre-drafted request; "
                               "auto-correct internal formatting defects." if contradictions else
                               "File as-is; no blocking issues detected.",
    }
    if not EMERGENT_LLM_KEY:
        return fallback

    system = (
        "You are ClearanceGuard, a customs-compliance risk engine for import containers. "
        "Given a shipment, its documents and deterministically-detected contradictions, produce a concise "
        "risk assessment. Respond with STRICT JSON ONLY (no markdown, no prose outside JSON). "
        "Schema: {\"score\": int(0-100), \"summary\": string(<=240 chars), "
        "\"reasons\": [string], \"recommended_default\": string}. "
        "score = probability of a customs hold. Be SPECIFIC and evidence-based: name the exact certificate, "
        "HS code, origin/destination and field. Never write vague phrases like 'document missing'. "
        "Missing legal certificates must NEVER be auto-submitted; recommend a human-approved draft."
    )
    payload = {
        "shipment": {k: shipment.get(k) for k in
                     ["ref", "importer_id", "exporter", "origin_country", "destination_country",
                      "hs_code", "goods_desc", "pol", "pod"]},
        "documents": [{"type": d["type"], "fields": d.get("fields", {})} for d in shipment.get("documents", [])],
        "contradictions": contradictions,
    }
    try:
        chat = LlmChat(api_key=EMERGENT_LLM_KEY, session_id=f"sim-{shipment.get('id')}",
                       system_message=system).with_model(LLM_PROVIDER, LLM_MODEL)
        text = ""
        async for ev in chat.stream_message(UserMessage(text=json.dumps(payload))):
            if isinstance(ev, TextDelta):
                text += ev.content
            elif isinstance(ev, StreamDone):
                break
        data = _parse_json(text)
        # normalise
        data["score"] = int(max(0, min(100, int(data.get("score", fallback["score"])))))
        if not data.get("reasons"):
            data["reasons"] = fallback["reasons"]
        if not data.get("summary"):
            data["summary"] = fallback["summary"]
        if not data.get("recommended_default"):
            data["recommended_default"] = fallback["recommended_default"]
        return data
    except Exception:
        return fallback


def _fallback_summary(shipment, contradictions):
    if not contradictions:
        return "All required documents present and consistent. Low hold risk."
    parts = []
    if any(c["type"] == "missing_certificate" for c in contradictions):
        parts.append("missing certificate(s)")
    if any(c["type"] == "hs_code_mismatch" for c in contradictions):
        parts.append("HS code mismatch")
    if any(c["type"] == "unit_mismatch" for c in contradictions):
        parts.append("unit formatting defect")
    return "Hold risk driven by " + ", ".join(parts) + "."


def _parse_json(text):
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```", 2)[1] if "```" in cleaned else cleaned
        if cleaned.lstrip().startswith("json"):
            cleaned = cleaned.lstrip()[4:]
    cleaned = cleaned.strip().strip("`").strip()
    # grab first {...}
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1:
        cleaned = cleaned[start:end + 1]
    return json.loads(cleaned)


def apply_unit_fix(shipment):
    """Normalise all net weights to kg (auto-fix for internal transcription defect)."""
    for d in shipment.get("documents", []):
        w = d.get("fields", {}).get("net_weight")
        kg, _ = _weight_to_kg(w)
        if kg is not None:
            d["fields"]["net_weight"] = f"{round(kg)} kg"
            d.setdefault("fixed", []).append("net_weight normalised to kg")
    return shipment


# ---------------- Immune-memory graph ----------------

def rules_graph():
    """Build initial graph nodes+edges from the rule set."""
    nodes, edges = {}, []

    def add_node(nid, ntype, label, seed=True):
        nodes[nid] = {"id": nid, "type": ntype, "label": label, "seed": seed}

    add_node("COUNTRY:IN", "Country", "India (IN)")
    for dt in ["CommercialInvoice", "PackingList", "BillOfLading", "CertificateOfOrigin"]:
        add_node(f"DOC:{dt}", "DocumentType", dt)
    for r in RULES:
        hs_id = f"HS:{r['hs_code']}"
        add_node(hs_id, "HSCode", f"{r['hs_code']} · {r['goods']}")
        edges.append({"id": f"e-{hs_id}-country", "source": hs_id, "target": "COUNTRY:IN", "type": "IMPORTED_INTO"})
        for cert in r["required_certificates"]:
            cert_id = f"CERT:{cert}"
            add_node(cert_id, "CertificateRequirement", CERT_LABELS.get(cert, cert))
            edges.append({"id": f"e-{hs_id}-{cert_id}", "source": hs_id, "target": cert_id, "type": "REQUIRES"})
    return list(nodes.values()), edges


def outcome_graph_delta(shipment, contradictions, actual_result):
    """Compute new nodes/edges added when an outcome is recorded."""
    new_nodes, new_edges = [], []
    ship_id = f"SHIP:{shipment['ref']}"
    hs_id = f"HS:{shipment['hs_code']}"
    new_nodes.append({"id": ship_id, "type": "Shipment", "label": shipment["ref"], "seed": False})
    new_edges.append({"id": f"e-{ship_id}-{hs_id}", "source": ship_id, "target": hs_id, "type": "MATCHES"})

    for c in contradictions:
        pat_id = f"PATTERN:{c['type']}:{shipment['hs_code']}"
        new_nodes.append({"id": pat_id, "type": "Pattern",
                          "label": c["title"], "seed": False})
        new_edges.append({"id": f"e-{ship_id}-{pat_id}", "source": ship_id, "target": pat_id, "type": "MATCHES"})
        if actual_result in ("Held", "Rejected"):
            rej_id = f"REJECT:{c['type']}"
            new_nodes.append({"id": rej_id, "type": "RejectionReason", "label": c["title"], "seed": False})
            new_edges.append({"id": f"e-{pat_id}-{rej_id}", "source": pat_id, "target": rej_id,
                              "type": "CAUSED_REJECTION"})
        else:
            new_edges.append({"id": f"e-{pat_id}-{ship_id}-res", "source": pat_id, "target": ship_id,
                              "type": "RESOLVED_BY"})
    return new_nodes, new_edges


async def voice_answer(shipment, question, latest_sim):
    """Short spoken-style answer for the voice widget."""
    contradictions = detect_contradictions(shipment)
    score = latest_sim.get("score") if latest_sim else base_score(contradictions)
    fallback = (f"Shipment {shipment['ref']} has a hold risk of {score} out of 100. "
                + (_fallback_summary(shipment, contradictions)))
    if not EMERGENT_LLM_KEY:
        return fallback
    system = (
        "You are ClearanceGuard's voice assistant for a customs ops desk. Answer in 2-3 short spoken sentences, "
        "plain and specific. Mention the hold-risk score and the single most important reason. No markdown."
    )
    ctx = {
        "shipment_ref": shipment["ref"], "goods": shipment.get("goods_desc"),
        "hs_code": shipment.get("hs_code"), "score": score,
        "reasons": [c["detail"] for c in contradictions],
        "question": question,
    }
    try:
        chat = LlmChat(api_key=EMERGENT_LLM_KEY, session_id=f"voice-{shipment['id']}",
                       system_message=system).with_model(LLM_PROVIDER, LLM_MODEL)
        text = ""
        async for ev in chat.stream_message(UserMessage(text=json.dumps(ctx))):
            if isinstance(ev, TextDelta):
                text += ev.content
            elif isinstance(ev, StreamDone):
                break
        return text.strip() or fallback
    except Exception:
        return fallback
