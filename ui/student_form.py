import streamlit as st
from recommender.recommendation_engine import get_award_recommendations

def show_student_form():
    """Display student form for finding eligible awards"""
    st.header("Find Awards You're Eligible For")

    with st.form("student_profile_form"):
        st.subheader("Your Profile")

        # Basic demographics
        col1, col2 = st.columns(2)

        with col1:
            faculty = st.selectbox(
                "Faculty/Program",
                ["Engineering", "Mathematics", "Science", "Arts", "Environment", "Health", "Other"]
            )

            year_of_study = st.selectbox(
                "Year of Study",
                ["1st Year", "2nd Year", "3rd Year", "4th Year", "Graduate"]
            )

            gpa = st.selectbox(
                "GPA Range",
                ["80-100%", "70-79%", "60-69%", "Below 60%"]
            )

        with col2:
            student_status = st.selectbox(
                "Student Status",
                ["Domestic", "International"]
            )

            financial_need = st.selectbox(
                "Financial Need",
                ["Yes", "No", "Prefer not to say"]
            )

            coop_status = st.selectbox(
                "Co-op Student",
                ["Yes", "No"]
            )

        # Additional criteria
        st.subheader("Additional Information")

        extracurriculars = st.multiselect(
            "Extracurricular Activities (select all that apply)",
            ["Student Government", "Clubs/Organizations", "Varsity Sports",
             "Intramural Sports", "Volunteering", "Research", "None"]
        )

        additional_info = st.text_area(
            "Additional Information (Optional)",
            placeholder="Any other relevant information (disabilities, indigenous status, specific programs, etc.)",
            height=100
        )

        # Submit button
        submitted = st.form_submit_button("Find Eligible Awards")

        if submitted:
            # Create student profile
            profile = {
                "faculty": faculty,
                "year_of_study": year_of_study,
                "gpa": gpa,
                "student_status": student_status,
                "financial_need": financial_need,
                "coop_status": coop_status,
                "extracurriculars": extracurriculars,
                "additional_info": additional_info
            }

            # Store in session state
            st.session_state.student_profile = profile
            st.session_state.show_chat = True

    # Show chatbot interface after profile submission
    if st.session_state.get("show_chat") and st.session_state.get("student_profile"):
        st.markdown("---")
        st.subheader("Chat with Awards Assistant")
        st.caption("💡 **Prototype Note:** Responses may take 10-30 seconds. Production version will use caching and optimization for instant results.")

        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []

            # Get initial recommendations
            with st.spinner("🔍 Finding awards for you... (This may take 10-30 seconds in prototype mode. Production will be faster!)"):
                try:
                    result = get_award_recommendations(st.session_state.student_profile)

                    # Add assistant's initial message
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result["explanation"]
                    })

                    # Store awards for reference
                    st.session_state.current_awards = result["awards"]

                except Exception as e:
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": f"Error getting recommendations: {str(e)}. Make sure you've run the data processing scripts first."
                    })

        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Display award cards if available
        if st.session_state.get("current_awards"):
            st.markdown("### Recommended Awards")
            for award in st.session_state.current_awards:
                with st.expander(f"🎓 {award['title']}"):
                    if award.get('amount'):
                        st.write(f"**Amount:** {award['amount']}")
                    if award.get('deadline'):
                        st.write(f"**Deadline:** {award['deadline']}")
                    if award.get('url'):
                        st.write(f"**Link:** [{award['url']}]({award['url']})")
                    if award.get('tags'):
                        st.write(f"**Tags:** {', '.join(award['tags'])}")

        # Chat input
        if user_question := st.chat_input("Ask me about awards..."):
            # Add user message to chat
            st.session_state.messages.append({
                "role": "user",
                "content": user_question
            })

            # Display user message
            with st.chat_message("user"):
                st.markdown(user_question)

            # Get response from recommendation engine
            with st.chat_message("assistant"):
                with st.spinner("🤔 Thinking... (Processing with AI - production will be optimized for speed)"):
                    try:
                        result = get_award_recommendations(
                            st.session_state.student_profile,
                            user_question
                        )

                        st.markdown(result["explanation"])

                        # Update awards if new ones found
                        if result["awards"]:
                            st.session_state.current_awards = result["awards"]

                        # Add to chat history
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": result["explanation"]
                        })

                    except Exception as e:
                        error_msg = f"Sorry, I encountered an error: {str(e)}"
                        st.markdown(error_msg)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": error_msg
                        })

        # Reset button
        if st.button("Start Over"):
            for key in ["student_profile", "show_chat", "messages", "current_awards"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()
