"""5-Dimension Business Classification, Startup Stage, and Idea Extraction Engine."""

from __future__ import annotations

import re
from typing import Any


CUSTOMER_RELATIONSHIP_MODELS = [
    {"value": "B2B", "label": "B2B — Business to Business", "description": "Selling products or services directly to other companies."},
    {"value": "B2C", "label": "B2C — Business to Consumer", "description": "Selling products or services to individual retail consumers."},
    {"value": "D2C", "label": "D2C — Direct to Consumer", "description": "Selling your own brand directly to end consumers without traditional retail middlemen."},
    {"value": "B2B2C", "label": "B2B2C — Business to Business to Consumer", "description": "Partnering with businesses (clinics, restaurants, kiranas) to reach end consumers."},
    {"value": "C2C", "label": "C2C — Consumer to Consumer", "description": "Individual consumers buying, selling, or trading directly with other consumers."},
    {"value": "C2B", "label": "C2B — Consumer to Business", "description": "Individuals offering goods, data, or services to businesses."},
    {"value": "B2G", "label": "B2G — Business to Government", "description": "Supplying software, infrastructure, or services to government agencies."},
    {"value": "G2B", "label": "G2B — Government to Business", "description": "Government services or portals serving businesses."},
    {"value": "G2C", "label": "G2C — Government to Consumer", "description": "Government services delivered directly to citizens."},
    {"value": "P2P", "label": "P2P — Peer to Peer", "description": "Decentralized peer-to-peer exchange or lending network."},
    {"value": "Hybrid", "label": "Hybrid", "description": "Combines multiple customer relationship structures."},
    {"value": "Other", "label": "Other", "description": "Custom customer relationship structure."},
]

BUSINESS_OPERATING_MODELS = [
    "SaaS",
    "PaaS",
    "IaaS",
    "Marketplace",
    "Aggregator",
    "E-commerce",
    "D2C Brand",
    "Retail",
    "Wholesale",
    "Distribution",
    "Manufacturing",
    "Contract Manufacturing",
    "Private Label",
    "White Label",
    "Dropshipping",
    "Service-Based Business",
    "Consulting",
    "Agency",
    "Subscription Service",
    "On-Demand Service",
    "Rental",
    "Leasing",
    "Franchise",
    "Licensing",
    "Hardware + Software",
    "Digital Products",
    "Mobile Application",
    "Platform/API Business",
    "Education and Training",
    "Healthcare Services",
    "Financial Services",
    "Other",
    "Hybrid",
]

REVENUE_MODELS = [
    "One-Time Product Sale",
    "Monthly Subscription",
    "Annual Subscription",
    "Usage-Based Pricing",
    "Transaction Fee",
    "Commission-Based Revenue",
    "Marketplace Commission",
    "Listing Fee",
    "Advertising Revenue",
    "Sponsorship",
    "Freemium",
    "Premium Upgrade",
    "Licensing Fee",
    "Royalty",
    "Affiliate Revenue",
    "Referral Fee",
    "Service Fee",
    "Consulting Fee",
    "Rental Income",
    "Leasing Income",
    "Wholesale Margin",
    "Retail Margin",
    "White-Label Revenue",
    "Franchise Fee",
    "Franchise Royalty",
    "Consumables and Refill Revenue",
    "Hardware + Recurring Software Revenue",
    "Hybrid Revenue Model",
    "Other",
]

DISTRIBUTION_CHANNELS = [
    "Own Website",
    "Mobile Application",
    "Online Marketplace",
    "Physical Retail Stores",
    "Distributors",
    "Wholesalers",
    "Direct Sales Team",
    "Enterprise Sales",
    "Social Commerce",
    "Instagram/WhatsApp Commerce",
    "Third-Party Retailers",
    "Franchise Network",
    "Affiliate Partners",
    "Channel Partners",
    "Offline Sales",
    "Other",
    "Undecided",
]

SOURCING_FULFILMENT_MODELS = [
    "Own Manufacturing",
    "Third-Party Manufacturing",
    "Contract Manufacturing",
    "Private Label",
    "White Label",
    "Dropshipping",
    "Supplier Sourcing",
    "Wholesale Procurement",
    "In-House Service Delivery",
    "Outsourced Service Delivery",
    "Marketplace Fulfilment",
    "Digital Delivery",
    "Other",
    "Undecided",
]

