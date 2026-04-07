import re
import requests

def extract_github_link(text : str) -> str:
    match = re.search(r"(https?://)?(www\.)?github\.com/([A-Za-z0-9_-]+)", text)

    if match:
        username = match.group(3)
        return f"https://github.com/{username}"
    return ""


def fetch_github_data(username : str) -> dict :
    url = f"https://api.github.com/users/{username}"

    try:
        response = requests.get(url , timeout=5)
        if response.status_code == 200:
            user = response.json()
            return {
            "public_repos" : user.get("public_repos" ,0),
            "followers" : user.get("followers" ,0),
            "following" : user.get("following" ,0),
            "profile_url" : user.get("html_url" ,""),
            "source" : "api"
            }
        
        else:
            return {"error": f"GitHub API returned {response.status_code}"}
           
    except requests.RequestException as e:
        return{ "error" : str(e) }
    

def get_github_info(text : str) -> dict :
    link = extract_github_link(text)

    if not link : 
        return{ "profile_url" : "" , "error" : "NO Github Link Found"}
    
    username_match = re.search(r"github\.com/([A-Za-z0-9_-]+)", link)

    if username_match:
        username = username_match.group(1)
        data = fetch_github_data(username)
        return data
    
    return {"profile_url" : link , "error" : " Could not extract username"}




