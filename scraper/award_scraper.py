import requests
from bs4 import BeautifulSoup
import json
from pathlib import Path

def scrape_award_page(url):
    """
    Scrape award information from a given URL.
    Returns a dictionary with award details.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')

        # Extract text content
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Get text
        text = soup.get_text()

        # Clean up text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)

        # Try to extract title
        title = None
        if soup.title:
            title = soup.title.string
        elif soup.h1:
            title = soup.h1.get_text().strip()

        award_data = {
            "url": url,
            "title": title,
            "raw_text": text,
            "success": True
        }

        return award_data

    except Exception as e:
        return {
            "url": url,
            "error": str(e),
            "success": False
        }

def scrape_all_sources():
    """
    Scrape all award sources from award_sources.json
    and save results to scraped_awards.json
    """
    sources_file = Path("data/award_sources.json")

    if not sources_file.exists():
        print("No award sources found. Please add sources through the admin interface.")
        return

    with open(sources_file, 'r') as f:
        sources = json.load(f)

    scraped_awards = []

    for source in sources:
        urls = source.get("urls", [])
        tags = source.get("tags", [])

        for url in urls:
            print(f"Scraping: {url}")
            award_data = scrape_award_page(url)

            if award_data["success"]:
                award_data["tags"] = tags
                award_data["metadata"] = {
                    "year": source.get("year"),
                    "deadline": source.get("deadline")
                }
                scraped_awards.append(award_data)
                print(f"✓ Success")
            else:
                print(f"✗ Failed: {award_data.get('error')}")

    # Save scraped data
    output_file = Path("data/scraped_awards.json")
    with open(output_file, 'w') as f:
        json.dump(scraped_awards, f, indent=2)

    print(f"\nScraped {len(scraped_awards)} awards successfully")
    print(f"Saved to {output_file}")

    return scraped_awards

if __name__ == "__main__":
    scrape_all_sources()