STARTUP_STAGES = [
    {
        "value": "Idea Stage",
        "label": "Idea Stage",
        "description": "You have an initial concept or problem to solve, with no prototype or revenue yet.",
    },
    {
        "value": "Research Stage",
        "label": "Research Stage",
        "description": "You are validating demand, talking to potential customers, or studying competitors.",
    },
    {
        "value": "Prototype Stage",
        "label": "Prototype Stage",
        "description": "You are building or testing an MVP, sample batch, or early product prototype.",
    },
    {
        "value": "Pre-Revenue",
        "label": "Pre-Revenue",
        "description": "Product or setup is nearly ready for launch; pricing and go-to-market are being finalized.",
    },
    {
        "value": "Early Operations",
        "label": "Early Operations",
        "description": "You already have initial paying customers, sales, and early operating expenses.",
    },
    {
        "value": "Established Business",
        "label": "Established Business",
        "description": "Ongoing revenue and operations evaluating expansion, unit optimization, or new lines.",
    },
]


def _extract_budget_from_text(text: str) -> float | None:
    """Detect simple INR amounts mentioned inside natural-language text if present."""
    lower = text.lower().replace(",", "")
    lakh_match = re.search(r"(?:₹|rs\.?|inr)?\s*(\d+(?:\.\d+)?)\s*(?:lakh|lac|lakhs|lacs)\b", lower)
    if lakh_match:
        return float(lakh_match.group(1)) * 100_000.0
    crore_match = re.search(r"(?:₹|rs\.?|inr)?\s*(\d+(?:\.\d+)?)\s*(?:crore|crores|cr)\b", lower)
    if crore_match:
        return float(crore_match.group(1)) * 10_000_000.0
    return None


def _infer_industry(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ("cosmetic", "skincare", "beauty", "serum", "makeup", "haircare")):
        return "Beauty & Personal Care (D2C)"
    if any(k in t for k in ("inventory", "erp", "billing", "saas", "software", "crm", "pos")):
        return "B2B Software / SaaS"
    if any(k in t for k in ("food delivery", "restaurant", "cloud kitchen", "tiffin", "meal")):
        return "FoodTech & Delivery"
    if any(k in t for k in ("edtech", "course", "coaching", "tuition", "learning", "education", "exam")):
        return "EdTech & Training"
    if any(k in t for k in ("freelance", "gig", "talent", "contractor", "service marketplace")):
        return "Talent & Services Marketplace"
    if any(k in t for k in ("packaging", "corrugated", "factory", "plant", "textile", "machine", "manufactur")):
        return "Manufacturing & Industrial"
    if any(k in t for k in ("clinic", "diagnostic", "health", "pharma", "telemedicine", "doctor")):
        return "HealthTech & Medical"
    if any(k in t for k in ("fintech", "lending", "payment", "credit", "upi", "wealth")):
        return "FinTech & Financial Services"
    if any(k in t for k in ("agri", "farmer", "mandi", "crop", "dairy")):
        return "AgriTech"
    return "General Consumer & Commercial"


