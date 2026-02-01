import requests
from bs4 import BeautifulSoup
import time
import os
from rich.progress import Progress
from rich.console import Console
import inquirer
from translations import translations

class WattpadScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.console = Console()
    
    def get_book_chapters(self, book_url):
        """Extract chapter URLs and titles from a Wattpad book."""
        try:
            # Extract story ID from URL
            story_id = book_url.split('/story/')[1].split('-')[0]
            api_url = f"https://www.wattpad.com/api/v3/stories/{story_id}"
            
            response = self.session.get(api_url)
            response.raise_for_status()
            data = response.json()
            
            book_title = data.get('title', 'Unknown Title')
            chapters = [{'url': part['url'], 'title': part.get('title', f'Chapter {i+1}')} for i, part in enumerate(data['parts'])]
            return book_title, chapters
        except Exception as e:
            print(f"Error fetching book: {e}")
            return None, []
    
    def scrape_chapter(self, chapter_url):
        """Scrape text content from a single chapter."""
        try:
            response = self.session.get(chapter_url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try <pre> tag first
            pre = soup.find('pre')
            if pre:
                text = pre.get_text().strip()
                # Remove author notes if present
                if '<<<<<<<' in text:
                    text = text.split('<<<<<<<', 1)[1].strip()
                # Remove comments and footer
                for marker in ['Continue to next part', "You'll also like", 'Where stories live']:
                    if marker in text:
                        text = text.split(marker, 1)[0].strip()
                        break
                return text
            
            # Fallback to div with class
            content = soup.find('div', {'class': 'panel panel-reading'})
            if content:
                paragraphs = content.find_all('p')
                text = '\n\n'.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                return text
            
            # Another fallback: find all p tags
            paragraphs = soup.find_all('p')
            # Filter out short paragraphs that are not story text
            story_paragraphs = [p for p in paragraphs if len(p.get_text().strip()) > 50]
            text = '\n\n'.join([p.get_text().strip() for p in story_paragraphs])
            # Remove comments and footer
            for marker in ['Continue to next part', "You'll also like", 'Where stories live']:
                if marker in text:
                    text = text.split(marker, 1)[0].strip()
                    break
            return text
        except Exception as e:
            print(f"Error scraping chapter {chapter_url}: {e}")
            return ""
    
    def save_book(self, book_url, output_file, lang='en'):
        """Scrape entire book and save to file."""
        self.console.print(translations[lang]['fetching'].format(book_url))
        book_title, chapters = self.get_book_chapters(book_url)
        
        if book_title is None:
            book_title = 'Unknown Title'
        
        if not chapters:
            self.console.print(translations[lang]['no_chapters'])
            return
        
        self.console.print(translations[lang]['found_chapters'].format(len(chapters)))
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"{book_title}\n")
            f.write("=" * len(book_title) + "\n\n")
            
            with Progress() as progress:
                task = progress.add_task(translations[lang]['scraping'].format(0, len(chapters)), total=len(chapters))
                for i, chapter in enumerate(chapters, 1):
                    text = self.scrape_chapter(chapter['url'])
                    
                    if text:
                        f.write(f"Chapter {i}: {chapter['title']}\n")
                        f.write("-" * (len(f"Chapter {i}: {chapter['title']}")) + "\n\n")
                        f.write(text)
                        f.write("\n\n\n")
                    
                    progress.update(task, advance=1, description=translations[lang]['scraping'].format(i, len(chapters)))
                    time.sleep(1)  # Be respectful with requests
        
        self.console.print(translations[lang]['saved'].format(output_file))


if __name__ == "__main__":
    scraper = WattpadScraper()
    
    # Language selection
    questions = [
        inquirer.List('language',
                      message="Select language / Dil seçin",
                      choices=['English', 'Türkçe'],
                      default='English'),
    ]
    answers = inquirer.prompt(questions)
    lang = 'en' if answers['language'] == 'English' else 'tr'
    
    # Input URL
    url_question = [
        inquirer.Text('url', message=translations[lang]['enter_url']),
    ]
    url_answer = inquirer.prompt(url_question)
    book_url = url_answer['url']
    
    # Input filename
    filename_question = [
        inquirer.Text('filename', message=translations[lang]['enter_filename'], default='book.txt'),
    ]
    filename_answer = inquirer.prompt(filename_question)
    output_file = filename_answer['filename'] or 'book.txt'
    
    scraper.save_book(book_url, output_file, lang)
