import streamlit as st
import json
from pathlib import Path
from utils.pipeline import process_new_award_sources


def show_admin_form():
    """Display admin form for adding award sources"""
    st.header("Admin: Add Award Sources")

    with st.form("admin_award_form"):
        st.subheader("Award Information")

        # Award URLs
        urls_input = st.text_area(
            "Award URLs (one per line)",
            placeholder="https://uwaterloo.ca/student-awards/...\nhttps://uwaterloo.ca/...",
            height=100,
        )

        # Award tags/categories
        tags_input = st.text_input(
            "Tags/Categories (comma-separated)",
            placeholder="international students, engineering, financial need",
        )

        # Award metadata
        st.subheader("Metadata (Optional)")
        year = st.text_input("Academic Year", placeholder="2024-2025")
        deadline = st.date_input("Application Deadline", value=None)

        # Submit button
        submitted = st.form_submit_button("Add Award Sources")

        if submitted:
            # Parse URLs
            urls = [url.strip() for url in urls_input.split("\n") if url.strip()]

            # Parse tags
            tags = [tag.strip() for tag in tags_input.split(",") if tag.strip()]

            if not urls:
                st.error("Please provide at least one URL")
                return

            # Create award source entry
            award_source = {
                "urls": urls,
                "tags": tags,
                "year": year if year else None,
                "deadline": str(deadline) if deadline else None,
            }

            # Save to file
            data_dir = Path("data")
            data_dir.mkdir(exist_ok=True)

            sources_file = data_dir / "award_sources.json"

            # Load existing sources or create new list
            if sources_file.exists():
                with open(sources_file, "r") as f:
                    sources = json.load(f)
            else:
                sources = []

            sources.append(award_source)

            # Save updated sources
            with open(sources_file, "w") as f:
                json.dump(sources, f, indent=2)

            st.success(f"Added {len(urls)} award URL(s) with {len(tags)} tag(s)")
            st.json(award_source)

    # Process button - runs the full pipeline
    if st.button("Process All Award Sources", type="secondary"):
        # Create placeholders for live updates
        progress_container = st.container()
        status_text = progress_container.empty()
        progress_bar = progress_container.progress(0)
        step_info = progress_container.empty()

        # Progress callback function
        def update_ui(step, message, current, total):
            status_text.info(f"**Step {step}/4:** {message}")
            if total > 0:
                progress_value = current / total
                progress_bar.progress(progress_value)
                step_info.caption(f"Progress: {current}/{total}")

        # Run the pipeline with progress updates
        result = process_new_award_sources(progress_callback=update_ui)

        # Clear progress indicators
        progress_bar.empty()
        step_info.empty()

        if result["success"]:
            status_text.success("✓ Processing complete!")

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("New Awards Added", result["new_urls"])
            with col2:
                st.metric("Duplicates Skipped", result["duplicates"])
            with col3:
                st.metric("Total Awards", result["total_awards"])

            if result["duplicates"] > 0:
                with st.expander("Duplicate URLs (skipped)"):
                    for url in result["duplicate_list"]:
                        st.write(f"- {url}")

            if result["errors"]:
                with st.expander("Errors", expanded=False):
                    for error in result["errors"]:
                        st.error(error)

            st.info("Your awards are now searchable in the student interface!")
        else:
            status_text.error(f"Processing failed: {result.get('message')}")

    # Display existing sources
    sources_file = Path("data/award_sources.json")
    if sources_file.exists():
        with open(sources_file, "r") as f:
            sources = json.load(f)

        if sources:
            st.subheader(f"Existing Award Sources ({len(sources)})")
            for i, source in enumerate(sources):
                with st.expander(f"Source {i+1}: {len(source['urls'])} URL(s)"):
                    st.json(source)
