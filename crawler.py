import requests
from bs4 import BeautifulSoup
from collections import deque
import argparse
from urllib.parse import urlparse, urljoin, urldefrag
import time
from datetime import timedelta, datetime
import os
import graphviz
from urllib.parse import unquote
import xml.etree.ElementTree as ET

def normalize_url(url, preserve_trailing_slash=False):
    """Normalize the URL to prevent duplicate crawling."""
    # Remove URL fragment
    url = urldefrag(url)[0]
    
    # Check if this is a file with extension or a directory path
    parsed = urlparse(url)
    path = parsed.path
    
    # Define common file extensions
    file_extensions = {
        # Web files
        '.html', '.htm', '.php', '.asp', '.aspx', '.jsp', '.js', '.css', '.xml', '.json',
        # Images
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.ico', '.webp', '.tiff', '.tif',
        # Documents
        '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.txt', '.rtf',
        # Archives
        '.zip', '.rar', '.7z', '.tar', '.gz', '.bz2',
        # Media
        '.mp4', '.mp3', '.wav', '.avi', '.mov', '.wmv', '.flv', '.webm',
        # Other
        '.exe', '.dmg', '.iso', '.deb', '.rpm'
    }
    
    # Check if the path ends with a file extension
    is_file = any(path.lower().endswith(ext) for ext in file_extensions)
    
    # Remove trailing slash only if:
    # 1. preserve_trailing_slash is False, OR
    # 2. preserve_trailing_slash is True but this is a file (not a directory)
    if (not preserve_trailing_slash) or (preserve_trailing_slash and is_file):
        if url.endswith('/'):
            url = url[:-1]
    
    # Convert to lowercase
    url = url.lower()
    return url

def is_excluded_file(url):
    """Check if the URL points to an excluded file type."""
    excluded_extensions = {
        # Images
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.ico', '.webp',
        # Documents
        '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
        # Archives
        '.zip', '.rar', '.7z', '.tar', '.gz',
        # Media
        '.mp4', '.mp3', '.wav', '.avi', '.mov', '.wmv',
        # Other
        '.exe', '.dmg', '.iso'
    }
    
    parsed = urlparse(url)
    return any(parsed.path.lower().endswith(ext) for ext in excluded_extensions)

def get_path_segments(url):
    """Extract path segments from URL for visualization."""
    parsed = urlparse(url)
    path = parsed.path.strip('/')
    if not path:
        return [parsed.netloc]
    return [parsed.netloc] + path.split('/')

def get_sitemap_urls(base_url):
    """
    Fetch and extract URLs from sitemap.xml or sitemap_index.xml.
    Returns a tuple: (list of URLs, count) or ([], 0) if no sitemap is found.
    """
    parsed_base = urlparse(base_url)
    base_domain = f"{parsed_base.scheme}://{parsed_base.netloc}"
    
    # Common sitemap locations
    sitemap_urls = [
        f"{base_domain}/sitemap.xml",
        f"{base_domain}/sitemap_index.xml",
        f"{base_domain}/sitemap-index.xml"
    ]
    
    sitemap_url = None
    for url in sitemap_urls:
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                # Check if it's actually XML
                if 'xml' in response.headers.get('content-type', '').lower() or response.text.strip().startswith('<?xml'):
                    sitemap_url = url
                    break
        except Exception:
            continue
    
    if not sitemap_url:
        return [], 0
    
    try:
        response = requests.get(sitemap_url, timeout=10)
        if response.status_code != 200:
            return [], 0
        
        root = ET.fromstring(response.content)
        
        # Extract namespace if present
        def get_namespace(tag):
            if '}' in tag:
                return tag.split('}')[0].strip('{')
            return None
        
        namespace_uri = get_namespace(root.tag)
        namespace = {'ns': namespace_uri} if namespace_uri else {}
        
        all_urls = []
        
        # Check if it's a sitemap index (contains sitemap references)
        if root.tag.endswith('sitemapindex') or 'sitemapindex' in root.tag.lower():
            # It's a sitemap index, get URLs from all referenced sitemaps
            sitemap_elements = root.findall('.//ns:sitemap', namespace) if namespace else root.findall('.//sitemap')
            
            for sitemap in sitemap_elements:
                loc = sitemap.find('ns:loc', namespace) if namespace else sitemap.find('loc')
                if loc is not None and loc.text:
                    # Recursively get URLs from this sitemap
                    try:
                        sub_response = requests.get(loc.text, timeout=10)
                        if sub_response.status_code == 200:
                            sub_root = ET.fromstring(sub_response.content)
                            sub_namespace_uri = get_namespace(sub_root.tag)
                            sub_namespace = {'ns': sub_namespace_uri} if sub_namespace_uri else {}
                            url_elements = sub_root.findall('.//ns:url', sub_namespace) if sub_namespace else sub_root.findall('.//url')
                            
                            for url_elem in url_elements:
                                url_loc = url_elem.find('ns:loc', sub_namespace) if sub_namespace else url_elem.find('loc')
                                if url_loc is not None and url_loc.text:
                                    all_urls.append(url_loc.text)
                    except Exception:
                        continue
        else:
            # Regular sitemap, get URLs directly
            url_elements = root.findall('.//ns:url', namespace) if namespace else root.findall('.//url')
            for url_elem in url_elements:
                loc = url_elem.find('ns:loc', namespace) if namespace else url_elem.find('loc')
                if loc is not None and loc.text:
                    all_urls.append(loc.text)
        
        return all_urls, len(all_urls)
    except Exception as e:
        return [], 0

