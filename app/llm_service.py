import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from groq import Groq
from fastapi import HTTPException
from app.schemas import LLMOutputSchema

load_dotenv()

GEMINI_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.5-flash",
]

COMPACT_JSON_TEMPLATE = """
{
  "brand": {"name": "str", "category": "str", "summary": "str"},
  "analysis": {
    "competitor_analysis": {
      "brand_overview": "str",
      "main_business_category": "str",
      "main_products_and_services": ["str"],
      "competitors": [
        {"name": "str", "main_service": "str", "target_market": "str", "strengths": ["str"], "weaknesses_or_gaps": ["str"]}
      ],
      "brand_competitive_advantages": ["str"],
      "positioning_opportunities": ["str"]
    },
    "target_search_queries": [
      {"query": "str", "relevant_platforms": ["Google Search"], "search_intent": "str", "business_relevance": "str", "target_audience": "str"}
    ],
    "seo_improvements": {
      "primary_keyword": "str",
      "secondary_keywords": ["str"],
      "long_tail_keywords": ["str"],
      "relevant_business_keywords": ["str"],
      "recommended_seo_title": "str",
      "title_primary_keyword": "str",
      "title_structure_notes": "str",
      "recommended_meta_description": "str",
      "meta_description_business_summary": "str",
      "meta_description_keywords": ["str"],
      "additional_support_content": ["str"]
    },
    "top_services": [
      {"service_name": "str", "description": "str", "target_industry": "str", "target_customer": "str", "main_benefit": "str", "source_type": "Extracted from website"}
    ],
    "target_audience": {
      "primary_audience": ["str"],
      "secondary_audience": ["str"],
      "industry_segments": ["str"],
      "business_types": ["str"],
      "customer_profiles": [{"audience_label": "str", "business_type": "str", "requirement": "str"}],
      "geographical_focus": "str",
      "customer_needs_and_challenges": ["str"],
      "customer_interests": ["str"],
      "recommended_marketing_segments": ["str"]
    }
  }
}
"""


def analyze_website_with_llm(extracted_content: str) -> LLMOutputSchema:
    gemini_key = os.getenv("GEMINI_API_KEY")
    groq_key = os.getenv("GROQ_API_KEY")

    if not gemini_key and not groq_key:
        raise HTTPException(
            status_code=500,
            detail="No LLM API key configured. Set GEMINI_API_KEY or GROQ_API_KEY in .env."
        )

    system_prompt = (
        "You are a senior business analyst and SEO specialist. Analyze the website content and return a complete JSON report:\n"
        "1. competitor_analysis: At least 3 realistic competitors, strengths, weaknesses, brand advantages, positioning opportunities.\n"
        "2. target_search_queries: Exactly 5 queries mapped across Google Search, Facebook, Instagram, LinkedIn, and X (Twitter). Never invent search volumes.\n"
        "3. seo_improvements: Primary, secondary, long-tail, and business keywords, SEO title (with primary keyword & structure notes), meta description (with summary & keywords), and supporting content ideas.\n"
        "4. top_services: Up to 5 services, each labeled 'Extracted from website' or 'Inferred recommendation'.\n"
        "5. target_audience: Primary/secondary audiences, industry segments, business types, customer profiles, geography, pain points, interests, and marketing segments."
    )

    last_error = None

    # 1. Primary Provider: Google Gemini
    if gemini_key:
        client = genai.Client(api_key=gemini_key)
        for model_name in GEMINI_MODELS:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=extracted_content[:8000],
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        response_mime_type="application/json",
                        response_schema=LLMOutputSchema,
                        temperature=0.3,
                    ),
                )
                return LLMOutputSchema.model_validate_json(response.text)
            except Exception as exc:
                last_error = exc
                if "503" in str(exc) or "UNAVAILABLE" in str(exc):
                    time.sleep(1)
                    continue
                break

    # 2. High-Speed Fallback: Groq (compact prompt to stay well within free-tier TPM limits)
    if groq_key:
        try:
            groq_client = Groq(api_key=groq_key)
            available_ids = [m.id for m in groq_client.models.list().data]
            preferred_groq = [
                "meta-llama/llama-4-scout-17b-16e-instruct",
                "llama-4-scout-17b-16e-instruct",
                "llama-3.1-8b-instant",
            ]
            selected_model = next(
                (m for m in preferred_groq if m in available_ids),
                next(
                    (
                        m
                        for m in available_ids
                        if "whisper" not in m and "guard" not in m and "tts" not in m
                    ),
                    None,
                ),
            )

            completion = groq_client.chat.completions.create(
                model=selected_model,
                messages=[
                    {
                        "role": "system",
                        "content": f"{system_prompt}\nOutput strictly valid JSON matching this structure:\n{COMPACT_JSON_TEMPLATE}",
                    },
                    {"role": "user", "content": extracted_content[:5000]},
                ],
                response_format={"type": "json_object"},
                temperature=0.3,
            )
            return LLMOutputSchema.model_validate_json(completion.choices[0].message.content)
        except Exception as exc:
            last_error = exc

    raise HTTPException(
        status_code=502,
        detail=f"LLM analysis failed across all configured providers: {str(last_error)}"
    )
