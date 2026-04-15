from agents.prompts import EVALUATOR_SYSTEM_PROMPT, TUTOR_SYSTEM_PROMPT

def test_prompts_exist():
    assert "expert AI tutor" in TUTOR_SYSTEM_PROMPT
    assert "strict but fair AI evaluator" in EVALUATOR_SYSTEM_PROMPT
    
def test_tutor_prompt_contains_rules():
    assert "NEVER make up information" in TUTOR_SYSTEM_PROMPT
    
def test_orchestrator_defined():
    # checking imports don't fail and graphs compile correctly
    from agents.orchestrator import ask_app, answer_app
    assert ask_app is not None
    assert answer_app is not None
