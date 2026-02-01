# A very Basic Wattpad Scraper

A Python-based tool to scrape Wattpad stories and save them as text files. Features a nice TUI with support for multiple languages.

## Features

- Scrape entire Wattpad books chapter by chapter.
- Progress bar during scraping.
- Multi-language support (English and Turkish).
- Excludes user comments and footer content from the output. Altough it works a little bit janky.
- Respectful scraping with delays between requests.

## Installation

1. Clone or download the repository.
2. Install the required dependencies:

   ```bash
   pip install requests beautifulsoup4 rich inquirer
   ```

3. Run the scraper:

   ```bash
   python scraper.py
   ```

## Usage

1. Launch the script: `python scraper.py`
2. Select your preferred language (English or Türkçe).
3. Enter the Wattpad book URL (e.g., `https://www.wattpad.com/story/123456-title`).
4. Enter the output filename (default: `book.txt`).
5. The scraper will fetch chapters, display progress, and save the book to the specified file.

The output file will contain:
- Book title
- Formatted chapters with titles
- Clean story text without comments or ads

## Dependencies

- `requests` - For HTTP requests
- `beautifulsoup4` - For HTML parsing
- `rich` - For console output and progress bars
- `inquirer` - For interactive prompts

## Notes

- This tool is for personal use only. Respect Wattpad's terms of service and do not abuse the scraping functionality.
- Scraping may be slow due to built-in delays to avoid overloading the server.
- If a story has many chapters, the process may take time.

## License

This project is open-source. Use at your own risk.