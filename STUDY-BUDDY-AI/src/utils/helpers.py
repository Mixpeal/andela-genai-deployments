import os
import streamlit as st
import pandas as pd
from src.generator.question_generator import QuestionGenerator
from src.llm.groq_client import get_groq_llm


def rerun():
    st.session_state['rerun_trigger'] = not st.session_state.get('rerun_trigger',False)


def evaluate_answer_with_ai(user_answer: str, correct_answer: str, question: str) -> bool:
    """Use AI to evaluate if user's answer is semantically correct."""
    try:
        llm = get_groq_llm()
        
        prompt = f"""You are a STRICT teacher grading a fill-in-the-blank question. Your job is to determine if the student's answer is correct.

Question: {question}
Correct Answer: {correct_answer}
Student's Answer: {user_answer}

STRICT Grading Rules:
1. If the factual content is WRONG, mark it INCORRECT (e.g., "Nigeria" ≠ "1900", "1914" ≠ "1915")
2. Only mark CORRECT if the answer is factually accurate and matches the expected answer
3. Minor formatting is OK (e.g., "1914" = "in 1914" = "the year 1914")
4. Numbers, names, places, dates must be exact (e.g., 1900 is NOT the same as 1914)
5. If student clearly got the wrong answer, mark INCORRECT

Examples:
- Correct answer: "Nigeria", Student: "Nigeria" → CORRECT
- Correct answer: "Nigeria", Student: "1900" → INCORRECT (wrong answer entirely)
- Correct answer: "1914", Student: "1914" → CORRECT
- Correct answer: "1914", Student: "1915" → INCORRECT (wrong year)
- Correct answer: "1914", Student: "in 1914" → CORRECT (same meaning)

Now evaluate the student's answer above. Respond with ONLY one word: CORRECT or INCORRECT

Answer:"""

        response = llm.invoke(prompt)
        evaluation = response.content.strip().upper()
        
        # Very strict checking - must start with CORRECT
        return evaluation.startswith("CORRECT")
    except Exception as e:
        # Fallback to strict string matching if AI fails
        clean_user = user_answer.strip().strip("'\"").lower()
        clean_correct = str(correct_answer).strip().strip("'\"").lower()
        return clean_user == clean_correct


class QuizManager:
    def __init__(self):
        self.questions=[]
        self.user_answers=[]
        self.results=[]

    def generate_questions(self, generator:QuestionGenerator , topic:str , question_type:str , difficulty:str , num_questions:int):
        self.questions=[]
        self.user_answers=[]
        self.results=[]

        try:
            for _ in range(num_questions):
                if question_type == "Multiple Choice":
                    question = generator.generate_mcq(topic,difficulty.lower())

                    self.questions.append({
                        'type' : 'MCQ',
                        'question' : question.question,
                        'options' : question.options,
                        'correct_answer': question.correct_answer
                    })

                else:
                    question = generator.generate_fill_blank(topic,difficulty.lower())

                    self.questions.append({
                        'type' : 'Fill in the blank',
                        'question' : question.question,
                        'correct_answer': question.answer
                    })
        except Exception as e:
            st.error(f"Error generating question {e}")
            return False
        
        return True
    

    def attempt_quiz(self):
        self.user_answers = []  # Clear previous answers
        for i,q in enumerate(self.questions):
            st.markdown(f"**Question {i+1} : {q['question']}**")

            if q['type']=='MCQ':
                user_answer = st.radio(
                    f"Select an answer for Question {i+1}",
                    q['options'],
                    key=f"mcq_{i}",
                    index=None  # Don't auto-select any option
                )

                self.user_answers.append(user_answer)

            else:
                user_answer=st.text_input(
                    f"Fill in the blank for Question {i+1}",
                    key = f"fill_blank_{i}"
                )

                self.user_answers.append(user_answer)

    def evaluate_quiz(self):
        self.results=[]

        for i, (q,user_ans) in enumerate(zip(self.questions,self.user_answers)):
            result_dict = {
                'question_number' : i+1,
                'question': q['question'],
                'question_type' :q["type"],
                'user_answer' : user_ans if user_ans else "Not answered",
                'correct_answer' : q["correct_answer"],
                "is_correct" : False
            }

            if q['type'] == 'MCQ':
                result_dict['options'] = q['options']
                result_dict["is_correct"] = user_ans == q["correct_answer"] if user_ans else False

            else:
                result_dict['options'] = []
                if user_ans:
                    # Use AI to evaluate fill-in-the-blank answers
                    with st.spinner(f"Evaluating answer {i+1}..."):
                        result_dict["is_correct"] = evaluate_answer_with_ai(
                            user_ans, 
                            q['correct_answer'],
                            q['question']
                        )

            self.results.append(result_dict)

    def generate_result_dataframe(self):
        if not self.results:
            return pd.DataFrame()
        
        return pd.DataFrame(self.results)
    
    def save_to_csv(self, filename_prefix="quiz_results"):
        if not self.results:
            st.warning("No results to save !!")
            return None
        
        df = self.generate_result_dataframe()


        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_filename = f"{filename_prefix}_{timestamp}.csv"

        os.makedirs('results' , exist_ok=True)
        full_path = os.path.join('results' , unique_filename)

        try:
            df.to_csv(full_path,index=False)
            st.success("Results saved sucesfully....")
            return full_path
        
        except Exception as e:
            st.error(f"Failed to save results {e}")
            return None
            
