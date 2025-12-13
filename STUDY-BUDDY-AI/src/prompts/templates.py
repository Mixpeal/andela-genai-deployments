from langchain.prompts import PromptTemplate

def get_mcq_prompt_template(persona_instruction):
    return PromptTemplate(
        template=(
            f"{persona_instruction}\n\n"
            "Generate a {difficulty} multiple-choice question about {topic}.\n\n"
            "Return ONLY a JSON object with these exact fields:\n"
            "- 'question': A clear, specific question\n"
            "- 'options': An array of exactly 4 possible answers\n"
            "- 'correct_answer': One of the options that is the correct answer\n\n"
            "Example format:\n"
            '{{\n'
            '    "question": "What is the capital of France?",\n'
            '    "options": ["London", "Berlin", "Paris", "Madrid"],\n'
            '    "correct_answer": "Paris"\n'
            '}}\n\n'
            "Your response:"
        ),
        input_variables=["topic", "difficulty"]
    )

def get_fill_blank_prompt_template(persona_instruction):
    return PromptTemplate(
        template=(
            f"{persona_instruction}\n\n"
            "Generate a {difficulty} fill-in-the-blank question about {topic}.\n\n"
            "Return ONLY a JSON object with these exact fields:\n"
            "- 'question': A sentence with '_____' marking where the blank should be\n"
            "- 'answer': The correct word or phrase that belongs in the blank\n\n"
            "Example format:\n"
            '{{\n'
            '    "question": "The capital of France is _____.",\n'
            '    "answer": "Paris"\n'
            '}}\n\n'
            "Your response:"
        ),
        input_variables=["topic", "difficulty"]
    )

# Backward compatibility - default templates
mcq_prompt_template = get_mcq_prompt_template("You are a professional educator.")
fill_blank_prompt_template = get_fill_blank_prompt_template("You are a professional educator.")