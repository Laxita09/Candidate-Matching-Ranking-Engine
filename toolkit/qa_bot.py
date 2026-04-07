from langchain.memory import ConversationBufferMemory
from langchain.chains.llm import LLMChain
from langchain.prompts import PromptTemplate

def qa_assistant(query, jd, vectordb, llm):
    """
    Answers recruiter questions about candidates using JD, vector store and memory-enabled LLM.
    """
    
    docs = vectordb.similarity_search(query, k=5)
    context = "\n".join([doc.page_content for doc in docs])

    prompt = PromptTemplate(
        input_variables=["jd", "context", "query", "chat_history"],
        template="""
You are an AI recruiter assistant helping to answer questions about candidates based on their resumes and job description.

{chat_history}

Job Description:
{jd}

Candidate Data:
{context}

Recruiter Question:
{query}

Answer:
"""
    )

    memory = ConversationBufferMemory(
        memory_key="chat_history", 
        return_messages=True, 
        input_key="query"  
    )

    chain = LLMChain(
        llm=llm,
        prompt=prompt,
        memory=memory,
        verbose=False
    )

    return chain.run(jd=jd["text"], context=context, query=query)
