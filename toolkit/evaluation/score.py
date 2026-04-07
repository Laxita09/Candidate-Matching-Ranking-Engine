import re
import json


#load skills list from config
with open("config/skills_list.json") as f:
    KNOWN_SKILLS = set(skill.lower() for skill in json.load(f))



def extract_skills(text):
    """
    Extract only recognized skills from the text
    based on a predefined skills vocabulary.
    """

    words = set(
        re.findall(r"\b[a-zA-Z][a-zA-Z0-9+.#-]{1,19}\b", text.lower())
    )

    detected_skills = set()

    for skill in KNOWN_SKILLS:
        if skill in text.lower():
            detected_skills.add(skill)
    
    return detected_skills


def calculate_score(jd , candidate):
    jd_text = jd.get("text" , "")
    resume_text = candidate.get("text" , "")
    jd_skills = extract_skills(jd_text)
    resume_skills = extract_skills(resume_text)

    matched_skills = jd_skills & resume_skills
    missing_skills = jd_skills - resume_skills
    standout_skills = resume_skills - jd_skills

    if jd_skills:
        skills_overlap = len(matched_skills) / len(jd_skills)
    else:
        skills_overlap = 0.0

    candidate_exp = candidate.get("experience", 0)
    exp_ratio = min(1.0, candidate_exp / 5)

    score = round(0.7 * skills_overlap + 0.3 * exp_ratio, 2)

    candidate["matched_skills"] = list(matched_skills)
    candidate["missing_skills"] = list(missing_skills)
    candidate["standout_skills"] = list(standout_skills)
    candidate["score"] = score

    print(f"[calculate_score] JD: {jd_skills} | Resume: {resume_skills} | Overlap: {matched_skills} | Score: {score}")


    return score