def count_sitemap_urls(base_url):
    """
    Fetch and count URLs from sitemap.xml or sitemap_index.xml.
    Returns the count of URLs found in the sitemap(s), or 0 if no sitemap is found.
    """
    _, count = get_sitemap_urls(base_url)
    return count

def create_url_tree(successful_urls, failed_urls, output_file, sitemap_count=0):
    """Create and save a tree visualization of URL structure."""
    # Create a new directed graph
    dot = graphviz.Digraph(comment='URL Tree Structure')
    dot.attr(rankdir='LR')  # Left to right layout
    
    # Add sitemap count as a graph label at the top
    if sitemap_count > 0:
        dot.attr(label=f'URLs in sitemap: {sitemap_count}', 
                labelloc='t', 
                labeljust='l',
                fontname='Arial',
                fontsize='14',
                fontcolor='black')
    
    # Set default graph attributes for successful URLs
    dot.attr('node', shape='box', 
             style='rounded,filled', 
             fillcolor='lightblue',
             fontname='Arial',
             margin='0.2')
    dot.attr('edge', color='gray50', 
             fontname='Arial',
             fontsize='10')
    
    # Track unique nodes to avoid duplicates
    nodes = set()
    
    # Process successful URLs (blue boxes)
    for url in successful_urls:
        segments = get_path_segments(url)
        
        # Process each segment of the URL path
        for i in range(len(segments)):
            # Create node ID and label
            current_path = '/'.join(segments[:i+1])
            current_label = segments[i]
            
            # Add node if it doesn't exist
            if current_path not in nodes:
                # Truncate very long labels
                display_label = current_label if len(current_label) < 30 else current_label[:27] + "..."
                dot.node(current_path, display_label, fillcolor='lightblue', fontcolor='black')
                nodes.add(current_path)
            
            # Add edge from parent to current node
            if i > 0:
                parent_path = '/'.join(segments[:i])
                dot.edge(parent_path, current_path)
    
    # Process failed URLs (red boxes with white text)
    for status_code, urls in failed_urls.items():
        for url in urls:
            segments = get_path_segments(url)
            
            # Process each segment of the URL path
            for i in range(len(segments)):
                # Create node ID and label
                current_path = '/'.join(segments[:i+1])
                current_label = segments[i]
                
                # Add node if it doesn't exist
                if current_path not in nodes:
                    # Truncate very long labels
                    display_label = current_label if len(current_label) < 30 else current_label[:27] + "..."
                    dot.node(current_path, display_label, fillcolor='red', fontcolor='white')
                    nodes.add(current_path)
                
                # Add edge from parent to current node
                if i > 0:
                    parent_path = '/'.join(segments[:i])
                    dot.edge(parent_path, current_path)
    
    # Save the tree diagram
    tree_file = output_file.replace('.txt', '_tree')
    try:
        # Try to generate PDF first (better quality)
        dot.render(tree_file, format='pdf', cleanup=True)
        print(f"URL tree visualization has been saved to {tree_file}.pdf")
    except Exception as e:
        # Fallback to PNG if PDF generation fails
        try:
            dot.render(tree_file, format='png', cleanup=True)
            print(f"URL tree visualization has been saved to {tree_file}.png")
        except Exception as e:
            print(f"Error generating tree visualization: {str(e)}")

