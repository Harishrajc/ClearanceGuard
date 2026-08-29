from fastapi import FastAPI, APIRouter, HTTPException, Request
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import asyncio
import logging
from pathlib import Path
from pydantic import BaseModel
from typing import List, Optional
import uuid

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

import engine
from seed_data import SHIPMENTS, IMPORTERS, PORTS, RULES, ORG, PRICING_TIERS

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI(title="ClearanceGuard Engine")
api_router = APIRouter(prefix="/api")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ---------- integration config (keys may be absent -> awaiting) ----------
def _rzp_ready():
    return bool(os.environ.get("RAZORPAY_KEY_ID") and os.environ.get("RAZORPAY_KEY_SECRET"))

def _resend_ready():
    return bool(os.environ.get("RESEND_API_KEY"))


IMPORTER_MAP = {i["id"]: i for i in IMPORTERS}


# ---------------- seeding ----------------
async def seed_if_empty(force=False):
    count = await db.shipments.count_documents({})
    if count > 0 and not force:
        return
    await db.shipments.delete_many({})
    await db.graph_nodes.delete_many({})
    await db.graph_edges.delete_many({})
    await db.simulations.delete_many({})
    await db.outcomes.delete_many({})
    await db.email_log.delete_many({})
    await db.meta.delete_many({})

    for s in SHIPMENTS:
        doc = {k: v for k, v in s.items()}
        contradictions = engine.detect_contradictions(doc)
        doc["hold_probability"] = engine.base_score(contradictions)
        doc["risk_band"] = engine.band(doc["hold_probability"])
        importer = IMPORTER_MAP.get(doc["importer_id"], {})
        doc["importer_name"] = importer.get("name", doc["importer_id"])
        doc["pol_name"] = PORTS.get(doc["pol"], doc["pol"])
        doc["pod_name"] = PORTS.get(doc["pod"], doc["pod"])
        await db.shipments.insert_one(doc)

    nodes, edges = engine.rules_graph()
    if nodes:
        await db.graph_nodes.insert_many([dict(n) for n in nodes])
    if edges:
        await db.graph_edges.insert_many([dict(e) for e in edges])
    await db.meta.insert_one({"_id": "impact", "cost_avoided_inr": 0, "outcomes_recorded": 0})
    logger.info("Seeded %d shipments, %d nodes, %d edges", len(SHIPMENTS), len(nodes), len(edges))


def clean(doc):
    if not doc:
        return doc
    doc.pop("_id", None)
    return doc


# ---------------- models ----------------
class SimulateReq(BaseModel):
    shipment_id: str

class ApproveFixReq(BaseModel):
    shipment_id: str
    fix_id: str

class OutcomeReq(BaseModel):
    shipment_id: str
    actual_result: str  # Cleared | Held | Rejected
    reason: Optional[str] = ""

class VoiceReq(BaseModel):
    shipment_id: str
    question: str

class OrderReq(BaseModel):
    tier_id: str
    shipment_id: Optional[str] = None

