import streamlit as st
from ui.admin_form import show_admin_form
from ui.student_form import show_student_form
from utils.auth import check_password

# Page configuration
st.set_page_config(
    page_title="WUSA Awards Finder",
    page_icon="🎓",
    layout="wide"
)

# Check password before allowing access
if not check_password():
    st.stop()

# Title
st.title("🎓 WUSA Awards Finder")
st.markdown("*Helping University of Waterloo students find awards they're eligible for*")

# Sidebar navigation
st.sidebar.title("Navigation")
mode = st.sidebar.radio(
    "Select Mode",
    ["Student - Find Awards", "Admin - Add Award Sources"]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "**Student Mode**: Fill out your profile to find awards you're eligible for\n\n"
    "**Admin Mode**: Add new award sources by providing URLs and tags"
)

# Display selected mode
if mode == "Student - Find Awards":
    show_student_form()
else:
    show_admin_form()

# Footer
st.sidebar.markdown("---")
st.sidebar.caption("WUSA Awards Chatbot Prototype v0.1")