def crawl_website(start_url, domain, preserve_trailing_slash=False, timeout=10, seed_urls=None):
    visited = set()
    # Start with the initial URL and any seed URLs from sitemap
    initial_urls = [normalize_url(start_url, preserve_trailing_slash)]
    if seed_urls:
        # Add seed URLs, normalizing them
        for seed_url in seed_urls:
            normalized = normalize_url(seed_url, preserve_trailing_slash)
            if domain.lower() in normalized.lower() and normalized not in initial_urls:
                initial_urls.append(normalized)
    to_visit = deque(initial_urls)
    start_time = time.time()
    pages_crawled = 0
    
    # Track URLs by status code
    successful_urls = []  # 200 status
    failed_urls = {}      # non-200 status codes

    print("\nStarting crawl...\n")
    
    while to_visit:
        url = to_visit.pop()  # LIFO for DFS; use popleft() for BFS
        
        if url in visited:
            continue
            
        # Calculate and display progress
        elapsed_time = time.time() - start_time
        elapsed_str = str(timedelta(seconds=int(elapsed_time)))
        print(f"\rPages crawled: {pages_crawled} | Queue size: {len(to_visit)} | Time elapsed: {elapsed_str}", end="")
        print(f"\nCrawling: {url}")
        
        visited.add(url)
        pages_crawled += 1

        try:
            response = requests.get(url, timeout=timeout)
            if response.status_code != 200:
                print(f"\nSkipping {url} - Status code: {response.status_code}")
                # Track failed URLs by status code
                if response.status_code not in failed_urls:
                    failed_urls[response.status_code] = []
                failed_urls[response.status_code].append(url)
                continue

            # Track successful URLs
            successful_urls.append(url)
            soup = BeautifulSoup(response.text, "html.parser")

            # Extract all <a> tags
            new_links = 0
            for link in soup.find_all("a", href=True):
                href = link["href"].strip()

                # Filter out mailto and javascript links
                if href.startswith("mailto:") or "javascript:" in href.lower():
                    continue

                # Convert relative paths to absolute URLs
                if href.startswith("/"):
                    href = f"https://{domain}{href}"
                elif not href.startswith(('http://', 'https://')):
                    href = urljoin(url, href)

                # Normalize the URL
                href = normalize_url(href, preserve_trailing_slash)

                # Skip excluded file types
                if is_excluded_file(href):
                    continue

                # Only follow links within the same domain
                if domain.lower() in href and href not in visited and href not in to_visit:
                    to_visit.append(href)
                    new_links += 1
            
            print(f"Found {new_links} new links")

        except Exception as e:
            print(f"\nError crawling {url}: {str(e)}")
            # Track URLs that caused exceptions as "Error"
            if "Error" not in failed_urls:
                failed_urls["Error"] = []
            failed_urls["Error"].append(url)
            continue

    total_time = time.time() - start_time
    print(f"\n\nCrawl completed!")
    print(f"Total pages crawled: {pages_crawled}")
    print(f"Total time: {str(timedelta(seconds=int(total_time)))}")
    
    # Print breakdown
    print(f"\nBreakdown:")
    print(f"  ✅ Successful pages (200): {len(successful_urls)}")
    total_failed = sum(len(urls) for urls in failed_urls.values())
    print(f"  ❌ Failed pages (non-200): {total_failed}")
    
    if failed_urls:
        print(f"  Failed pages by status code:")
        for status_code, urls in sorted(failed_urls.items()):
            print(f"    {status_code}: {len(urls)} pages")
    
    return successful_urls, failed_urls

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Web crawler that visits and saves all URLs within a domain.')
    parser.add_argument('url', help='The starting URL to crawl (e.g., https://example.com)')
    parser.add_argument('--output', '-o', default='crawled_urls.txt',
                       help='Output file name (default: crawled_urls.txt)')
    parser.add_argument('--trailing-slash', action='store_true',
                       help='Preserve trailing slashes in output URLs')
    parser.add_argument('--timeout', type=int, default=10,
                       help='Request timeout in seconds (default: 10)')
    
    args = parser.parse_args()
    
    # Extract domain from the URL
    parsed_url = urlparse(args.url)
    domain = parsed_url.netloc
    
    print(f"Starting crawl at: {args.url}")
    print(f"Domain: {domain}")
    if args.trailing_slash:
        print("Trailing slashes will be preserved in output URLs")
    
    # Check for sitemap and get URLs
    print("\nChecking for sitemap...")
    sitemap_urls, sitemap_count = get_sitemap_urls(args.url)
    if sitemap_count > 0:
        print(f"Found sitemap with {sitemap_count} URLs")
        # Use sitemap URLs as seed URLs to help with JavaScript SPAs that don't have links in HTML
        print(f"Using sitemap URLs as seed URLs for crawling")
        seed_urls = sitemap_urls
    else:
        print("No sitemap found")
        seed_urls = None
    
    successful_links, failed_links = crawl_website(args.url, domain, args.trailing_slash, args.timeout, seed_urls)
    
    # Generate timestamp-based filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename_base, filename_ext = os.path.splitext(args.output)
    output_file = f"{filename_base}_{timestamp}{filename_ext}"
    
    # Write results to a file
    with open(output_file, "w", encoding="utf-8") as f:
        # Write sitemap count at the top if available
        if sitemap_count > 0:
            f.write(f"URLs in sitemap: {sitemap_count}\n\n")
        
        # Write successful URLs first
        f.write("=== SUCCESSFUL PAGES (200) ===\n")
        for link in sorted(successful_links):
            f.write(link + "\n")
        
        # Write failed URLs by status code
        if failed_links:
            f.write("\n=== FAILED PAGES (NON-200) ===\n")
            for status_code in sorted(failed_links.keys()):
                f.write(f"\n--- Status {status_code} ---\n")
                for link in sorted(failed_links[status_code]):
                    f.write(link + "\n")
    
    print(f"Completed. Found {len(successful_links)} successful URLs.")
    if sitemap_count > 0:
        print(f"URLs in sitemap: {sitemap_count}")
    print(f"Results have been written to {output_file}")
    
    # Generate and save the URL tree visualization
    create_url_tree(successful_links, failed_links, output_file, sitemap_count)
