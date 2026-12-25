
from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, Literal


# Basic lead input
class LeadInput(BaseModel):

    company_name: str
    website: Optional[str] = None


# Contact email classification
class ContactEmail(BaseModel):

    email: str

    category: Literal[
        "Sales",
        "Support",
        "Legal",
        "Security",
        "General",
        "Other"
    ] = "Other"

    source_url: Optional[str] = None


# Team member information
class TeamMember(BaseModel):

    name: str

    role: Optional[str] = None

    linkedin: Optional[HttpUrl] = None

    source_url: Optional[str] = None

    evidence: Optional[str] = None


# Complete enriched company information
class EnrichedLead(BaseModel):

    company_name: str

    website: Optional[str] = None

    description: Optional[str] = None

    industry: Optional[str] = None

    location: Optional[str] = None

    services: Optional[str] = None

    # Advanced enrichment fields
    target_audience: list[str] = Field(
        default_factory=list
    )

    contact_emails: list[str] = Field(
        default_factory=list
    )

    # Classified contact information
    email_details: list[ContactEmail] = Field(
        default_factory=list
    )

    team_members: list[TeamMember] = Field(
        default_factory=list
    )

    # Data quality and evidence
    evidence_urls: list[str] = Field(
        default_factory=list
    )

    confidence_score: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0
    )

    # Lead quality scoring
    lead_score: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=100.0
    )

    lead_quality: Optional[
        Literal[
            "High Potential",
            "Medium Potential",
            "Low Potential",
            "Needs Further Research"
        ]
    ] = None

    source_url: Optional[str] = None


# Complete company information model
class CompanyInfo(BaseModel):

    domain: str

    company_name: str

    company_overview: str

    target_audience: list[str] = Field(
        default_factory=list
    )

    contact_emails: list[str] = Field(
        default_factory=list
    )

    team_members: list[TeamMember] = Field(
        default_factory=list
    )

    confidence_score: float = Field(
        ge=0.0,
        le=1.0
    )
