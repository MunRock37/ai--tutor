import json
import os
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from agents.prompts import EVALUATOR_SYSTEM_PROMPT, EVALUATOR_USER_PROMPT_TEMPLATE
from dotenv import load_dotenv

load_dotenv()

class EvaluatorAgent:
    def __init__(self):
        llm_model = os.environ.get("LLM_MODEL", "gemini-2.5-flash")
        self.llm = ChatGoogleGenerativeAI(model=llm_model)

    def run(self, question: str, ai_answer: str, student_answer: str) -> dict:
        """
        Returns parsed evaluation dict:
          {
            "score": int,
            "grade": str,
            "feedback": str,
            "strengths": list[str],
            "improvements": list[str]
          }
        """
        system_message = SystemMessage(content=EVALUATOR_SYSTEM_PROMPT)
        user_content = EVALUATOR_USER_PROMPT_TEMPLATE.format(
            question=question,
            ai_answer=ai_answer,
            student_answer=student_answer
        )
        user_message = HumanMessage(content=user_content)
        
        response = self.llm.invoke([system_message, user_message])
        content = response.content.strip()
        
        # Clean up markdown code blocks if the model wrapped it
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
            
        content = content.strip()
        
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            raise ValueError(f"Failed to parse Evaluator output as JSON: {content}")
