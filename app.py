import streamlit as st
import tempfile
import os

from dotenv import load_dotenv
from toolkit.doc_loader import load_resumes
from toolkit.llm import llm_description
from agent import build_workflow
from toolkit.qa_bot import qa_assistant

load_dotenv()

st.set_page_config(page_title="Resume Screening Bot", page_icon="🧑‍💼")

st.markdown(
    "<h1 style='text-align:center'>🤖 Resume Screening Assistant</h1>",
    unsafe_allow_html=True
)
st.markdown(
    "<div style='text-align:center; color: Dark Slate; font-size:20px'>Smart Chat & Analytics for Recruiters</div><br>",
    unsafe_allow_html=True
)
st.markdown("---")

# LLM selection
llm_choice = st.radio("🔷 Choose LLM:", [ "Groq" , "Google" ])
llm = llm_description(llm_choice)

# Job Description input
jd_text = st.text_area(" 📄 Paste Job Descriptions:", height=200)

# Resumes Upload
uploaded_resumes = st.file_uploader(
    "📁 Upload Multiple Resumes (PDFs)", type="pdf", accept_multiple_files=True
)

process_clicked = st.button(" 🚀 Process")

if process_clicked:
    if not uploaded_resumes and not jd_text.strip():
        st.warning("⚠️ Please upload at least one resume and paste at least one job description before processing.")
    elif not uploaded_resumes:
        st.warning("⚠️ Please upload at least one resume before processing.")
    elif not jd_text.strip():
        st.warning("⚠️ Please paste at least one job description before processing.")
    else:
        with tempfile.TemporaryDirectory() as tmp:
            resume_paths = []
            for file in uploaded_resumes:
                path = os.path.join(tmp, file.name)
                with open(path, "wb") as f:
                    f.write(file.getvalue())
                resume_paths.append(path)

            resumes = load_resumes(resume_paths)

            state = {
                "llm": llm,
                "jd_text": jd_text,
                "resumes": resumes
            }

            graph = build_workflow(llm, jd_text, resumes)
            result = graph.invoke(state)

            st.session_state["result"] = result
            st.success("✅ Processing complete! You can now chat or explore below.")

if "result" in st.session_state:
    result = st.session_state["result"]

    jd = result["jd"]
    resumes = result["resumes"]
    vectordb = result["vectordb"]

    min_score_jd = jd.get("min_score", 0.1)
    min_experience_jd = jd.get("min_experience", 2)

    st.markdown("---")

    # 🔷 Chat-Bot
    st.subheader("💬 Recruiter Chatbot")

    with st.form("chat-form"):
        query = st.text_input("Ask about Candidates: ")
        submitted = st.form_submit_button("Ask")

        if submitted and not query:
            st.warning("⚠️ Please ask a query.")
        elif submitted and query:
            answer = qa_assistant(query, jd, vectordb, llm)
            st.markdown("### 🔷 Answer")
            st.write(answer)

    st.markdown("---")
    st.subheader("🔍 Advanced Candidate Filters")

    # 🔷 Collect available locations & skills
    all_locations = set()
    has_unspecified = False

    for c in resumes:
        loc = c.get("location", "").strip()
        if not loc or loc.lower() == "unknown":
            has_unspecified = True
        else:
            all_locations.add(loc)

    clean_locations = sorted(all_locations)

    if has_unspecified:
        clean_locations.append("Not specified")

    if not clean_locations:
        clean_locations = ["Not specified"]

    skills_set = sorted({s for c in resumes for s in c.get("skills", [])})

    # 🔷 Set filters
    selected_locations = st.multiselect(
        "📍 Filter by Location(s):",
        options=clean_locations,
        default=[]
    )

    min_experience = st.slider(
        "👔 Minimum Experience (years):",
        min_value=0,
        max_value=20,
        value=min_experience_jd
    )

    min_score = st.slider(
        "⭐ Minimum Score:",
        min_value=0.0,
        max_value=1.0,
        value=min_score_jd,
        step=0.05
    )

    selected_skills = st.multiselect(
        "🧰 Required Skills:",
        options=skills_set,
        default=[]
    )

    # ✅ Display current filter JD criteria
    st.info(
        f"📋 JD Requirements: Minimum Score ≥ **{min_score}**, "
        f"Minimum Experience ≥ **{min_experience} years**"
    )

    # 🔷 Filter Logic
    filtered = []
    for idx, candidate in enumerate(resumes, 1):
        loc = candidate.get("location", "").strip()
        if not loc or loc.lower() == "unknown":
            loc = "Not specified"

        if selected_locations and loc not in selected_locations:
            continue
        if candidate.get("experience", 0) < min_experience:
            continue
        if candidate.get("score", 0.0) < min_score:
            continue
        if selected_skills and not set(selected_skills).issubset(set(candidate.get("skills", []))):
            continue

        candidate["location_display"] = loc
        filtered.append(candidate)

    st.markdown("---")
    st.write(f"✅ **{len(filtered)} candidates match your filters.**")

    if filtered:
        for idx, c in enumerate(filtered, 1):
            candidate_name = c.get("name", f"Candidate {idx}")
            st.markdown(f"### 👤 {candidate_name}")
            st.write(f"**Location:** {c['location_display']}")
            st.write(f"**Experience:** {c.get('experience', 'N/A')} years")
            st.write(f"**Score:** {round(c.get('score', 0.0), 2)}")
            st.write(f"**Matched Skills:** {', '.join(c.get('matched_skills', []))}")
            st.write(f"**Missing Skills:** {', '.join(c.get('missing_skills', []))}")
            st.markdown("---")
    else:
        st.info("No candidates match the current filters.")

    # 📊 Summary of All Candidates
    st.markdown("---")
    with st.expander("📊 Summary of All Candidates"):
        st.write(f"Total resumes processed: {len(resumes)}")
        for idx, c in enumerate(resumes, 1):
            candidate_name = c.get("name", f"Candidate {idx}")
            score = round(c.get("score", 0.0), 2)
            st.markdown(f"### 👤 {candidate_name}")
            st.write(f"📍 Location: {c.get('location', 'Unknown')}")
            st.write(f"👔 Experience: {c.get('experience', 'N/A')} years")
            st.write(f"⭐ Score: {score}")
            st.markdown("---")

    with st.expander("✅ Compliance Reports"):
        for idx, c in enumerate(resumes, 1):
            compliance = c.get("compliance", {})
            st.markdown(f"### Candidate {idx} Compliance")
            st.write(compliance)
            st.markdown("---")

    with st.expander("🎤 Interview Questions"):
        for idx, c in enumerate(resumes, 1):
            qs = c.get("interview_ques", [])
            if qs:
                st.markdown(f"### Candidate {idx}")
                for q in qs:
                    st.markdown(f"- {q}")
            st.markdown("---")
    
    
    with st.expander("🔗 Enriched Profiles"):
        for idx, c in enumerate(resumes, 1):
            st.markdown(f"### 👤 Candidate {idx}")

            github_link = c.get("links", {}).get("github", "").strip()
            linkedin_link = c.get("links", {}).get("linkedin", "").strip()

            if github_link:
                st.markdown(f"**GitHub:** [{github_link}]({github_link})")
            else:
                st.write("**GitHub:** N/A")

            if linkedin_link:
                st.markdown(f"**LinkedIn:** [{linkedin_link}]({linkedin_link})")
            else:
                st.write("**LinkedIn:** N/A")

            st.markdown("---")
