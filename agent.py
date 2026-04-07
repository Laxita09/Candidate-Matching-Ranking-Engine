from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from toolkit.evaluation.compliance import check_compliance
from toolkit.evaluation.score import calculate_score
from toolkit.interview_ques import generate_interview_ques
from toolkit.vector_store import build_vectorStore
from toolkit.parser import parse_resume_text, extract_skills


class WorkflowState(BaseModel):
    llm: Any
    jd_text: str
    resumes: List[Dict]
    jd: Optional[Dict] = None
    vectordb: Optional[Any] = None


def jd_parser(state: WorkflowState) -> WorkflowState:
    """
    Parse Job Description: extract required skills and defaults.
    """
    jd_text = state.jd_text
    skills = extract_skills(jd_text)

    state.jd = {
        "text": jd_text,
        "skills": set(skills),
        "min_score": 0.1,
        "min_experience": 2
    }

    return state


def resume_parser(state: WorkflowState) -> WorkflowState:
    """
    Parse each resume: extract skills, experience, links, matched/missing skills.
    """
    jd_skills = state.jd["skills"]  # JD skill set

    parsed_resumes = []
    for resume in state.resumes:
        parsed = parse_resume_text(resume["text"])

        matched_skills = sorted(set(parsed["skills"]) & jd_skills)
        missing_skills = sorted(jd_skills - set(parsed["skills"]))

        parsed["matched_skills"] = matched_skills
        parsed["missing_skills"] = missing_skills

        parsed_resumes.append(parsed)

    state.resumes = parsed_resumes
    return state


def vectorstore_builder(state: WorkflowState) -> WorkflowState:
    """
    Builds vector store from resumes.
    """
    vectordb = build_vectorStore(state.resumes)
    state.vectordb = vectordb
    return state


def compliance_checker(state: WorkflowState) -> WorkflowState:
    """
    Checks each candidate for compliance against policy.
    """
    for r in state.resumes:
        r["compliance"] = check_compliance(r)
    return state


def scoring_agent(state: WorkflowState) -> WorkflowState:
    """
    Calculates matching score and skill analysis for each resume.
    """
    for r in state.resumes:
        score = calculate_score(state.jd, r)
        r["score"] = score
    return state


def interview_question_generator(state: WorkflowState) -> WorkflowState:
    """
    Generates interview questions per resume.
    """
    for r in state.resumes:
        r["interview_ques"] = generate_interview_ques(r, state.jd, state.llm)
    return state


def build_workflow(llm, jd_text, resumes):
    Workflow = StateGraph(WorkflowState)

    Workflow.add_node("jd_parser", jd_parser)
    Workflow.add_node("resume_parser", resume_parser)
    Workflow.add_node("vectorstore_builder", vectorstore_builder)
    Workflow.add_node("compliance_checker", compliance_checker)
    Workflow.add_node("scoring_agent", scoring_agent)
    Workflow.add_node("interview_question_generator", interview_question_generator)

    Workflow.add_edge(START, "jd_parser")
    Workflow.add_edge("jd_parser", "resume_parser")
    Workflow.add_edge("resume_parser", "vectorstore_builder")
    Workflow.add_edge("vectorstore_builder", "compliance_checker")
    Workflow.add_edge("compliance_checker", "scoring_agent")
    Workflow.add_edge("scoring_agent", "interview_question_generator")
    Workflow.add_edge("interview_question_generator", END)

    return Workflow.compile()
