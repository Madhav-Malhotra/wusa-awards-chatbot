import hashlib
import streamlit as st
import os

def hash_password(password):
    """Generate SHA-256 hash of password"""
    return hashlib.sha256(password.encode()).hexdigest()

def check_password():
    """
    Returns True if the user entered the correct password.
    Uses SHA-256 hash comparison for security.
    """

    def password_entered():
        """Checks whether a password entered by the user is correct."""
        entered_hash = hash_password(st.session_state["password"])

        # Get expected hash from Streamlit secrets or environment variable
        if "PASSWORD_HASH" in st.secrets:
            expected_hash = st.secrets["PASSWORD_HASH"]
        else:
            expected_hash = os.getenv("PASSWORD_HASH")

        if expected_hash and entered_hash == expected_hash:
            st.session_state["password_correct"] = True
            del st.session_state["password"]  # Don't store password
        else:
            st.session_state["password_correct"] = False

    # Return True if password already verified
    if st.session_state.get("password_correct", False):
        return True

    # Show password input
    st.title("🎓 WUSA Awards Finder")
    st.markdown("### Access Required")
    st.text_input(
        "Enter Password",
        type="password",
        on_change=password_entered,
        key="password"
    )

    if "password_correct" in st.session_state and not st.session_state["password_correct"]:
        st.error("😕 Password incorrect")

    st.caption("💡 **For Admins:** Generate hash with: `python -c 'import hashlib; print(hashlib.sha256(\"your_password\".encode()).hexdigest())'`")

    return False
