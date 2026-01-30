from config import LLM_MODEL, BASE_URLS, QUESTIONS, DIRECTIVES
import requests
from bs4 import BeautifulSoup
import ollama 
from md_parser import render_markdown

# Initialize the Ollama client

# Example usage of the settings
print(f'Using LLM model: {LLM_MODEL}')

# Function to crawl a URL and extract text and links
NON_VISUAL_TAGS = [
    "script",
    "style",
    "noscript",
    "header",
    "footer",
    "nav",
    "svg",
    "canvas",
    "iframe",
    "aside",
    "form",
    "input",
    "button",
    "select",
    "option",
    "textarea",
    "figure",
    "figcaption",
    "meta",
    "link",
    "head",
]


def extract_visible_text(soup):
    for tag in soup(NON_VISUAL_TAGS):
        tag.decompose()
    return soup.get_text(separator=" ", strip=True)

# Function to summarize text using the LLM with questions
def summarize_text(text, questions):
    try:
        # Prepare the prompt
        prompt = DIRECTIVES + '\n\n' + '\n'.join(questions) + '\n' + text
        
        # Use ollama.generate (or ollama.chat if you prefer message format)
        response = ollama.generate(model=LLM_MODEL, prompt=prompt)
        
        return response['response'] # Extract the text content
    except Exception as e:
        print(f'Error summarizing text: {e}')
        return None

# Main execution block
if __name__ == '__main__':
    for url in BASE_URLS:
        # If crawler is disabled, summarize the provided base URL directly
        response = requests.get(url)
        response.raise_for_status()  # Raise an error for bad responses
        soup = BeautifulSoup(response.text, "html.parser")
        text = extract_visible_text(soup)
        summary = summarize_text(text, QUESTIONS)
        print(f'Summary for {url}: {render_markdown(summary + "\n---\n\n")}')