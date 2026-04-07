import json

policy = json.load(open("config/hiring_policies.json"))

def check_compliance(candidate):
    issues = []

    if candidate.get("experience" ,0) < policy["min_experience"]:
        issues.append("Not enough experience")
    
    return {"is_compliant": not issues , "issues" : issues}
