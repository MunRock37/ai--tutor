import os
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from agents.prompts import TUTOR_SYSTEM_PROMPT, TUTOR_USER_PROMPT_TEMPLATE
from dotenv import load_dotenv

load_dotenv()

class TutorAgent:
    def __init__(self):
        llm_model = os.environ.get("LLM_MODEL", "gemini-2.5-flash")
        # Initialize Gemini LLM. It maps SystemMessage to system_instruction internally if using 1.5+
        self.llm = ChatGoogleGenerativeAI(model=llm_model)

    def run(self, question: str, context_chunks: list[dict]) -> dict:
        """
        Args:
          question: Student's question string
          context_chunks: List from retriever.retrieve()
    
        Returns dict:
          {
            "answer": str,
            "sources": list[str]   # deduplicated source filenames
          }
        """
        context_str = ""
        sources = set()
        
        for chunk in context_chunks:
            source = chunk.get('source', 'unknown')
            sources.add(source)
            content = chunk.get('content', '')
            context_str += f"[Source: {source}]\n{content}\n\n"
            
        system_message = SystemMessage(content=TUTOR_SYSTEM_PROMPT)
        user_content = TUTOR_USER_PROMPT_TEMPLATE.format(context=context_str, question=question)
        user_message = HumanMessage(content=user_content)
        
        response = self.llm.invoke([system_message, user_message])
        
        return {
            "answer": response.content,
            "sources": list(sources)
        }
