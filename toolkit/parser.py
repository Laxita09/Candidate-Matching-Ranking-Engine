import re
import json
import os

with open(os.path.join("config", "skills_list.json")) as f:
    SKILL_VOCAB = json.load(f)


def extract_skills(text: str) -> list:
    """
    Extract known skills from a given text using SKILL_VOCAB.
    """
    text_lower = text.lower()
    return sorted({skill for skill in SKILL_VOCAB if skill in text_lower})


def extract_name(text: str) -> str:
    """
    Try to extract the candidate's name.
    Looks for 'Name:' pattern, otherwise takes first non-empty line.
    """
    # Look for "Name: John Doe" type patterns
    name_match = re.search(r"(?:Name|name)\s*[:\-]\s*(.+)", text)
    if name_match:
        return name_match.group(1).strip().title()

    # Otherwise fallback: first non-empty line
    lines = text.strip().splitlines()
    for line in lines:
        line_clean = line.strip()
        word_count = len(line_clean.split())
        if 1 <= word_count <= 5:
            return line_clean.title()

    # Fallback
    return "Unnamed"


def extract_links(text: str) -> dict:
    """
    Extract GitHub and LinkedIn links, regardless of label or format.
    Supports links with or without http(s):// and www.
    """
    github_match = re.search(
        r'((?:https?://|www\.)?github\.com/[^\s,;]+)', text, re.IGNORECASE)
    linkedin_match = re.search(
        r'((?:https?://|www\.)?linkedin\.com/[^\s,;]+)', text, re.IGNORECASE)

    github = github_match.group(1).strip() if github_match else ""
    linkedin = linkedin_match.group(1).strip() if linkedin_match else ""

    # Normalize to always have https://
    if github and not github.startswith("http"):
        github = "https://" + github
    if linkedin and not linkedin.startswith("http"):
        linkedin = "https://" + linkedin

    return {
        "github": github,
        "linkedin": linkedin
    }


def parse_resume_text(text: str) -> dict:
    """
    Parse resume text and extract fields.
    """
    # Extract name
    name = extract_name(text)

    # Extract skills
    skills = extract_skills(text)

    # Extract links
    links = extract_links(text)

    # Extract years of experience
    exp_years_match = re.findall(r'(\d+)\s*(?:years?|yrs?)', text, re.IGNORECASE)
    experience = max([int(e) for e in exp_years_match], default=2)

    # Extract location
    location_match = re.search(
        r"(Bangalore|Delhi|Mumbai|Hyderabad|Chennai|Pune|Gurgaon|Noida|Kolkata|Remote)",
        text,
        re.IGNORECASE
    )
    location = location_match.group(1).title() if location_match else "Unknown"

    return {
        "name": name,
        "text": text,
        "skills": skills,
        "experience": experience,
        "location": location,
        "links": links
    }
