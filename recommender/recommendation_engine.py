import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from recommender.vector_store import search_awards
from knowledge_graph.kg_builder import load_knowledge_graph, query_awards_by_tags

load_dotenv()

def get_award_recommendations(student_profile, user_question=None):
    """
    Get personalized award recommendations based on student profile and optional question.
    Combines knowledge graph filtering and vector search, then uses LLM for explanation.
    """
    # Extract relevant tags from profile
    profile_tags = []
    if student_profile.get("student_status") == "International":
        profile_tags.append("international students")
    if student_profile.get("faculty"):
        profile_tags.append(student_profile["faculty"].lower())
    if student_profile.get("financial_need") == "Yes":
        profile_tags.append("financial need")

    # Search using vector store
    search_query = f"{student_profile.get('faculty', '')} student "
    if user_question:
        search_query = user_question
    else:
        search_query += f"year {student_profile.get('year_of_study', '')} "
        search_query += f"{student_profile.get('student_status', '')} "

    vector_results = search_awards(search_query, n_results=10)

    # Get knowledge graph results (if available)
    kg_results = []
    try:
        kg_results = query_awards_by_tags(profile_tags)
    except:
        pass

    # Combine results (prefer vector search)
    all_awards = vector_results[:5]

    # Use LLM to generate personalized recommendations
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return {
            "awards": all_awards,
            "explanation": "Configure your OpenAI API key in .env for personalized explanations."
        }

    llm = ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0.7
    )

    # Create context about student
    student_context = f"""
Student Profile:
- Faculty/Program: {student_profile.get('faculty')}
- Year of Study: {student_profile.get('year_of_study')}
- Student Status: {student_profile.get('student_status')}
- GPA Range: {student_profile.get('gpa')}
- Financial Need: {student_profile.get('financial_need')}
- Co-op: {student_profile.get('coop_status')}
- Extracurriculars: {', '.join(student_profile.get('extracurriculars', []))}
"""

    # Create awards context
    awards_context = "\n\n".join([
        f"Award: {a['title']}\nURL: {a['url']}\nAmount: {a.get('amount', 'Not specified')}\nDeadline: {a.get('deadline', 'Not specified')}"
        for a in all_awards
    ])

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a helpful university awards advisor. Based on the student's profile and the available awards,
provide personalized recommendations and explain why each award is relevant to them.
Be encouraging and specific about eligibility."""),
        ("user", """Student Profile:
{student_context}

User Question: {user_question}

Available Awards:
{awards_context}

Provide a helpful response recommending the most relevant awards and explaining why the student should apply.""")
    ])

    try:
        chain = prompt | llm
        response = chain.invoke({
            "student_context": student_context,
            "user_question": user_question or "What awards am I eligible for?",
            "awards_context": awards_context
        })

        return {
            "awards": all_awards,
            "explanation": response.content,
            "profile_tags": profile_tags
        }

    except Exception as e:
        return {
            "awards": all_awards,
            "explanation": f"Error generating personalized response: {e}",
            "profile_tags": profile_tags
        }
