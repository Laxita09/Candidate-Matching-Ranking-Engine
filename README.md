# 🤖 Resume Screening Bot

> **An AI-powered recruitment assistant** that automates resume analysis, candidate scoring, compliance checking, and interview question generation — built with LangGraph, LangChain, and Streamlit.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Project Structure](#-project-structure)
- [Tech Stack](#-tech-stack)
- [Setup & Installation](#-setup--installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Workflow Pipeline](#-workflow-pipeline)
- [Scoring Logic](#-scoring-logic)

---

## 🧠 Overview

The **Resume Screening Bot** is an intelligent recruiter assistant that helps HR professionals and hiring managers quickly evaluate large pools of candidate resumes against a given Job Description (JD). It automates the most time-consuming parts of recruitment:

- Parsing and understanding resumes
- Extracting and matching skills
- Scoring candidates against the job requirements
- Checking policy compliance
- Generating tailored interview questions
- Enabling natural language Q&A about candidates

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 **JD Parsing** | Extracts required skills and criteria from the pasted job description |
| 📁 **Multi-Resume Upload** | Accepts multiple PDF resumes simultaneously |
| 🧩 **Resume Parsing** | Extracts name, skills, experience, location, GitHub & LinkedIn links |
| ⭐ **Candidate Scoring** | Rates each candidate (0.0 – 1.0) based on skill overlap and experience |
| ✅ **Compliance Check** | Validates candidates against configurable hiring policies |
| 🎤 **Interview Q&A Generation** | Uses LLM to generate 5–7 tailored interview questions per candidate |
| 💬 **Recruiter Chatbot** | Semantic Q&A over all resumes using a vector store + LLM chain |
| 🔍 **Advanced Filters** | Filter candidates by location, experience, score, and required skills |
| 🔗 **Enriched Profiles** | Surfaces GitHub and LinkedIn links extracted from each resume |
| 🤖 **Dual LLM Support** | Supports both **Google Gemini** and **Groq (LLaMA 3)** as backends |

---

## 🏗️ Architecture

The application is powered by a **LangGraph** state machine that processes resumes through an ordered pipeline of agents:

```
START
  │
  ▼
jd_parser          ← Extracts skills & requirements from the Job Description
  │
  ▼
resume_parser      ← Parses each resume: skills, experience, links, matched/missing skills
  │
  ▼
vectorstore_builder ← Builds a ChromaDB vector store from resume texts (HuggingFace embeddings)
  │
  ▼
compliance_checker  ← Checks each candidate against `hiring_policies.json`
  │
  ▼
scoring_agent       ← Computes a weighted match score (skills 70% + experience 30%)
  │
  ▼
interview_question_generator ← LLM generates 5–7 candidate-specific interview questions
  │
  ▼
END
```

After the pipeline, the Streamlit UI offers an interactive **Recruiter Chatbot** for semantic Q&A (powered by ChromaDB similarity search + LLM chain with memory).

---

## 📂 Project Structure

```
Resume_Screening_Bot/
│
├── app.py                        # Streamlit UI entry point
├── agent.py                      # LangGraph workflow definition & state machine
├── requirements.txt              # Python dependencies
├── .env                          # API keys (not committed to git)
│
├── config/
│   ├── skills_list.json          # Predefined skill vocabulary for extraction
│   └── hiring_policies.json      # Configurable hiring policy (e.g., min_experience)
│
└── toolkit/
    ├── __init__.py
    ├── doc_loader.py             # Loads and reads PDF resumes
    ├── llm.py                    # LLM factory (Google Gemini / Groq)
    ├── parser.py                 # Resume text parser (name, skills, links, experience, location)
    ├── vector_store.py           # Builds ChromaDB vector store from resumes
    ├── qa_bot.py                 # Recruiter chatbot (RAG + memory chain)
    ├── interview_ques.py         # LLM-based interview question generator
    │
    ├── evaluation/
    │   ├── score.py              # Candidate scoring logic
    │   └── compliance.py        # Policy compliance checker
    │
    └── links/
        ├── github.py             # GitHub profile enrichment
        └── linkedin.py           # LinkedIn profile enrichment
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **UI** | [Streamlit](https://streamlit.io/) |
| **Agent Orchestration** | [LangGraph](https://langchain-ai.github.io/langgraph/) |
| **LLM Framework** | [LangChain](https://www.langchain.com/) |
| **LLMs** | Google Gemini 1.5 Flash / Groq LLaMA 3 70B |
| **Embeddings** | HuggingFace `all-MiniLM-L6-v2` |
| **Vector Store** | [ChromaDB](https://www.trychroma.com/) |
| **PDF Parsing** | PyMuPDF / pypdf |
| **Data Validation** | Pydantic |
| **Environment** | python-dotenv |

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd Resume_Screening_Bot
```

### 2. Create and activate a virtual environment

```bash
python -m venv myenv

# Windows
myenv\Scripts\activate

# macOS / Linux
source myenv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API keys

Create a `.env` file in the project root (see [Configuration](#-configuration)):

```bash
cp .env.example .env   # or create manually
```

### 5. Run the application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

---

## 🔑 Configuration

### `.env` File

```env
GOOGLE_API_KEY=your_google_generativeai_api_key
GROQ_API_KEY=your_groq_api_key
```

- **Google API Key**: Get it at [Google AI Studio](https://aistudio.google.com/app/apikey)
- **Groq API Key**: Get it at [Groq Console](https://console.groq.com/keys)

### `config/skills_list.json`

Defines the skill vocabulary used to extract skills from both JDs and resumes. Extend this list to support more technologies:

```json
["python", "flask", "django", "aws", "docker", "jenkins",
 "git", "kubernetes", "postgresql", "mysql", "mongodb",
 "nosql", "ci/cd", "microservices"]
```

### `config/hiring_policies.json`

Defines minimum requirements for compliance checking:

```json
{
  "min_experience": 2
}
```

---

## 🚀 Usage

1. **Open the app** at `http://localhost:8501`
2. **Select your LLM** — choose between *Groq (LLaMA 3)* or *Google (Gemini)*
3. **Paste the Job Description** in the text area
4. **Upload one or more PDF resumes** using the file uploader
5. Click **🚀 Process** and wait for the pipeline to complete
6. Explore the results:
   - **💬 Recruiter Chatbot** — ask natural language questions like *"Who has the most experience with Docker?"*
   - **🔍 Advanced Filters** — filter by location, experience threshold, score, and required skills
   - **📊 Summary** — overview of all processed candidates and their scores
   - **✅ Compliance Reports** — see which candidates meet hiring policies
   - **🎤 Interview Questions** — LLM-generated questions tailored to each candidate
   - **🔗 Enriched Profiles** — GitHub and LinkedIn links extracted from resumes

---

## 🔄 Workflow Pipeline

Each step in the LangGraph pipeline modifies a shared `WorkflowState` object:

| Step | Node | What it does |
|------|------|---|
| 1 | `jd_parser` | Parses the JD text; extracts required skills from vocabulary |
| 2 | `resume_parser` | Parses all resumes; extracts name, skills, experience, location, links, matched & missing skills |
| 3 | `vectorstore_builder` | Embeds resume text with `all-MiniLM-L6-v2`; stores in ChromaDB for semantic search |
| 4 | `compliance_checker` | Flags candidates that don't meet `hiring_policies.json` thresholds |
| 5 | `scoring_agent` | Computes a weighted 0.0–1.0 score per candidate |
| 6 | `interview_question_generator` | Calls the LLM to produce 5–7 tailored questions per candidate |

---

## 📊 Scoring Logic

Each candidate receives a **composite score** between `0.0` and `1.0`:

```
Score = (0.7 × Skills Overlap Ratio) + (0.3 × Experience Ratio)
```

- **Skills Overlap Ratio** = `matched_skills / total_jd_skills`
- **Experience Ratio** = `min(1.0, candidate_experience / 5)` *(capped at 5 years = 1.0)*

> A score of `1.0` means the candidate perfectly matches the JD skills and has ≥ 5 years of experience.

---

## 📝 Notes

- Resume location detection currently supports Indian cities: *Bangalore, Delhi, Mumbai, Hyderabad, Chennai, Pune, Gurgaon, Noida, Kolkata*, and *Remote*.
- The `skills_list.json` vocabulary is intentionally small by default — extend it with domain-specific skills for your use case.
- The `all-MiniLM-L6-v2` embedding model will be downloaded automatically on first run via HuggingFace Hub.

---

<div align="center">
  <p>Built with ❤️ using LangGraph · LangChain · Streamlit</p>
</div>
