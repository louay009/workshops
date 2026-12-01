import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from collections import defaultdict
import time

class SiteTreeCrawler:
    def __init__(self, start_url, max_depth=3, delay=0):
        self.start_url = start_url
        self.max_depth = max_depth
        self.delay = delay  # Avoid rate-limiting
        self.domain = urlparse(start_url).netloc
        self.visited = set()
        self.tree = defaultdict(dict)  # Hierarchical tree

    def is_valid_url(self, url):
        """Check if URL is within scope and not a special link (e.g., mailto:)."""
        parsed = urlparse(url)
        return (
            parsed.netloc == self.domain
            and parsed.scheme in ("http", "https")
            and not parsed.path.startswith(("javascript:", "#", "mailto:"))
        )

    def get_links(self, url):
        """Extract all valid links from a page."""
        try:
            time.sleep(self.delay)  # Be polite
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            links = set()
            for link in soup.find_all("a", href=True):
                full_url = urljoin(url, link["href"])
                if self.is_valid_url(full_url):
                    links.add(full_url)
            return links
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return set()

    def build_tree(self, url, depth=0, parent_node=None):
        """Recursively build the hierarchical tree."""
        if depth > self.max_depth or url in self.visited:
            return
        self.visited.add(url)
        print(f"Processing: {url}")

        # Get links and organize by path segments
        links = self.get_links(url)
        path_segments = [p for p in urlparse(url).path.split("/") if p]
        current_node = self.tree if parent_node is None else parent_node

        # Traverse/Create nodes based on path segments
        for segment in path_segments:
            if segment not in current_node:
                current_node[segment] = {}
            current_node = current_node[segment]

        # Recursively process links
        for link in links:
            self.build_tree(link, depth + 1, current_node)

    def print_tree(self, node=None, indent=0):
        """Pretty-print the tree structure."""
        node = self.tree if node is None else node
        for key, value in node.items():
            print("  " * indent + f"├── {key}")
            self.print_tree(value, indent + 1)

    def run(self):
        """Start crawling and print results."""
        self.build_tree(self.start_url)
        print("\nHierarchical Sitemap Tree:")
        self.print_tree()
    def export_markdown(self, node=None, indent=0, file=None):
        """Export tree to a Markdown file (Obsidian-friendly)."""
        node = self.tree if node is None else node
        for key, value in node.items():
            file.write("  " * indent + f"- [[{key}]]\n")
            self.export_markdown(value, indent + 1, file)
# Usage
crawler = SiteTreeCrawler("https://quotes.toscrape.com/", max_depth=2)
crawler.run()


# Usage
with open("sitemap.md", "w") as f:
    f.write("# Website Sitemap\n\n")
    crawler.export_markdown(file=f)