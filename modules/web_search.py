import requests
from bs4 import BeautifulSoup
from modules.utils.helpers import print_info, print_error

class WebSearch:
    """Provides web search and scraping capabilities."""

    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    def search(self, query: str, num_results: int = 5) -> list:
        """
        Performs a Google search and returns a list of URLs.

        Args:
            query (str): The search query.
            num_results (int): The number of results to return.

        Returns:
            list: A list of result dictionaries, each containing 'title' and 'link'.
        """
        print_info(f"Searching the web for: '{query}'")
        search_url = f"https://www.google.com/search?q={query}&num={num_results}"

        try:
            response = requests.get(search_url, headers=self.headers)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            results = []
            for g in soup.find_all('div', class_='g'):
                a = g.find('a')
                if a:
                    title = g.find('h3').get_text() if g.find('h3') else "No title"
                    link = a['href']
                    if link.startswith('/url?q='):
                        link = link.split('/url?q=')[1].split('&sa=U')[0]
                    results.append({"title": title, "link": link})

            return results[:num_results]

        except requests.RequestException as e:
            print_error(f"Failed to perform search: {e}")
            return []

    def scrape_url(self, url: str) -> str:
        """
        Scrapes the text content of a given URL.

        Args:
            url (str): The URL to scrape.

        Returns:
            str: The cleaned text content of the page, or an error message.
        """
        print_info(f"Scraping content from: {url}")
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Remove script and style elements
            for script_or_style in soup(["script", "style"]):
                script_or_style.decompose()

            # Get text and clean it up
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)

            return text

        except requests.RequestException as e:
            print_error(f"Failed to scrape URL '{url}': {e}")
            return f"Error: Could not retrieve content from the URL."
