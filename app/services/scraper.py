import requests
from bs4 import BeautifulSoup
import os

KNOWLEDGE_FILE_PATH = os.path.join('data', 'knowledge_base.txt')
URL_TO_SCRAPE = "https://www.occamsadvisory.com"

def scrape_website():
    """
    Scrapes the text content from the Occams Advisory website.
    Saves the content into a local text file.
    """
    try:
        print("Starting website scrape...")
        response = requests.get(URL_TO_SCRAPE)
        response.raise_for_status()  # Raise an exception for bad status codes

        soup = BeautifulSoup(response.content, 'html.parser')

        # Extract text from paragraphs, headers, and list items for better coverage
        text_elements = soup.find_all(['p', 'h1', 'h2', 'h3', 'li', 'span', 'div'])
        
        content = ""
        for element in text_elements:
            text = element.get_text(separator=' ', strip=True)
            if text:
                content += text + "\n"

        # Ensure the data directory exists
        os.makedirs(os.path.dirname(KNOWLEDGE_FILE_PATH), exist_ok=True)

        with open(KNOWLEDGE_FILE_PATH, 'w', encoding='utf-8') as f:
            f.write(content)
            
        print(f"Scraping successful. Knowledge base saved to {KNOWLEDGE_FILE_PATH}")
        return True

    except requests.RequestException as e:
        print(f"Error during scraping: {e}")
        return False

if __name__ == '__main__':
    scrape_website()