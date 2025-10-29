"""
Pipeline to process award URLs end-to-end:
1. Scrape URLs
2. Process with LLM
3. Build knowledge graph
4. Create vector store
"""

import json
from pathlib import Path
from scraper.award_scraper import scrape_award_page
from scraper.data_processor import extract_award_info_with_llm
from knowledge_graph.kg_builder import build_knowledge_graph
from recommender.vector_store import create_vector_store


def get_all_scraped_urls():
    """Get set of all URLs that have been scraped"""
    scraped_file = Path("data/scraped_awards.json")
    if scraped_file.exists():
        with open(scraped_file, 'r') as f:
            scraped = json.load(f)
            return {award.get("url") for award in scraped}
    return set()


def process_new_award_sources(progress_callback=None):
    """
    Process all new award sources from award_sources.json.
    Only processes URLs that haven't been scraped yet.

    progress_callback: Optional function to call with progress updates
                      callback(step, message, current, total)
    Returns status and results.
    """
    def update_progress(step, message, current=0, total=0):
        if progress_callback:
            progress_callback(step, message, current, total)

    sources_file = Path("data/award_sources.json")

    if not sources_file.exists():
        return {
            "success": False,
            "message": "No award sources found"
        }

    with open(sources_file, 'r') as f:
        sources = json.load(f)

    # Get already scraped URLs
    existing_urls = get_all_scraped_urls()

    # Load existing scraped awards
    scraped_file = Path("data/scraped_awards.json")
    if scraped_file.exists():
        with open(scraped_file, 'r') as f:
            scraped_awards = json.load(f)
    else:
        scraped_awards = []

    # Load existing processed awards
    processed_file = Path("data/processed_awards.json")
    if processed_file.exists():
        with open(processed_file, 'r') as f:
            processed_awards = json.load(f)
    else:
        processed_awards = []

    new_urls_count = 0
    duplicate_urls = []
    errors = []

    # Count total new URLs
    total_new_urls = 0
    for source in sources:
        for url in source.get("urls", []):
            if url not in existing_urls:
                total_new_urls += 1

    update_progress(1, f"Found {total_new_urls} new URLs to process", 0, total_new_urls)

    # Step 1 & 2: Scrape and process each URL
    current_url = 0
    for source in sources:
        urls = source.get("urls", [])
        tags = source.get("tags", [])

        for url in urls:
            if url in existing_urls:
                duplicate_urls.append(url)
                continue

            current_url += 1
            update_progress(1, f"Scraping and processing URL {current_url}/{total_new_urls}", current_url, total_new_urls)

            # Scrape new URL
            award_data = scrape_award_page(url)

            if award_data["success"]:
                award_data["tags"] = tags
                award_data["metadata"] = {
                    "year": source.get("year"),
                    "deadline": source.get("deadline")
                }

                # Process with LLM immediately
                update_progress(2, f"Extracting data with LLM ({current_url}/{total_new_urls})", current_url, total_new_urls)

                extracted = extract_award_info_with_llm(
                    award_data.get("raw_text", ""),
                    award_data.get("title", ""),
                    tags
                )

                if extracted:
                    processed_award = {
                        "url": url,
                        "title": extracted.get("name") or award_data.get("title"),
                        "amount": extracted.get("amount"),
                        "eligibility": extracted.get("eligibility", []),
                        "deadline": extracted.get("deadline") or award_data["metadata"].get("deadline"),
                        "description": extracted.get("description"),
                        "tags": tags,
                        "metadata": award_data["metadata"]
                    }
                else:
                    # Fallback
                    processed_award = {
                        "url": url,
                        "title": award_data.get("title"),
                        "amount": None,
                        "eligibility": [],
                        "deadline": award_data["metadata"].get("deadline"),
                        "description": None,
                        "tags": tags,
                        "metadata": award_data["metadata"]
                    }

                scraped_awards.append(award_data)
                processed_awards.append(processed_award)
                existing_urls.add(url)
                new_urls_count += 1

            else:
                errors.append(f"{url}: {award_data.get('error')}")

    # Save updated data
    if new_urls_count > 0:
        update_progress(3, "Saving scraped data...", 1, 1)

        with open(scraped_file, 'w') as f:
            json.dump(scraped_awards, f, indent=2)

        with open(processed_file, 'w') as f:
            json.dump(processed_awards, f, indent=2)

        # Step 3: Rebuild knowledge graph
        update_progress(3, "Building knowledge graph...", 1, 1)
        try:
            build_knowledge_graph()
        except Exception as e:
            errors.append(f"Knowledge graph build error: {str(e)}")

        # Step 4: Rebuild vector store
        update_progress(4, "Creating vector store embeddings...", 1, 1)
        try:
            create_vector_store()
        except Exception as e:
            errors.append(f"Vector store error: {str(e)}")

    return {
        "success": True,
        "new_urls": new_urls_count,
        "duplicates": len(duplicate_urls),
        "duplicate_list": duplicate_urls,
        "errors": errors,
        "total_awards": len(processed_awards)
    }
