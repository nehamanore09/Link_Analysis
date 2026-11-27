import streamlit as st
import httpx
import pandas as pd

API_URL = "http://localhost:4000/link-analysis"

st.set_page_config(
    page_title="AI Website Link Analyzer",
    page_icon="🔍",
    layout="wide",
)

st.title("🔍 AI-Powered Website Link Analysis")
st.markdown(
    "Enter any public website URL below to generate competitor comparisons, target search queries, "
    "SEO improvements, top services, and audience insights via the FastAPI backend."
)

# --- Input Form ---
with st.form("analysis_form"):
    col1, col2 = st.columns([4, 1])
    with col1:
        url_input = st.text_input(
            "Website URL",
            placeholder="https://shopify.com",
            label_visibility="collapsed",
        )
    with col2:
        submitted = st.form_submit_button("Analyze Website", use_container_width=True, type="primary")

if submitted:
    if not url_input.strip():
        st.warning("Please enter a valid website URL starting with http:// or https://")
    else:
        with st.spinner("Scraping website content and generating AI insights..."):
            try:
                response = httpx.post(API_URL, json={"url": url_input.strip()}, timeout=60.0)
                if response.status_code != 200:
                    error_detail = response.json().get("detail", response.text)
                    st.error(f"API Error ({response.status_code}): {error_detail}")
                else:
                    data = response.json()
                    brand = data["brand"]
                    analysis = data["analysis"]

                    # --- Brand Overview Header ---
                    st.success(f"Analysis complete for **{data['website']}**")
                    b1, b2 = st.columns([1, 2])
                    b1.metric("Brand Name", brand["name"])
                    b1.caption(f"**Category:** {brand['category']}")
                    b2.info(f"**Summary:** {brand['summary']}")

                    st.divider()

                    # --- 5 Tabs Matching the 5 Assignment Sections ---
                    tab1, tab2, tab3, tab4, tab5 = st.tabs([
                        "1. Competitor Analysis",
                        "2. Target Search Queries",
                        "3. SEO Improvements",
                        "4. Top 5 Services",
                        "5. Target Audience",
                    ])

                    # SECTION 1: Competitor Analysis
                    with tab1:
                        comp = analysis["competitor_analysis"]
                        st.subheader(f"{brand['name']} — Market Overview")
                        st.write(comp["brand_overview"])

                        c1, c2 = st.columns(2)
                        with c1:
                            st.markdown("#### ✅ Competitive Advantages")
                            for item in comp["brand_competitive_advantages"]:
                                st.markdown(f"- {item}")
                        with c2:
                            st.markdown("#### 🚀 Positioning Opportunities")
                            for item in comp["positioning_opportunities"]:
                                st.markdown(f"- {item}")

                        st.markdown("#### 🏢 Identified Competitors")
                        for c in comp["competitors"]:
                            with st.expander(f"**{c['name']}** — {c['main_service']} ({c['target_market']})", expanded=True):
                                sc1, sc2 = st.columns(2)
                                with sc1:
                                    st.markdown("**Strengths:**")
                                    for s in c["strengths"]:
                                        st.markdown(f"- {s}")
                                with sc2:
                                    st.markdown("**Weaknesses / Gaps:**")
                                    for w in c["weaknesses_or_gaps"]:
                                        st.markdown(f"- {w}")

                    # SECTION 2: Top 5 Search Queries
                    with tab2:
                        st.subheader("Top 5 Target Search Queries")
                        queries_df = pd.DataFrame([
                            {
                                "Search Query": q["query"],
                                "Platforms": ", ".join(q["relevant_platforms"]),
                                "Search Intent": q["search_intent"],
                                "Target Audience": q["target_audience"],
                                "Business Relevance": q["business_relevance"],
                            }
                            for q in analysis["target_search_queries"]
                        ])
                        st.dataframe(queries_df, use_container_width=True, hide_index=True)

                    # SECTION 3: SEO Improvements
                    with tab3:
                        seo = analysis["seo_improvements"]
                        st.subheader("SEO Title & Meta Description Recommendations")
                        st.text_input("Recommended SEO Title", value=seo["recommended_seo_title"])
                        st.caption(f"Structure Notes: {seo['title_structure_notes']}")
                        st.text_area("Recommended Meta Description", value=seo["recommended_meta_description"], height=80)

                        k1, k2 = st.columns(2)
                        with k1:
                            st.markdown(f"**Primary Keyword:** `{seo['primary_keyword']}`")
                            st.markdown("**Secondary Keywords:**")
                            st.write(", ".join(f"`{k}`" for k in seo["secondary_keywords"]))
                        with k2:
                            st.markdown("**Long-Tail Keywords:**")
                            for k in seo["long_tail_keywords"]:
                                st.markdown(f"- {k}")

                        st.markdown("#### 📝 Additional Supporting Content Ideas")
                        for content in seo["additional_support_content"]:
                            st.markdown(f"- {content}")

                    # SECTION 4: Top 5 Services
                    with tab4:
                        st.subheader("Top 5 Identified Services")
                        services_df = pd.DataFrame([
                            {
                                "Service Name": s["service_name"],
                                "Source": s["source_type"],
                                "Target Industry": s["target_industry"],
                                "Target Customer": s["target_customer"],
                                "Main Benefit": s["main_benefit"],
                                "Description": s["description"],
                            }
                            for s in analysis["top_services"]
                        ])
                        st.dataframe(services_df, use_container_width=True, hide_index=True)

                    # SECTION 5: Target Audience
                    with tab5:
                        aud = analysis["target_audience"]
                        st.subheader("Target Audience & Customer Profiles")
                        st.markdown(f"**Geographical Focus:** {aud['geographical_focus']}")

                        a1, a2 = st.columns(2)
                        with a1:
                            st.markdown("#### Primary Target Audience")
                            for item in aud["primary_audience"]:
                                st.markdown(f"- {item}")
                            st.markdown("#### Customer Needs & Challenges")
                            for item in aud["customer_needs_and_challenges"]:
                                st.markdown(f"- {item}")
                        with a2:
                            st.markdown("#### Secondary Target Audience")
                            for item in aud["secondary_audience"]:
                                st.markdown(f"- {item}")
                            st.markdown("#### Recommended Marketing Segments")
                            for item in aud["recommended_marketing_segments"]:
                                st.markdown(f"- {item}")

                        if aud.get("customer_profiles"):
                            st.markdown("#### Audience Profiles Matrix")
                            st.dataframe(pd.DataFrame(aud["customer_profiles"]), use_container_width=True, hide_index=True)

            except httpx.ConnectError:
                st.error(
                    "Could not connect to FastAPI backend at http://localhost:4000. "
                    "Make sure Uvicorn is running first: `uvicorn app.main:app --host 0.0.0.0 --port 4000`"
                )
            except Exception as exc:
                st.error(f"Unexpected error: {str(exc)}")
