import json
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

def extract_award_info_with_llm(raw_text, title, tags):
    """
    Use OpenAI to extract structured award information from raw text.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Warning: OPENAI_API_KEY not found in .env file")
        return None

    llm = ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert at extracting award information from web pages.
Extract the following information from the text:
- Award name
- Award amount (if mentioned)
- Eligibility criteria (as a list of requirements)
- Application deadline (if mentioned)
- Brief description

Return the information in JSON format with keys: name, amount, eligibility, deadline, description.
If information is not found, use null for that field."""),
        ("user", "Title: {title}\n\nTags: {tags}\n\nText: {text}")
    ])

    try:
        # Truncate text if too long (keep first 3000 chars)
        truncated_text = raw_text[:3000] if len(raw_text) > 3000 else raw_text

        chain = prompt | llm
        response = chain.invoke({
            "title": title,
            "tags": ", ".join(tags),
            "text": truncated_text
        })

        # Parse JSON from response
        import re
        json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
        if json_match:
            award_info = json.loads(json_match.group())
            return award_info

    except Exception as e:
        print(f"Error processing with LLM: {e}")
        return None

def process_scraped_awards():
    """
    Process all scraped awards and extract structured information using LLM.
    """
    scraped_file = Path("data/scraped_awards.json")

    if not scraped_file.exists():
        print("No scraped awards found. Please run the scraper first.")
        return

    with open(scraped_file, 'r') as f:
        scraped_awards = json.load(f)

    processed_awards = []

    for i, award in enumerate(scraped_awards):
        print(f"Processing award {i+1}/{len(scraped_awards)}")

        extracted = extract_award_info_with_llm(
            award.get("raw_text", ""),
            award.get("title", ""),
            award.get("tags", [])
        )

        if extracted:
            processed_award = {
                "url": award.get("url"),
                "title": extracted.get("name") or award.get("title"),
                "amount": extracted.get("amount"),
                "eligibility": extracted.get("eligibility", []),
                "deadline": extracted.get("deadline") or award.get("metadata", {}).get("deadline"),
                "description": extracted.get("description"),
                "tags": award.get("tags", []),
                "metadata": award.get("metadata", {})
            }
        else:
            # Fallback to basic structure
            processed_award = {
                "url": award.get("url"),
                "title": award.get("title"),
                "amount": None,
                "eligibility": [],
                "deadline": award.get("metadata", {}).get("deadline"),
                "description": None,
                "tags": award.get("tags", []),
                "metadata": award.get("metadata", {})
            }

        processed_awards.append(processed_award)

    # Save processed data
    output_file = Path("data/processed_awards.json")
    with open(output_file, 'w') as f:
        json.dump(processed_awards, f, indent=2)

    print(f"\nProcessed {len(processed_awards)} awards")
    print(f"Saved to {output_file}")

    return processed_awards

if __name__ == "__main__":
    process_scraped_awards()
