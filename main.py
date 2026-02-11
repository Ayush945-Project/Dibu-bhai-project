from fastapi import FastAPI, HTTPException, UploadFile, File, Query
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from enum import Enum
import re
import random
import io

app = FastAPI(title="RedFlag - AI Contract Risk Scanner")

# -------------------- CORS --------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- Enums --------------------
class UserRole(str, Enum):
    STUDENT = "Student"
    FREELANCER = "Freelancer"
    FOUNDER = "Founder"
    EMPLOYEE = "Employee"


class RiskTolerance(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class RiskLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class ClauseType(str, Enum):
    TERMINATION = "Termination"
    NON_COMPETE = "Non-compete"
    LIABILITY = "Liability and indemnification"
    DATA_PRIVACY = "Data usage and privacy"
    PAYMENT_PENALTIES = "Payment penalties or late fees"


# -------------------- Request Models --------------------
class UserProfile(BaseModel):
    role: UserRole = UserRole.EMPLOYEE
    risk_tolerance: RiskTolerance = RiskTolerance.MEDIUM
    country: str = "US"


class ScanRequest(BaseModel):
    user_profile: UserProfile
    contract_text: str


# -------------------- Your Existing Logic (unchanged) --------------------
# (I kept your core logic same to avoid breaking behavior)

# BASE_RISK_MAP, CLAUSE_KEYWORDS, detect_clauses,
# adjust_risk_for_tolerance, generate_explanation,
# calculate_overall_risk_from_list,
# generate_contract_summary

# 👉 IMPORTANT:
# COPY ALL THOSE FUNCTIONS + DICTS FROM YOUR ORIGINAL FILE
# EXACTLY AS THEY ARE.
# (No change needed)

# -------------------- API: TEXT SCAN --------------------
@app.post("/api/scan")
async def scan_contract(request: ScanRequest):

    contract_text = request.contract_text

    if not contract_text or len(contract_text.strip()) < 50:
        raise HTTPException(
            status_code=400,
            detail="Contract text is too short or empty."
        )

    role = request.user_profile.role
    risk_tolerance = request.user_profile.risk_tolerance

    detected_clauses = detect_clauses(contract_text)

    clause_risks = []
    random.seed(42)

    for clause_type, clause_text in detected_clauses.items():

        base_risk = BASE_RISK_MAP[clause_type][role]

        adjusted_risk = adjust_risk_for_tolerance(
            base_risk,
            risk_tolerance
        )

        explanation_data = generate_explanation(
            clause_type,
            role
        )

        clause_risks.append({
            "clause_type": clause_type.value,
            "risk_level": adjusted_risk.value,
            "explanation": explanation_data["explanation"],
            "why_risky": explanation_data["why_risky"],
            "affected_roles": explanation_data["affected_roles"],
            "confidence": round(random.uniform(0.75, 0.89), 2),
            "clause_text": clause_text[:200] + "..." if len(clause_text) > 200 else clause_text
        })

    overall_risk = calculate_overall_risk_from_list(clause_risks)
    summary = generate_contract_summary(contract_text, len(clause_risks))

    return {
        "summary": summary,
        "overall_risk": overall_risk.value,
        "clauses": clause_risks,
        "disclaimer": (
            "This system provides informational insights only and does not constitute legal advice. "
            "Users are encouraged to consult qualified legal professionals."
        )
    }


# -------------------- API: PDF SCAN --------------------
@app.post("/api/scan-pdf")
async def scan_pdf(
    file: UploadFile = File(...),
    role: UserRole = Query(UserRole.EMPLOYEE),
    risk_tolerance: RiskTolerance = Query(RiskTolerance.MEDIUM),
    country: str = Query("US")
):

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    try:
        try:
            import PyPDF2
            pdf_bytes = await file.read()
            reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))

            text_parts = []
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)

            contract_text = "\n\n".join(text_parts)

        except ImportError:
            raise HTTPException(
                status_code=501,
                detail="Install PyPDF2 for PDF support."
            )

        if not contract_text or len(contract_text.strip()) < 50:
            raise HTTPException(
                status_code=400,
                detail="Could not extract sufficient text from PDF."
            )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    # Reuse text scan logic
    return await scan_contract(
        ScanRequest(
            user_profile=UserProfile(
                role=role,
                risk_tolerance=risk_tolerance,
                country=country
            ),
            contract_text=contract_text
        )
    )


# -------------------- FRONTEND --------------------
# Paste your FRONTEND_HTML string exactly here
FRONTEND_HTML = """PASTE YOUR FULL HTML STRING HERE"""


@app.get("/", response_class=HTMLResponse)
async def index():
    return FRONTEND_HTML
