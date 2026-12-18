#modules/document_rag_service.py
from modules.llm import answer_with_context
from modules.config import aoai_model  
  
  
def answer_document_question(
    document_text: str,  
    question: str,  
    source_file: str = None,  
    model_name: str = aoai_model,  
) -> dict:  
    document_text = (document_text or "").strip()  
    question = (question or "").strip()  
  
    if not document_text:  
        raise ValueError("document_text is empty")  
    if not question:  
        raise ValueError("question is empty")  
  
    answer = answer_with_context(
        question=question,
        current_call_summary="",
        contexts=[{
            "title": source_file or "選択中の文書",
            "content": document_text,
        }],
        model_name=model_name,
    )
  
    return {  
        "answer": answer,  
        "source_file": source_file or "選択中の文書",
    }  