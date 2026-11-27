

from fastapi import FastAPI
from app.schemas import AnalysisRequest, AnalysisResponse
from app.scraper import fetch_and_extract_website
from app.llm_service import analyze_website_with_llm


app = FastAPI(
    title="AI-Powered Website Link Analysis API",
    description="Analyzes a website URL using an LLM to generate competitor, search query, SEO, service, and audience insights.",
    version="1.0.0",
)



@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "AI-Powered Website Link Analysis API"}



@app.post("/link-analysis", response_model=AnalysisResponse)
async def analyze_link(request: AnalysisRequest):
    target_url = str(request.url)

    # 1. Fetch and clean website HTML
    website_content = await fetch_and_extract_website(target_url)

    # 2. Process content with LLM and enforce Pydantic schema
    llm_result = analyze_website_with_llm(website_content)

    # 3. Return final structured JSON response
    return AnalysisResponse(
        success=True,
        website=target_url,
        brand=llm_result.brand,
        analysis=llm_result.analysis,
    )




