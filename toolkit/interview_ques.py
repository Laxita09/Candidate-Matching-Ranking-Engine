from langchain.prompts import PromptTemplate

def generate_interview_ques(candidate , jd , llm):
    prompt = PromptTemplate(
        input_variables = ["jd" , "resume"],
        template = """
You are an HR specialist tasked with creating 5-7 interview questions for a candidate applying to the following job.

Job Description:
{jd}

Candidate Resume:
{resume}

The questions should focus on skills, experience, and any areas that seem weaker or missing in the candidate's profile.

List the questions clearly:

"""
)
    
    chain = prompt | llm
    
    output = chain.invoke({"jd": jd["text"], "resume": candidate["text"]}).content
    
    questions = [q.strip() for q in output.split("\n") if q.strip()]
    return questions