from typing import List, Literal
from pydantic import BaseModel, HttpUrl, Field


class AnalysisRequest(BaseModel):
    url: HttpUrl = Field(..., description="Valid website URL to analyze")


class BrandInfo(BaseModel):
    name: str
    category: str
    summary: str


# Section 1: Competitor vs Your Brand Details
class CompetitorDetail(BaseModel):
    name: str
    main_service: str
    target_market: str
    strengths: List[str]
    weaknesses_or_gaps: List[str]


class CompetitorAnalysis(BaseModel):
    brand_overview: str
    main_business_category: str
    main_products_and_services: List[str]
    competitors: List[CompetitorDetail] = Field(
        ..., description="Minimum 3 relevant competitors where reliable info is available"
    )
    brand_competitive_advantages: List[str]
    positioning_opportunities: List[str]


# Section 2: Top 5 Target Search Queries
PlatformName = Literal[
    "Google Search",
    "Facebook",
    "Instagram",
    "LinkedIn",
    "X (Twitter)",
]

class SearchQueryItem(BaseModel):
    query: str
    relevant_platforms: List[PlatformName]
    search_intent: str
    business_relevance: str
    target_audience: str


# Section 3: SEO Improvement
class SEOImprovements(BaseModel):
    primary_keyword: str
    secondary_keywords: List[str]
    long_tail_keywords: List[str]
    relevant_business_keywords: List[str]
    recommended_seo_title: str
    title_structure_notes: str
    recommended_meta_description: str
    additional_support_content: List[str] = Field(
        ..., description="Landing pages, FAQs, blog topics, location pages, etc."
    )


# Section 4: Top 5 Services
class ServiceItem(BaseModel):
    service_name: str
    description: str
    target_industry: str
    target_customer: str
    main_benefit: str
    source_type: str = Field(
        ..., description="Must be 'Extracted from website' or 'Inferred recommendation'"
    )


# Section 5: Target Audience Identification
class AudienceProfile(BaseModel):
    audience_label: str
    business_type: str
    requirement: str


class TargetAudience(BaseModel):
    primary_audience: List[str]
    secondary_audience: List[str]
    industry_segments: List[str]
    business_types: List[str]
    customer_profiles: List[AudienceProfile]
    geographical_focus: str
    customer_needs_and_challenges: List[str]
    customer_interests: List[str]
    recommended_marketing_segments: List[str]


# Combined Analysis Schema
class AnalysisSections(BaseModel):
    competitor_analysis: CompetitorAnalysis
    target_search_queries: List[SearchQueryItem] = Field(..., min_length=5, max_length=5)
    seo_improvements: SEOImprovements
    top_services: List[ServiceItem] = Field(..., min_length=1, max_length=5)
    target_audience: TargetAudience


class LLMOutputSchema(BaseModel):
    brand: BrandInfo
    analysis: AnalysisSections


class AnalysisResponse(BaseModel):
    success: bool
    website: str
    brand: BrandInfo
    analysis: AnalysisSections
