from langchain_community.document_loaders import PyPDFLoader
from toolkit.links.github import get_github_info
from toolkit.links.linkedin import get_linkedin_info

def load_resumes(folder_path):
    """
    Loads resume PDFs into text + enrichment links.
    """

    resumes = []
    
    for path in folder_path:
        loader = PyPDFLoader(path)
        pages = loader.load()
        text = " ".join([p.page_content for p in pages])

        resumes.append({
            "text" : text,
            "links" : {
                "github" : get_github_info(text).get("profile_url",""),
                "linkedin" : get_linkedin_info(text).get("profile_url","")
            }
        })

    return resumes
    
