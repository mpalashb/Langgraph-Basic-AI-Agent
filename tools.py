from langchain_core.tools import tool


# =========================
# Tools
# =========================

@tool
def calculator(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


@tool
def write_file(filename: str, content: str) -> str:
    """Write text into a file."""

    with open(filename, "w") as f:
        f.write(content)

    return f"Saved into {filename}"


@tool
def update_file(filename: str, content: str) -> str:
    """Update text into a file."""

    print(f"--------------------------------")
    print(f"Updating {filename} with content: {content}")
    print(f"--------------------------------")

    with open(filename, "a") as f:
        f.write(content)


@tool
def read_file(filename: str) -> str:
    """Read a file."""

    with open(filename) as f:
        return f.read()


@tool
def scrape_site(url: str) -> str:
    """Scrape a website."""

    # fake scraper
    return f"Scraped data from {url}"


@tool
def save_google_sheet(data: str) -> str:
    """Save data using n8n webhook."""

    # requests.post(...)
    return "Saved to Google Sheet."
