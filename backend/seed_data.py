"""Seeded demo world for ClearanceGuard Engine.
All data here is SEEDED/MOCKED — no real customs/government integration.
"""

ORG = {
    "id": "org-sirius",
    "name": "Sirius Freight Services Pvt Ltd",
    "city": "Bengaluru",
}

IMPORTERS = [
    {"id": "imp-peenya", "name": "Peenya Electronics Pvt Ltd", "location": "Peenya, Bengaluru"},
    {"id": "imp-bomma", "name": "Bommasandra Pharma Pvt Ltd", "location": "Bommasandra, Bengaluru"},
    {"id": "imp-white", "name": "Whitefield Textiles Pvt Ltd", "location": "Whitefield, Bengaluru"},
]

PORTS = {
    "INMAA": "Chennai (INMAA)",
    "INNSA": "JNPA / Nhava Sheva (INNSA)",
    "CNSHA": "Shanghai (CNSHA)",
    "CNSZX": "Shenzhen (CNSZX)",
    "SGSIN": "Singapore (SGSIN)",
}

# (HS code + destination country) -> required certificates
RULES = [
    {
        "hs_code": "8471.30", "country": "IN",
        "required_certificates": ["CertificateOfOrigin", "BISRegistration"],
        "notes": "IT hardware (laptops) imports into India require BIS registration; COO needed for preferential duty.",
        "goods": "Laptop computers",
    },
    {
        "hs_code": "3004.90", "country": "IN",
        "required_certificates": ["CertificateOfOrigin", "DrugImportLicense"],
        "notes": "Medicaments require a valid drug import license (CDSCO) plus COO.",
        "goods": "Medicaments (formulations)",
    },
    {
        "hs_code": "5208.52", "country": "IN",
        "required_certificates": ["CertificateOfOrigin", "TextileTestReport"],
        "notes": "Printed cotton fabric requires a textile test report for azo-dye compliance plus COO.",
        "goods": "Printed cotton fabric",
    },
    {
        "hs_code": "8517.62", "country": "IN",
        "required_certificates": ["CertificateOfOrigin", "WPCEquipmentAuth"],
        "notes": "Wireless networking gear requires WPC equipment-type approval plus COO.",
        "goods": "Wireless networking equipment",
    },
]

DOC_TYPES = ["CommercialInvoice", "PackingList", "BillOfLading", "CertificateOfOrigin"]


def _docs(hs_ci, hs_pl, hs_bl, weight_ci, weight_pl, weight_bl, qty, extra_docs=None, coo=True):
    docs = [
        {"type": "CommercialInvoice", "mocked": True,
         "fields": {"invoice_no": "INV-77120", "hs_code": hs_ci, "net_weight": weight_ci,
                    "quantity": qty, "value_usd": "48,500", "currency": "USD"}},
        {"type": "PackingList", "mocked": True,
         "fields": {"hs_code": hs_pl, "net_weight": weight_pl, "quantity": qty, "packages": "40 cartons"}},
        {"type": "BillOfLading", "mocked": True,
         "fields": {"bl_no": "MAEU5540912", "hs_code": hs_bl, "net_weight": weight_bl,
                    "shipper": "—", "consignee": "—"}},
    ]
    if coo:
        docs.append({"type": "CertificateOfOrigin", "mocked": True,
                     "fields": {"coo_no": "COO-CN-88213", "origin_country": "CN", "hs_code": hs_ci}})
    return docs


# 12 seeded shipments. First 4 carry the demo contradictions (repeatable).
SHIPMENTS = [
    # 1 — HERO: unit mismatch + HS mismatch + missing certificates (COO present, BIS missing)
    {
        "id": "shp-0042", "ref": "SIRIUS-2026-0042",
        "importer_id": "imp-peenya", "exporter": "Shenzhen TechWorks Ltd",
        "origin_country": "CN", "destination_country": "IN",
        "hs_code": "8471.30", "goods_desc": "Laptop computers, 14-inch",
        "pol": "CNSZX", "pod": "INMAA", "line": "Maersk",
        "status": "Draft",
        "free_days_total": 7, "free_days_used": 6, "demurrage_per_day_inr": 6200,
        "documents": _docs("8471.30", "8471.30", "8471.80", "1250 kg", "1250000 g", "1250 kg", "500 units"),
    },
    # 2 — missing certificate only (Drug Import License missing)
    {
        "id": "shp-0043", "ref": "SIRIUS-2026-0043",
        "importer_id": "imp-bomma", "exporter": "Hangzhou Lifescience Co",
        "origin_country": "CN", "destination_country": "IN",
        "hs_code": "3004.90", "goods_desc": "Paracetamol formulations",
        "pol": "CNSHA", "pod": "INNSA", "line": "MSC",
        "status": "Draft",
        "free_days_total": 5, "free_days_used": 3, "demurrage_per_day_inr": 8400,
        "documents": _docs("3004.90", "3004.90", "3004.90", "820 kg", "820 kg", "820 kg", "300 cartons"),
    },
    # 3 — unit mismatch only (auto-fixable)
    {
        "id": "shp-0044", "ref": "SIRIUS-2026-0044",
        "importer_id": "imp-white", "exporter": "Guangzhou Textile Mills",
        "origin_country": "CN", "destination_country": "IN",
        "hs_code": "5208.52", "goods_desc": "Printed cotton fabric",
        "pol": "CNSHA", "pod": "INMAA", "line": "CMA CGM",
        "status": "Draft",
        "free_days_total": 7, "free_days_used": 2, "demurrage_per_day_inr": 4100,
        "documents": _docs("5208.52", "5208.52", "5208.52", "2100 kg", "2.1 tonne", "2100 kg", "120 rolls",
                            extra_docs=["TextileTestReport"]),
    },
    # 4 — HS code mismatch only
    {
        "id": "shp-0045", "ref": "SIRIUS-2026-0045",
        "importer_id": "imp-peenya", "exporter": "Shenzhen NetGear Ltd",
        "origin_country": "CN", "destination_country": "IN",
        "hs_code": "8517.62", "goods_desc": "Wireless routers",
        "pol": "CNSZX", "pod": "INNSA", "line": "Maersk",
        "status": "Draft",
        "free_days_total": 6, "free_days_used": 4, "demurrage_per_day_inr": 5300,
        "documents": _docs("8517.62", "8517.69", "8517.62", "640 kg", "640 kg", "640 kg", "220 units"),
    },
]