def classify_business_idea(
    business_idea: str,
    problem_statement: str = "",
    intended_customers: str = "",
    target_geography: str = "",
) -> dict[str, Any]:
    """
    Deterministic, rule-validated 5-dimension classification & idea extraction engine.
    Enforces strict separation between D2C (direct brand selling to consumers) and C2C
    (consumers transacting with other consumers).
    """
    combined = f"{business_idea} {problem_statement} {intended_customers}".lower()

    customer_relationships: list[str] = []
    operating_models: list[str] = []
    revenue_models: list[str] = []
    distribution_channels: list[str] = []
    sourcing_models: list[str] = []
    notes: list[str] = []

    is_marketplace = any(
        k in combined
        for k in (
            "marketplace",
            "two-sided",
            "two sided",
            "connect buyers and sellers",
            "connects buyers and sellers",
            "freelancers and clients",
            "restaurants and customers",
            "delivery platform",
            "aggregator",
            "commission on orders",
            "commission from",
        )
    )
    is_food_delivery = any(k in combined for k in ("food delivery", "restaurants", "restaurant")) and any(
        k in combined for k in ("delivery", "order", "diners", "customers", "marketplace", "app")
    )
    is_freelance_platform = any(k in combined for k in ("freelance", "freelancer", "gig worker")) and any(
        k in combined for k in ("marketplace", "platform", "hire", "commission", "clients", "projects")
    )
    is_d2c_brand = any(
        k in combined
        for k in (
            "d2c",
            "direct to consumer",
            "direct-to-consumer",
            "cosmetic",
            "skincare",
            "beauty brand",
            "apparel brand",
            "own brand",
            "our own website",
            "own website",
            "shopify",
            "private label",
            "contract manufactur",
        )
    )
    is_saas = any(
        k in combined
        for k in ("saas", "software", "cloud platform", "dashboard", "inventory management", "crm", "erp", "b2b app")
    )
    is_manufacturing = any(
        k in combined
        for k in ("factory", "manufactur", "plant", "machinery", "produce physical", "corrugated", "fabrication")
    )
    is_education = any(
        k in combined
        for k in ("education", "edtech", "courses", "classes", "coaching", "learning platform", "upskilling", "test prep")
    )
    is_service_biz = any(
        k in combined
        for k in ("agency", "consulting", "consultancy", "repair service", "cleaning service", "salon", "clinic")
    )
    is_c2c_peer = any(
        k in combined
        for k in (
            "second-hand",
            "used goods between",
            "resell between individuals",
            "peer-to-peer",
            "peer to peer",
            "consumers sell to other consumers",
            "c2c",
        )
    )
    has_hardware_plus_sw = any(k in combined for k in ("iot", "device", "hardware", "sensor")) and any(
        k in combined for k in ("software", "app", "subscription", "cloud", "dashboard")
    )

    # --- 1. Operating Models & Customer Relationships ---
    if is_food_delivery:
        customer_relationships = ["B2B", "B2C"]
        operating_models = ["Marketplace", "On-Demand Service", "Mobile Application"]
        revenue_models = ["Marketplace Commission", "Transaction Fee"]
        distribution_channels = ["Mobile Application", "Own Website"]
        sourcing_models = ["Marketplace Fulfilment"]
        notes.append("Food delivery marketplaces connect partner restaurants (B2B) with diners (B2C).")

    elif is_freelance_platform:
        customer_relationships = ["B2B", "B2C"]
        operating_models = ["Marketplace", "Platform/API Business"]
        revenue_models = ["Commission-Based Revenue", "Transaction Fee"]
        distribution_channels = ["Own Website", "Mobile Application"]
        sourcing_models = ["Marketplace Fulfilment"]
        notes.append("Freelance marketplace connects service providers and clients via platform commissions.")

    elif is_saas:
        b2c_hint = any(k in combined for k in ("individual consumer", "students", "retail consumers", "b2c"))
        b2b_hint = any(
            k in combined
            for k in ("business", "businesses", "sme", "enterprise", "warehouse", "retailer", "kirana", "company", "b2b", "inventory", "team")
        )
        if b2b_hint and b2c_hint:
            customer_relationships = ["B2B", "B2C", "Hybrid"]
        elif b2c_hint and not b2b_hint:
            customer_relationships = ["B2C"]
        else:
            customer_relationships = ["B2B"]

        operating_models = ["SaaS"]
        if has_hardware_plus_sw:
            operating_models.append("Hardware + Software")
            revenue_models = ["Hardware + Recurring Software Revenue", "Monthly Subscription"]
            sourcing_models = ["Contract Manufacturing", "Digital Delivery"]
        else:
            revenue_models = ["Monthly Subscription", "Annual Subscription"]
            sourcing_models = ["Digital Delivery"]
        distribution_channels = ["Own Website", "Direct Sales Team"]
        notes.append("Cloud SaaS classified under recurring subscription monetization and digital delivery.")

    elif is_d2c_brand:
        # Critical rule: D2C is B2C + D2C, NEVER C2C!
        customer_relationships = ["B2C", "D2C"]
        operating_models = ["D2C Brand", "E-commerce"]
        revenue_models = ["One-Time Product Sale"]
        if any(k in combined for k in ("refill", "consumable", "repeat", "subscription")):
            revenue_models.append("Consumables and Refill Revenue")
        distribution_channels = ["Own Website", "Social Commerce", "Instagram/WhatsApp Commerce"]
        if any(k in combined for k in ("amazon", "nykaa", "flipkart", "marketplace")):
            distribution_channels.append("Online Marketplace")

        if any(k in combined for k in ("own factory", "in-house manufacturing", "make in-house")):
            sourcing_models = ["Own Manufacturing"]
        elif any(k in combined for k in ("contract manufactur", "third party", "third-party")):
            sourcing_models = ["Contract Manufacturing", "Third-Party Manufacturing"]
        else:
            sourcing_models = ["Private Label", "Contract Manufacturing"]
        notes.append("D2C brand classified as B2C + D2C (brand selling directly to consumers), not C2C.")

    elif is_education:
        customer_relationships = ["B2C"]
        if any(k in combined for k in ("school", "college", "university", "corporate", "b2b")):
            customer_relationships = ["B2B", "B2C"]
        operating_models = ["Education and Training", "Subscription Service", "Digital Products"]
        revenue_models = ["Monthly Subscription", "One-Time Product Sale"]
        distribution_channels = ["Own Website", "Mobile Application", "Social Commerce"]
        sourcing_models = ["Digital Delivery", "In-House Service Delivery"]
        notes.append("Education platform combines recurring subscriptions and course/cohort purchases.")

    elif is_manufacturing:
        if any(k in combined for k in ("consumer", "household", "retail buyer", "d2c")):
            customer_relationships = ["B2C", "D2C"] if "direct" in combined or "website" in combined else ["B2B", "B2C"]
        else:
            customer_relationships = ["B2B"]
        operating_models = ["Manufacturing"]
        if any(k in combined for k in ("wholesale", "distributor")):
            operating_models.append("Wholesale")
            revenue_models = ["One-Time Product Sale", "Wholesale Margin"]
            distribution_channels = ["Distributors", "Wholesalers", "Direct Sales Team"]
        else:
            revenue_models = ["One-Time Product Sale"]
            distribution_channels = ["Direct Sales Team", "Distributors"]
        sourcing_models = ["Own Manufacturing"]
        notes.append("Physical manufacturing model selected with capacity and unit production cost requirements.")

    elif is_marketplace:
        if is_c2c_peer:
            customer_relationships = ["C2C", "P2P"]
        else:
            customer_relationships = ["B2B", "B2C"]
        operating_models = ["Marketplace"]
        revenue_models = ["Marketplace Commission", "Transaction Fee"]
        distribution_channels = ["Own Website", "Mobile Application"]
        sourcing_models = ["Marketplace Fulfilment"]
        notes.append("Two-sided marketplace monetizing transaction volume via commission/take rate.")

    elif is_service_biz:
        customer_relationships = ["B2B"] if any(k in combined for k in ("business", "company", "sme", "enterprise", "b2b")) else ["B2C"]
        operating_models = ["Service-Based Business"]
        if "consulting" in combined:
            operating_models.append("Consulting")
            revenue_models = ["Consulting Fee", "Service Fee"]
        elif "agency" in combined:
            operating_models.append("Agency")
            revenue_models = ["Service Fee", "Monthly Subscription"]
        else:
            revenue_models = ["Service Fee"]
        distribution_channels = ["Direct Sales Team", "Offline Sales", "Own Website"]
        sourcing_models = ["In-House Service Delivery"]

    else:
        # Hybrid or generic e-commerce/product/service detection
        if is_c2c_peer:
            customer_relationships = ["C2C"]
        elif any(k in combined for k in ("business", "sme", "enterprise", "b2b")):
            customer_relationships = ["B2B"]
        else:
            customer_relationships = ["B2C"]

        if any(k in combined for k in ("subscription", "membership")):
            operating_models.append("Subscription Service")
            revenue_models.append("Monthly Subscription")
        if any(k in combined for k in ("ecommerce", "e-commerce", "online store", "shop")):
            operating_models.append("E-commerce")
            revenue_models.append("One-Time Product Sale")
            if "B2C" in customer_relationships:
                customer_relationships.append("D2C")
        if not operating_models:
            operating_models = ["Hybrid"]
        if not revenue_models:
            revenue_models = ["Hybrid Revenue Model"]
        distribution_channels = ["Own Website", "Undecided"]
        sourcing_models = ["Undecided"]

    # Hybrid check: if user explicitly describes multiple distinct models (e.g. SaaS + Marketplace or Retail + Manufacturing)
    if any(k in combined for k in ("hybrid", "also sell", "both subscription and", "software and hardware")) and "Hybrid" not in operating_models:
        if len(operating_models) >= 2 or has_hardware_plus_sw:
            operating_models.append("Hybrid")
        if "Hybrid" not in customer_relationships and len(customer_relationships) > 1:
            pass

    # Explicit D2C vs C2C guard: never classify a brand/retailer as C2C unless genuinely peer-to-peer consumer trade
    if "D2C" in customer_relationships and "C2C" in customer_relationships and not is_c2c_peer:
        customer_relationships = [c for c in customer_relationships if c != "C2C"]

    # Determine primary legacy engine model key for deterministic financial/economic engine compatibility
    primary_engine_model = _map_to_primary_engine_model(operating_models, revenue_models)

    offering_type = (
        "Hybrid"
        if len(operating_models) > 1 and any(m in operating_models for m in ("Service-Based Business", "Consulting", "Agency", "Education and Training"))
        else (
            "Service"
            if any(m in operating_models for m in ("Service-Based Business", "Consulting", "Agency", "Healthcare Services"))
            else "Product"
        )
    )

    industry = _infer_industry(combined)
    extracted_budget = _extract_budget_from_text(business_idea)

    segments = []
    if intended_customers.strip():
        segments.append(intended_customers.strip())
    elif "B2B" in customer_relationships:
        segments.append("SMEs, retail merchants, or corporate teams")
    if "B2C" in customer_relationships or "D2C" in customer_relationships:
        segments.append("Urban & digital-first retail consumers")

    return {
        "industry": industry,
        "offering_type": offering_type,
        "customer_relationships": list(dict.fromkeys(customer_relationships)),
        "operating_models": list(dict.fromkeys(operating_models)),
        "revenue_models": list(dict.fromkeys(revenue_models)),
        "distribution_channels": list(dict.fromkeys(distribution_channels)),
        "sourcing_fulfilment_models": list(dict.fromkeys(sourcing_models)),
        "primary_engine_model": primary_engine_model,
        "target_market": target_geography.strip() or "India (Target Market To Be Refined)",
        "possible_customer_segments": list(dict.fromkeys(segments)),
        "problem_summary": problem_statement.strip() or "Inferred from idea description; confirm in discovery.",
        "value_proposition": f"Delivers {industry.lower()} value via {', '.join(operating_models[:2])}.",
        "extracted_budget_inr": extracted_budget,
        "classification_source": "rule_validated",
        "notes": notes,
    }


def _map_to_primary_engine_model(
    operating_models: list[str],
    revenue_models: list[str],
) -> str:
    """Map rich multi-select operating/revenue models to the deterministic engine family."""
    ops = set(operating_models)
    if "Manufacturing" in ops:
        return "Manufacturing"
    if "Marketplace" in ops or "Aggregator" in ops:
        return "Marketplace"
    if "SaaS" in ops or "PaaS" in ops or "IaaS" in ops or "Platform/API Business" in ops:
        return "SaaS"
    if "D2C Brand" in ops or "E-commerce" in ops or "Retail" in ops or "Dropshipping" in ops:
        return "D2C / E-commerce"
    if "Education and Training" in ops or "Subscription Service" in ops:
        return "Subscription"
    if "Service-Based Business" in ops or "Consulting" in ops or "Agency" in ops:
        return "Service-based"
    if "Licensing" in ops or "Licensing Fee" in revenue_models:
        return "Licensing"
    return "Hybrid"
