import os
import streamlit as st
from dotenv import load_dotenv
from src.utils.helpers import *
from src.generator.question_generator import QuestionGenerator
from src.config.settings import settings
load_dotenv()


def main():
    st.set_page_config(page_title="Study Buddy AI" , page_icon="📚")

    if 'quiz_manager'not in st.session_state:
        st.session_state.quiz_manager = QuizManager()

    if 'quiz_generated'not in st.session_state:
        st.session_state.quiz_generated = False

    if 'quiz_submitted'not in st.session_state:
        st.session_state.quiz_submitted = False

    if 'rerun_trigger'not in st.session_state:
        st.session_state.rerun_trigger = False
        

    st.title("📚 Study Buddy AI")
    st.markdown("*Your AI-Powered Quiz Generator*")

    st.sidebar.header("⚙️ Quiz Settings")

    # Question Type
    question_type = st.sidebar.selectbox(
        "Select Question Type" ,
        ["Multiple Choice" , "Fill in the Blank"],
        index=0
    )

    # Topic
    topic = st.sidebar.text_input("Enter Topic" , placeholder="Nigeria History, Chemistry, Geography")
    
    # Quick topic suggestions
    st.sidebar.markdown("**Quick Topics:**")
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        if st.button("🧪 Chemistry", key="chem", use_container_width=True):
            st.session_state.selected_topic = "Chemistry"
            st.rerun()
        if st.button("🌍 Geography", key="geo", use_container_width=True):
            st.session_state.selected_topic = "Geography"
            st.rerun()
    
    with col2:
        if st.button("📚 History", key="hist", use_container_width=True):
            st.session_state.selected_topic = "History"
            st.rerun()
        if st.button("🧮 Mathematics", key="math", use_container_width=True):
            st.session_state.selected_topic = "Mathematics"
            st.rerun()
    
    if st.sidebar.button("💻 Programming", key="prog", use_container_width=True):
        st.session_state.selected_topic = "Programming"
        st.rerun()
    
    # Apply selected topic if button was clicked
    if 'selected_topic' in st.session_state and st.session_state.selected_topic:
        topic = st.session_state.selected_topic
        # Clear the selection after applying
        st.session_state.selected_topic = None

    # Difficulty
    difficulty = st.sidebar.selectbox(
        "Difficulty Level",
        ["Easy" , "Medium" , "Hard"],
        index=1
    )

    # Number of Questions
    num_questions=st.sidebar.number_input(
        "Number of Questions",
        min_value=1,  max_value=10 , value=5
    )

    st.sidebar.markdown("---")
    st.sidebar.subheader("🤖 AI Settings")

    # Model Selection
    selected_model = st.sidebar.selectbox(
        "Select AI Model",
        settings.AVAILABLE_MODELS,
        index=0,
        help="Choose which GROQ model to use for generating questions"
    )

    # Persona Selection
    selected_persona = st.sidebar.selectbox(
        "Select Quiz Persona",
        list(settings.PERSONAS.keys()),
        index=0,
        help="Choose the teaching style for question generation"
    )

    st.sidebar.markdown("---")

    
    if st.sidebar.button("🎯 Generate Quiz", type="primary"):
        if not topic:
            st.sidebar.error("Please enter a topic!")
        else:
            st.session_state.quiz_submitted = False

            with st.spinner(f"Generating {num_questions} questions using {selected_model}..."):
                generator = QuestionGenerator(model_name=selected_model, persona=selected_persona)
                success = st.session_state.quiz_manager.generate_questions(
                    generator,
                    topic,question_type,difficulty,num_questions
                )

            st.session_state.quiz_generated= success
            if success:
                st.sidebar.success("✅ Quiz generated successfully!")
            rerun()

    if st.session_state.quiz_generated and st.session_state.quiz_manager.questions:
        st.header("📝 Quiz")
        st.info(f"**Topic:** {topic} | **Difficulty:** {difficulty} | **Model:** {selected_model} | **Persona:** {selected_persona}")
        st.session_state.quiz_manager.attempt_quiz()

        if st.button("Submit Quiz", type="primary"):
            st.session_state.quiz_manager.evaluate_quiz()
            st.session_state.quiz_submitted = True
            rerun()

    if st.session_state.quiz_submitted:
        st.header("🎓 Quiz Results")
        results_df = st.session_state.quiz_manager.generate_result_dataframe()

        if not results_df.empty:
            correct_count = results_df["is_correct"].sum()
            total_questions = len(results_df)
            score_percentage = (correct_count/total_questions)*100
            
            # Display score with emoji
            if score_percentage >= 80:
                st.success(f"🎉 Excellent! Score: {score_percentage:.1f}% ({correct_count}/{total_questions})")
            elif score_percentage >= 60:
                st.info(f"👍 Good job! Score: {score_percentage:.1f}% ({correct_count}/{total_questions})")
            else:
                st.warning(f"📖 Keep practicing! Score: {score_percentage:.1f}% ({correct_count}/{total_questions})")

            st.markdown("---")

            for _, result in results_df.iterrows():
                question_num = result['question_number']
                if result['is_correct']:
                    st.success(f"✅ Question {question_num} : {result['question']}")
                else:
                    st.error(f"❌ Question {question_num} : {result['question']}")
                    st.write(f"**Your answer:** {result['user_answer']}")
                    st.write(f"**Correct answer:** {result['correct_answer']}")
                
                st.markdown("---")

            
            if st.button("💾 Save Results"):
                saved_file = st.session_state.quiz_manager.save_to_csv()
                if saved_file:
                    with open(saved_file,'rb') as f:
                        st.download_button(
                            label="📥 Download Results CSV",
                            data=f.read(),
                            file_name=os.path.basename(saved_file),
                            mime='text/csv'
                        )
                else:
                    st.warning("No results available")

if __name__=="__main__":
    main()
