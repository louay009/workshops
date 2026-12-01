import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from collections import defaultdict
from datetime import datetime


# Store visited links to avoid revisiting
visited_links = set()
sitemap_tree = defaultdict(list)

# File handles for real-time writing
ascii_file = None
markdown_file = None

def initialize_files(base_url, keyword_filter=None):
    """Initialize output files and write headers"""
    global ascii_file, markdown_file
    
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    base_domain = urlparse(base_url).netloc
    
    # Generate filenames
    if keyword_filter:
        ascii_filename = f"sitemap_{base_domain}_{keyword_filter}_{timestamp}.txt"
        markdown_filename = f"sitemap_{base_domain}_{keyword_filter}_{timestamp}.md"
    else:
        ascii_filename = f"sitemap_{base_domain}_{timestamp}.txt"
        markdown_filename = f"sitemap_{base_domain}_{timestamp}.md"
    
    # Open files for writing
    ascii_file = open(ascii_filename, "w", encoding='utf-8')
    markdown_file = open(markdown_filename, "w", encoding='utf-8')
    
    # Write headers
    ascii_file.write(f"Sitemap for: {base_url}\n")
    ascii_file.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    if keyword_filter:
        ascii_file.write(f"Keyword filter: {keyword_filter}\n")
    ascii_file.write("="*50 + "\n\n")
    ascii_file.flush()
    
    markdown_file.write(f"# Website Sitemap\n\n")
    markdown_file.write(f"**Base URL:** {base_url}  \n")
    markdown_file.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n")
    if keyword_filter:
        markdown_file.write(f"**Keyword Filter:** {keyword_filter}  \n")
    markdown_file.write(f"\n## Site Structure\n\n")
    markdown_file.flush()
    
    return ascii_filename, markdown_filename

def write_url_to_files(url, level=0):
    """Write URL to both files immediately"""
    global ascii_file, markdown_file
    
    # ASCII format
    ascii_indent = "  " * level
    ascii_file.write(f"{ascii_indent}|-- {url}\n")
    ascii_file.flush()
    
    # Markdown format
    url_parts = urlparse(url)
    if url_parts.path and url_parts.path != '/':
        page_name = url_parts.path.split('/')[-1] or url_parts.path.split('/')[-2]
    else:
        page_name = url_parts.netloc
    
    page_name = page_name.replace('-', ' ').replace('_', ' ').title()
    if not page_name:
        page_name = "Home"
    
    markdown_indent = "  " * level
    markdown_file.write(f"{markdown_indent}- [[{page_name}]]({url})\n")
    markdown_file.flush()

def crawl(url, base_url, depth, level=0, keyword_filter=None, width_limit=None):
    """
    Crawl a website and build a sitemap tree with real-time writing
    
    Args:
        url: Current URL to crawl
        base_url: Base URL of the website
        depth: Maximum depth to crawl
        level: Current depth level (for indentation)
        keyword_filter: Optional keyword that must be present in URLs
        width_limit: Maximum number of links to follow per page
    """
    if depth == 0 or url in visited_links:
        return
    
    # Check if keyword filter is specified and URL contains the keyword
    if keyword_filter and keyword_filter.lower() not in url.lower():
        print(f"Skipping {url} - doesn't contain keyword '{keyword_filter}'")
        return
    
    try:
        print(f"{'  ' * level}Crawling: {url}")
        
        # Write URL immediately when we start processing it
        write_url_to_files(url, level)
        
        response = requests.get(url, cookies={'sessionid': 'o47941z7z59dsf3t7m7n71gu3td7lzmq'}, timeout=10)
        visited_links.add(url)
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        found_links = []
        
        # Collect all valid links first
        for link_tag in soup.find_all("a", href=True):
            link = link_tag['href']
            full_link = urljoin(base_url, link)
            
            # Check if link is from same domain and not already visited
            if (urlparse(full_link).netloc == urlparse(base_url).netloc and 
                full_link not in visited_links and
                full_link not in [item[0] for item in found_links]):  # Avoid duplicates
                
                # If keyword filter is set, check if the link contains the keyword
                if keyword_filter is None or keyword_filter.lower() in full_link.lower():
                    found_links.append((full_link, link_tag.get_text(strip=True)[:50]))  # Store link and text
                else:
                    print(f"{'  ' * (level+1)}Filtered out: {full_link} (no keyword '{keyword_filter}')")
        
        # Apply width limit if specified
        if width_limit and len(found_links) > width_limit:
            print(f"{'  ' * (level+1)}Limiting to {width_limit} links out of {len(found_links)} found")
            found_links = found_links[:width_limit]
        
        print(f"{'  ' * (level+1)}Found {len(found_links)} valid links to process")
        
        # Store in tree structure and recursively crawl
        for full_link, link_text in found_links:
            sitemap_tree[url].append(full_link)
            print(f"{'  ' * (level+1)}→ {full_link}")
            
            # Recursively crawl the child link
            crawl(full_link, base_url, depth - 1, level + 1, keyword_filter, width_limit)
                    
    except requests.RequestException as e:
        error_msg = f"Failed to fetch {url}: {e}"
        print(f"{'  ' * level}{error_msg}")
        
        # Write error to files
        ascii_file.write(f"{'  ' * level}    [ERROR: {error_msg}]\n")
        ascii_file.flush()
        markdown_file.write(f"{'  ' * level}  *Error: {error_msg}*\n")
        markdown_file.flush()
    
    except KeyboardInterrupt:
        print(f"\n{'='*50}")
        print("CRAWLING INTERRUPTED BY USER")
        print(f"Processed {len(visited_links)} URLs before interruption")
        print(f"{'='*50}")
        finalize_files()
        raise

