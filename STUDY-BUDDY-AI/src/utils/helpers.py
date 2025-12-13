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
        
        prompt = f"""You are evaluating a student's answer. Determine if the student's answer is correct or semantically equivalent to the expected answer.

Question: {question}
Expected Answer: {correct_answer}
Student's Answer: {user_answer}

Instructions:
- If the student's answer is exactly correct, respond with "CORRECT"
- If the student's answer is semantically equivalent (e.g., "1914" vs "in 1914" vs "the year 1914"), respond with "CORRECT"
- If the answer is wrong or irrelevant, respond with "INCORRECT"
- Only respond with either "CORRECT" or "INCORRECT", nothing else.

Your evaluation:"""

        response = llm.invoke(prompt)
        evaluation = response.content.strip().upper()
        
        return "CORRECT" in evaluation
    except Exception as e:
        # Fallback to basic string matching if AI fails
        return user_answer.strip().lower() == str(correct_answer).strip().lower()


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
            