class VerifyReq(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str

class EmailReq(BaseModel):
    recipient_email: str
    subject: str
    html_content: str
    shipment_id: Optional[str] = None


# ---------------- routes ----------------
@api_router.get("/")
async def root():
    return {"service": "ClearanceGuard Engine", "status": "ok"}


@api_router.get("/config")
async def config():
    return {
        "razorpay_ready": _rzp_ready(),
        "resend_ready": _resend_ready(),
        "razorpay_key_id": os.environ.get("RAZORPAY_KEY_ID", ""),
        "org": ORG,
    }


@api_router.post("/seed")
async def reseed():
    await seed_if_empty(force=True)
    return {"status": "reseeded"}


@api_router.get("/stats")
async def stats():
    shipments = await db.shipments.find({}, {"_id": 0}).to_list(1000)
    at_risk = [s for s in shipments if s.get("hold_probability", 0) >= 25]
    avg = round(sum(s.get("hold_probability", 0) for s in shipments) / max(1, len(shipments)))
    meta = await db.meta.find_one({"_id": "impact"}) or {}
    exposure = sum(
        s.get("demurrage_per_day_inr", 0) * max(0, s.get("free_days_total", 0) - s.get("free_days_used", 0)) * 0 +
        s.get("demurrage_per_day_inr", 0) * 3  # illustrative 3-day exposure per at-risk container
        for s in at_risk
    )
    last_outcome = await db.outcomes.find_one({}, {"_id": 0}, sort=[("created_at", -1)])
    return {
        "total_shipments": len(shipments),
        "at_risk": len(at_risk),
        "avg_hold_probability": avg,
        "monthly_exposure_inr": exposure,
        "cost_avoided_inr": meta.get("cost_avoided_inr", 0),
        "outcomes_recorded": meta.get("outcomes_recorded", 0),
        "last_outcome": last_outcome,
        "demurrage_note": engine.DEMURRAGE_NOTE,
    }


@api_router.get("/shipments")
async def list_shipments(status: Optional[str] = None, risk: Optional[str] = None):
    q = {}
    if status and status != "all":
        q["status"] = status
    if risk and risk != "all":
        q["risk_band"] = risk
    items = await db.shipments.find(q, {"_id": 0, "documents": 0}).to_list(1000)
    items.sort(key=lambda s: s.get("hold_probability", 0), reverse=True)
    return items


@api_router.get("/shipments/{shipment_id}")
async def get_shipment(shipment_id: str):
    s = await db.shipments.find_one({"id": shipment_id}, {"_id": 0})
    if not s:
        raise HTTPException(404, "Shipment not found")
    contradictions = engine.detect_contradictions(s)
    latest_sim = await db.simulations.find_one({"shipment_id": shipment_id}, {"_id": 0},
                                               sort=[("created_at", -1)])
    s["contradictions"] = contradictions
    s["latest_simulation"] = latest_sim
    s["rule"] = engine.get_rule(s.get("hs_code"), s.get("destination_country"))
    return s


@api_router.post("/simulate")
async def simulate(req: SimulateReq):
    s = await db.shipments.find_one({"id": req.shipment_id}, {"_id": 0})
    if not s:
        raise HTTPException(404, "Shipment not found")
    contradictions = engine.detect_contradictions(s)
    dossier = await engine.llm_dossier(s, contradictions)
    checklist = engine.deterministic_checklist(s, contradictions)
    sim = {
        "id": str(uuid.uuid4()),
        "shipment_id": req.shipment_id,
        "score": dossier["score"],
        "band": engine.band(dossier["score"]),
        "summary": dossier["summary"],
        "reasons": dossier["reasons"],
        "recommended_default": dossier["recommended_default"],
        "checklist": checklist,
        "contradictions": contradictions,
        "created_at": engine.now_iso(),
    }
    await db.simulations.insert_one(dict(sim))
    sim.pop("_id", None)
    # update shipment risk with refined score
    await db.shipments.update_one({"id": req.shipment_id},
                                  {"$set": {"hold_probability": dossier["score"],
                                            "risk_band": engine.band(dossier["score"])}})
    return sim


@api_router.post("/approve-fix")
async def approve_fix(req: ApproveFixReq):
    s = await db.shipments.find_one({"id": req.shipment_id})
    if not s:
        raise HTTPException(404, "Shipment not found")
    clean(s)
    if req.fix_id == "unit_mismatch":
        engine.apply_unit_fix(s)
    else:
        raise HTTPException(400, "Only internal transcription defects can be auto-fixed. "
                                 "This item requires human review or a human-approved draft.")
    # recompute
    contradictions = engine.detect_contradictions(s)
    score = engine.base_score(contradictions)
    s["hold_probability"] = score
    s["risk_band"] = engine.band(score)
    await db.shipments.replace_one({"id": req.shipment_id}, s)
    checklist = engine.deterministic_checklist(s, contradictions)
    return {"status": "fixed", "shipment_id": req.shipment_id,
            "contradictions": contradictions, "checklist": checklist,
            "hold_probability": score, "risk_band": engine.band(score)}


@api_router.get("/graph")
async def get_graph():
    nodes = await db.graph_nodes.find({}, {"_id": 0}).to_list(2000)
    edges = await db.graph_edges.find({}, {"_id": 0}).to_list(4000)
    return {"nodes": nodes, "edges": edges}


@api_router.post("/outcome")
async def record_outcome(req: OutcomeReq):
    s = await db.shipments.find_one({"id": req.shipment_id}, {"_id": 0})
    if not s:
        raise HTTPException(404, "Shipment not found")
    if req.actual_result not in ("Cleared", "Held", "Rejected"):
        raise HTTPException(400, "actual_result must be Cleared, Held or Rejected")
    contradictions = engine.detect_contradictions(s)
    new_nodes, new_edges = engine.outcome_graph_delta(s, contradictions, req.actual_result)

    # insert only genuinely new nodes/edges
    added_nodes, added_edges = [], []
    for n in new_nodes:
        exists = await db.graph_nodes.find_one({"id": n["id"]})
        if not exists:
            await db.graph_nodes.insert_one(dict(n))
            added_nodes.append(n)
    for e in new_edges:
        exists = await db.graph_edges.find_one({"id": e["id"]})
        if not exists:
            await db.graph_edges.insert_one(dict(e))
            added_edges.append(e)

    # cost avoided: if we prevented a hold (Cleared after being at-risk), credit avoided demurrage
    credited = 0
    if req.actual_result == "Cleared" and s.get("hold_probability", 0) >= 25:
        credited = s.get("demurrage_per_day_inr", 0) * 3  # illustrative 3 days saved
    await db.meta.update_one({"_id": "impact"},
                             {"$inc": {"cost_avoided_inr": credited, "outcomes_recorded": 1}}, upsert=True)

    outcome = {
        "id": str(uuid.uuid4()),
        "shipment_id": req.shipment_id,
        "shipment_ref": s["ref"],
        "actual_result": req.actual_result,
        "reason": req.reason,
        "credited_inr": credited,
        "new_node_ids": [n["id"] for n in added_nodes],
        "new_edge_ids": [e["id"] for e in added_edges],
        "created_at": engine.now_iso(),
    }
    await db.outcomes.insert_one(dict(outcome))
    outcome.pop("_id", None)
    await db.shipments.update_one({"id": req.shipment_id}, {"$set": {"status": req.actual_result}})
    meta = await db.meta.find_one({"_id": "impact"}) or {}
    return {"outcome": outcome, "added_nodes": added_nodes, "added_edges": added_edges,
            "cost_avoided_inr": meta.get("cost_avoided_inr", 0)}


@api_router.post("/voice")
async def voice(req: VoiceReq):
    s = await db.shipments.find_one({"id": req.shipment_id}, {"_id": 0})
    if not s:
        raise HTTPException(404, "Shipment not found")
    latest_sim = await db.simulations.find_one({"shipment_id": req.shipment_id}, {"_id": 0},
                                               sort=[("created_at", -1)])
    answer = await engine.voice_answer(s, req.question, latest_sim)
    return {"answer": answer}


# ---------------- pricing / payments ----------------
@api_router.get("/pricing")
async def pricing():
    return {"tiers": PRICING_TIERS, "razorpay_ready": _rzp_ready(),
            "avg_demurrage_per_day_inr": 5000, "note": engine.DEMURRAGE_NOTE}


@api_router.post("/payments/order")
async def create_order(req: OrderReq):
    tier = next((t for t in PRICING_TIERS if t["id"] == req.tier_id), None)
    if not tier:
        raise HTTPException(404, "Tier not found")
    amount = tier["price_inr"] or 149  # success-fee tier: charge a nominal demo amount
    if not _rzp_ready():
        return {"awaiting_keys": True,
                "message": "Razorpay keys not configured yet. Add RAZORPAY_KEY_ID and "
                           "RAZORPAY_KEY_SECRET to enable live checkout.",
                "amount_inr": amount}
    try:
        import razorpay
        rzp = razorpay.Client(auth=(os.environ["RAZORPAY_KEY_ID"], os.environ["RAZORPAY_KEY_SECRET"]))
        order = rzp.order.create({"amount": amount * 100, "currency": "INR", "payment_capture": 1,
                                  "receipt": f"cg-{req.tier_id}-{uuid.uuid4().hex[:8]}"})
        await db.transactions.insert_one({"order_id": order["id"], "tier_id": req.tier_id,
                                          "amount_inr": amount, "status": "created",
                                          "created_at": engine.now_iso()})
        return {"awaiting_keys": False, "order_id": order["id"], "amount": order["amount"],
                "currency": "INR", "key_id": os.environ["RAZORPAY_KEY_ID"]}
    except Exception as e:
        logger.error("Razorpay order failed: %s", e)
        raise HTTPException(500, f"Razorpay order failed: {e}")


@api_router.post("/payments/verify")
async def verify_payment(req: VerifyReq):
    if not _rzp_ready():
        raise HTTPException(400, "Razorpay not configured")
    try:
        import razorpay
        rzp = razorpay.Client(auth=(os.environ["RAZORPAY_KEY_ID"], os.environ["RAZORPAY_KEY_SECRET"]))
        rzp.utility.verify_payment_signature({
            "razorpay_order_id": req.razorpay_order_id,
            "razorpay_payment_id": req.razorpay_payment_id,
            "razorpay_signature": req.razorpay_signature,
        })
        await db.transactions.update_one({"order_id": req.razorpay_order_id},
                                         {"$set": {"status": "paid", "payment_id": req.razorpay_payment_id}})
        return {"status": "paid"}
    except Exception as e:
        raise HTTPException(400, f"Signature verification failed: {e}")


# ---------------- email ----------------
@api_router.get("/email/log")
async def email_log():
    return await db.email_log.find({}, {"_id": 0}).sort("created_at", -1).to_list(100)


@api_router.post("/email/send")
async def send_email(req: EmailReq):
    entry = {
        "id": str(uuid.uuid4()),
        "recipient_email": req.recipient_email,
        "subject": req.subject,
        "shipment_id": req.shipment_id,
        "created_at": engine.now_iso(),
    }
    if not _resend_ready():
        entry["status"] = "awaiting_keys"
        await db.email_log.insert_one(dict(entry))
        entry.pop("_id", None)
        return {"awaiting_keys": True, "log": entry,
                "message": "Resend key not configured yet. Add RESEND_API_KEY to send real email."}
    try:
        import resend
        resend.api_key = os.environ["RESEND_API_KEY"]
        params = {"from": os.environ.get("SENDER_EMAIL", "onboarding@resend.dev"),
                  "to": [req.recipient_email], "subject": req.subject, "html": req.html_content}
        result = await asyncio.to_thread(resend.Emails.send, params)
        entry["status"] = "sent"
        entry["email_id"] = result.get("id") if isinstance(result, dict) else str(result)
        await db.email_log.insert_one(dict(entry))
        entry.pop("_id", None)
        return {"awaiting_keys": False, "log": entry}
    except Exception as e:
        logger.error("Email send failed: %s", e)
        entry["status"] = "error"
        entry["error"] = str(e)
        await db.email_log.insert_one(dict(entry))
        entry.pop("_id", None)
        raise HTTPException(500, f"Email send failed: {e}")


# ---------------- integrations reference ----------------
@api_router.get("/integrations")
async def integrations():
    return {
        "rest_endpoints": [
            {"method": "POST", "path": "/api/simulate", "desc": "Return hold-probability + reasons for a shipment."},
            {"method": "POST", "path": "/api/outcome", "desc": "Record a real outcome; grows the immune-memory graph."},
            {"method": "GET", "path": "/api/graph", "desc": "Snapshot of the immune-memory graph (nodes + edges)."},
            {"method": "POST", "path": "/api/approve-fix", "desc": "Auto-correct an internal transcription defect."},
        ],
        "mcp_tools": [
            {"name": "check_shipment_risk", "desc": "Simulate risk for a shipment (maps to /api/simulate)."},
            {"name": "record_outcome_tool", "desc": "Persist an outcome and update memory (maps to /api/outcome)."},
            {"name": "query_patterns_tool", "desc": "Query matched failure patterns (maps to /api/graph)."},
        ],
        "note": "The engine is pluggable: any SaaS app connects via REST or MCP. The logistics vertical is the proof.",
    }


app.include_router(api_router)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def _startup():
    await seed_if_empty()


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
