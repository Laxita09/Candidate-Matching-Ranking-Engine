import re

def extract_linkedin_link(text : str) -> str:
    match = re.search(r"(https?://)?(www\.)?linkedin\.com/in/[\w\-_]+", text)
    if match:
        return match.group(0)
    
    return ""


def get_linkedin_info(text : str) -> dict:
    link = extract_linkedin_link(text)

    if not link:
        return {"profile_url": "", "error": "No LinkedIn link found"}
    
    username_match = re.search(r"linkedin\.com/in/([\w\-_]+)", link)

    if username_match:
        username = username_match.group(1)
    else:
        username = None

    return {
        "profile_url": link,
        "username": username,
        "source": "link"
    }

