
from ddgs import DDGS
from urllib.parse import urljoin
import requests


# Resolve redirect URLs to their final destination
def resolve_url(url):

    try:
        response = requests.get(
            url,
            allow_redirects=True,
            timeout=10,
            stream=True,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        final_url = response.url
        response.close()

        return final_url

    except requests.RequestException:
        return url


# Get web search results
def get_search_results(query, max_results=5):

    if not query.strip():
        return []

    results = list(
        DDGS().text(
            query,
            max_results=max_results
        )
    )

    print("\nDEBUG: Raw results received:", len(results))

    formatted_results = []

    for result in results:

        url = result.get("href", "")

        # Convert relative URLs into absolute URLs
        if url.startswith("/"):
            url = urljoin("https://duckduckgo.com", url)

        # Resolve redirect URL
        if url.startswith(("https://", "http://")):
            url = resolve_url(url)

        # Skip invalid URLs
        if not url.startswith(("https://", "http://")):
            continue

        formatted_results.append({
            "title": result.get("title", "No title"),
            "description": result.get("body", "No description"),
            "url": url
        })

    print("DEBUG: Formatted results:", len(formatted_results))

    return formatted_results


# Format search results
def format_search_results(results):

    if not results:
        return "No search results found."

    output = []

    for index, result in enumerate(results, start=1):

        output.append(
            f"""
Result {index}
Title: {result['title']}
Description: {result['description']}
URL: {result['url']}
"""
        )

    return "\n".join(output)


# Main web search function
def search_web(query, max_results=5):

    if not query.strip():
        return "Please provide a search query."

    try:
        results = get_search_results(query, max_results)
        return format_search_results(results)

    except Exception as error:
        return f"Web search failed: {error}"


# Run directly for testing
if __name__ == "__main__":

    query = input("What should Ravi AI search for? ")

    print("\nSearching the web...\n")

    print(search_web(query))