def finalize_files():
    """Add summary and close files"""
    global ascii_file, markdown_file
    
    if ascii_file:
        ascii_file.write(f"\n{'='*50}\n")
        ascii_file.write(f"Total URLs crawled: {len(visited_links)}\n")
        ascii_file.write(f"Crawl completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        ascii_file.close()
    
    if markdown_file:
        markdown_file.write(f"\n## Summary\n\n")
        markdown_file.write(f"- **Total URLs crawled:** {len(visited_links)}\n")
        markdown_file.write(f"- **Crawl completed:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        markdown_file.write(f"## All Discovered URLs\n\n")
        for i, url in enumerate(sorted(visited_links), 1):
            url_parts = urlparse(url)
            if url_parts.path and url_parts.path != '/':
                page_name = url_parts.path.split('/')[-1] or url_parts.path.split('/')[-2]
            else:
                page_name = "Home"
            page_name = page_name.replace('-', ' ').replace('_', ' ').title()
            markdown_file.write(f"{i}. [{page_name}]({url})\n")
        markdown_file.close()

# Main execution
if __name__ == "__main__":
    try:
        # Configuration
        base_url = "https://estin.dz"
        
        print("Web Crawler Configuration")
        print("-" * 30)
        
        keyword_filter = input("Enter keyword to filter URLs (or press Enter for no filter): ").strip()
        if not keyword_filter:
            keyword_filter = None
        
        depth = int(input("Enter crawling depth (default 3): ") or "3")
        
        width_input = input("Enter width limit (max links per page, or press Enter for no limit): ").strip()
        width_limit = int(width_input) if width_input else None
        
        print(f"\nStarting crawl of: {base_url}")
        if keyword_filter:
            print(f"Filtering URLs containing: '{keyword_filter}'")
        print(f"Maximum depth: {depth}")
        if width_limit:
            print(f"Width limit: {width_limit} links per page")
        print(f"Press Ctrl+C to stop crawling at any time")
        print("-" * 50)
        
        # Initialize files
        ascii_filename, markdown_filename = initialize_files(base_url, keyword_filter)
        print(f"Writing results to:")
        print(f"- ASCII: {ascii_filename}")
        print(f"- Markdown: {markdown_filename}")
        print("-" * 50)
        
        # Start crawling
        crawl(base_url, base_url, depth=depth, keyword_filter=keyword_filter, width_limit=width_limit)
        
        # Finalize files
        finalize_files()
        
        print(f"\nCrawling complete! Found {len(visited_links)} URLs.")
        if keyword_filter:
            print(f"All URLs contained the keyword: '{keyword_filter}'")
            
    except KeyboardInterrupt:
        print(f"\nCrawling stopped by user.")
        print(f"Results saved up to interruption point.")
    except Exception as e:
        print(f"An error occurred: {e}")
        if ascii_file:
            ascii_file.close()
        if markdown_file:
            markdown_file.close()