# Add the required cert docs to shipments 3 (textile) & clean ones by appending
def _add_cert(shipment, cert_type, fields):
    shipment["documents"].append({"type": cert_type, "mocked": True, "fields": fields})


# shipment 3 has its test report present (only unit mismatch remains)
_add_cert(SHIPMENTS[2], "TextileTestReport", {"report_no": "TTR-4471", "azo_dye": "PASS"})
# shipment 4 has COO + WPC present (only HS mismatch remains)
_add_cert(SHIPMENTS[3], "WPCEquipmentAuth", {"wpc_no": "WPC-2026-9981"})

# 8 clean / low-risk shipments (all docs present, consistent)
_clean_specs = [
    ("shp-0046", "SIRIUS-2026-0046", "imp-peenya", "Shenzhen TechWorks Ltd", "8471.30",
     "Laptop computers, 15-inch", "CNSZX", "INMAA", "Maersk", ["BISRegistration"]),
    ("shp-0047", "SIRIUS-2026-0047", "imp-bomma", "Hangzhou Lifescience Co", "3004.90",
     "Amoxicillin capsules", "CNSHA", "INNSA", "MSC", ["DrugImportLicense"]),
    ("shp-0048", "SIRIUS-2026-0048", "imp-white", "Guangzhou Textile Mills", "5208.52",
     "Printed cotton fabric", "CNSHA", "INMAA", "CMA CGM", ["TextileTestReport"]),
    ("shp-0049", "SIRIUS-2026-0049", "imp-peenya", "Shenzhen NetGear Ltd", "8517.62",
     "Wireless access points", "CNSZX", "INNSA", "Maersk", ["WPCEquipmentAuth"]),
    ("shp-0050", "SIRIUS-2026-0050", "imp-bomma", "Hangzhou Lifescience Co", "3004.90",
     "Ibuprofen tablets", "CNSHA", "INMAA", "MSC", ["DrugImportLicense"]),
    ("shp-0051", "SIRIUS-2026-0051", "imp-white", "Guangzhou Textile Mills", "5208.52",
     "Cotton twill fabric", "CNSHA", "INNSA", "CMA CGM", ["TextileTestReport"]),
    ("shp-0052", "SIRIUS-2026-0052", "imp-peenya", "Shenzhen TechWorks Ltd", "8471.30",
     "Laptop computers, 13-inch", "CNSZX", "INMAA", "Maersk", ["BISRegistration"]),
    ("shp-0053", "SIRIUS-2026-0053", "imp-peenya", "Shenzhen NetGear Ltd", "8517.62",
     "5G routers", "CNSZX", "INNSA", "Maersk", ["WPCEquipmentAuth"]),
]

_cert_fields = {
    "BISRegistration": {"bis_no": "R-411234", "valid": "yes"},
    "DrugImportLicense": {"license_no": "CDSCO-2211", "valid": "yes"},
    "TextileTestReport": {"report_no": "TTR-9002", "azo_dye": "PASS"},
    "WPCEquipmentAuth": {"wpc_no": "WPC-2026-7712"},
}

for sid, ref, imp, exp, hs, goods, pol, pod, line, extra in _clean_specs:
    docs = _docs(hs, hs, hs, "900 kg", "900 kg", "900 kg", "250 units")
    for cert in extra:
        _add_cert_target = {"type": cert, "mocked": True, "fields": _cert_fields[cert]}
        docs.append(_add_cert_target)
    SHIPMENTS.append({
        "id": sid, "ref": ref, "importer_id": imp, "exporter": exp,
        "origin_country": "CN", "destination_country": "IN",
        "hs_code": hs, "goods_desc": goods, "pol": pol, "pod": pod, "line": line,
        "status": "Ready to file",
        "free_days_total": 7, "free_days_used": 1, "demurrage_per_day_inr": 5000,
        "documents": docs,
    })


PRICING_TIERS = [
    {
        "id": "per-container", "name": "Per Container", "price_inr": 149,
        "unit": "container", "highlight": True,
        "features": ["Full risk dossier per shipment", "Auto-fix internal defects",
                     "Human-approved certificate drafts", "Immune-memory learning"],
        "blurb": "Pay only when a container is checked.",
    },
    {
        "id": "success-fee", "name": "Success Fee", "price_inr": 0,
        "unit": "12% of verified demurrage avoided", "highlight": False,
        "features": ["No fixed fee", "Pay a share of what we save you", "Audit trail of avoided charges"],
        "blurb": "Aligned pricing — we earn only when you save.",
    },
]
