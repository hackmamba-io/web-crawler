# Web Crawler with URL Tree Visualization

A Python web crawler that crawls websites and generates a hierarchical tree visualization of the URL structure. The crawler saves both the list of crawled URLs and a tree diagram showing the site's structure.

## Quick Start (If Already Installed)

If you already have Python, pip, and Graphviz installed, you can start using the crawler immediately:

1. Activate the virtual environment:

```bash
source venv/bin/activate
```

2. Run the crawler with any website URL:

```bash
python3 crawler.py https://example.com
```

Or with a custom output filename:

```bash
python3 crawler.py https://example.com --output my_crawl.txt
```

The crawler will generate two files in your current directory:

- A text file with all crawled URLs (e.g., `crawled_urls_20240404_143022.txt`)
- A tree visualization of the site structure (e.g., `crawled_urls_20240404_143022_tree.pdf`)

## Features

- Crawls websites within a specified domain
- Excludes media files and documents (images, PDFs, etc.)
- Generates timestamped output files
- Creates a hierarchical tree visualization of the URL structure
- Shows crawling progress in real-time
- Handles relative and absolute URLs
- Prevents duplicate crawling

## Prerequisites

- Python 3.6 or higher
- pip (Python package installer)
- Graphviz (for tree visualization)

## Installation

1. Clone or download this repository:

```bash
git clone <repository-url>
cd web_crawler
```

2. Create and activate a virtual environment:

```bash
# On macOS/Linux
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
.\venv\Scripts\activate
```

3. Install required Python packages:

```bash
pip install -r requirements.txt
```

4. Install Graphviz (required for tree visualization):

On macOS:

```bash
brew install graphviz
```

On Ubuntu/Debian:

```bash
sudo apt-get install graphviz
```

On Windows:

- Download and install from [Graphviz website](https://graphviz.org/download/)

## Usage

Basic usage:

```bash
python crawler.py https://example.com
```

With custom output filename:

```bash
python crawler.py https://example.com --output my_crawl.txt
```

### Output Files

For each crawl, the script generates two files with matching timestamps:

1. URL List File:

   - Format: `crawled_urls_YYYYMMDD_HHMMSS.txt`
   - Contains all crawled URLs, one per line
   - Example: `crawled_urls_20240404_143022.txt`

2. Tree Visualization:
   - Format: `crawled_urls_YYYYMMDD_HHMMSS_tree.pdf` (or .png)
   - Shows the hierarchical structure of the crawled URLs
   - Example: `crawled_urls_20240404_143022_tree.pdf`

## Example

```bash
# Activate virtual environment (if not already activated)
source venv/bin/activate

# Run the crawler
python crawler.py https://support.loqate.com/
```

## Notes

- The crawler respects robots.txt and follows standard web crawling practices
- Large websites may take significant time to crawl
- The tree visualization works best with hierarchical website structures
- PDF output is preferred for better quality, but PNG is used as a fallback

## Troubleshooting

1. If you get a "command not found: python" error:

   - Make sure you're in the virtual environment
   - Try using `python3` instead of `python`

2. If tree visualization fails:

   - Verify Graphviz is installed correctly
   - Check if the output directory is writable
   - Try running with a smaller website first

3. If crawling is too slow:
   - The crawler uses a depth-first search approach
   - Consider adding a delay between requests for large sites
   - You can modify the timeout value in the code if needed

## Markdown File Counter

The repository also includes `count_mdx.py`, a utility script for counting Markdown files (both `.md` and `.mdx`) in a directory and its subdirectories.

### What is count_mdx.py?

`count_mdx.py` is a command-line utility that recursively searches through a specified directory to find and count all files with the `.md` and `.mdx` extensions. These files are commonly used in modern web development frameworks like Next.js and Gatsby for content management, as well as in documentation projects and static site generators.

### Features

- Recursively searches directories and subdirectories
- Counts all files with `.md` and `.mdx` extensions (case-insensitive)
- Option to list all found Markdown files with their full paths
- Simple command-line interface with argument parsing

### Usage

Basic usage (count only):

```bash
python count_mdx.py /path/to/directory
```

Count and list all Markdown files:

```bash
python count_mdx.py /path/to/directory --list
```

Or using the short flag:

```bash
python count_mdx.py /path/to/directory -l
```

### Examples

```bash
# Count Markdown files in current directory
python count_mdx.py .

# Count and list Markdown files in a project directory
python count_mdx.py /Users/username/projects/my-blog --list

# Count Markdown files in a specific folder
python count_mdx.py ./content/blog
```

### Output

The script provides:

1. **Summary**: Total count of Markdown files found
2. **File List** (with `--list` flag): Complete list of all Markdown files with their full paths, sorted alphabetically

Example output:

```
Found 15 Markdown files in /path/to/directory

Markdown files found:
- /path/to/directory/blog/post-1.md
- /path/to/directory/blog/post-2.mdx
- /path/to/directory/docs/getting-started.md
- /path/to/directory/docs/installation.mdx
```

### Use Cases

- **Content Audits**: Quickly assess the size of Markdown-based content repositories
- **Migration Planning**: Count Markdown files before migrating between frameworks
- **Project Analysis**: Understand the scope of content in documentation or blog projects
- **Quality Assurance**: Verify that all expected Markdown files are present in a build

### Requirements

- Python 3.6 or higher
- No additional dependencies (uses only standard library modules: `os` and `argparse`)
