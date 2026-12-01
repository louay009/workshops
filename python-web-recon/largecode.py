#!/usr/bin/env python3
"""
Directory-Based Web Crawler for Obsidian
Organizes URLs by directory structure, groups similar endpoints with parameters
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs
import os
import re
from datetime import datetime
from collections import defaultdict
import time

class DirectoryNode:
    def __init__(self, path, parent=None):
        self.path = path  # e.g., "/", "/admin/", "/post/"
        self.parent = parent
        self.children = {}  # path -> DirectoryNode
        self.endpoints = []  # List of actual URLs found in this directory
        self.parameters = set()  # All unique parameters found
        self.methods = set()  # HTTP methods (GET, POST, etc.)
        self.depth = 0 if parent is None else parent.depth + 1
        
        # Directory info
        self.title = self._generate_title()
        self.filename = self._get_safe_filename()
        
        # Cross-references
        self.linked_directories = set()  # Other directories this links to
        self.backlinks = set()  # Directories that link here
    
    def _generate_title(self):
        """Generate readable title for directory"""
        if self.path == "/":
            return "Root Directory"
        
        # Remove trailing slash and capitalize
        clean_path = self.path.strip('/')
        if '/' in clean_path:
            return clean_path.split('/')[-1].replace('_', ' ').replace('-', ' ').title()
        return clean_path.replace('_', ' ').replace('-', ' ').title()
    
    def _get_safe_filename(self):
        """Generate safe filename for Obsidian"""
        if self.path == "/":
            return "00_ROOT"
        
        # Convert path to safe filename
        safe_name = re.sub(r'[^\w\-_/]', '_', self.path)
        safe_name = safe_name.strip('/').replace('/', '_')
        
        return safe_name if safe_name else "index"
    
    def add_child(self, path):
        """Add or get child directory"""
        if path not in self.children:
            self.children[path] = DirectoryNode(path, self)
        return self.children[path]
    
    def add_endpoint(self, url, method="GET", params=None):
        """Add an endpoint to this directory"""
        endpoint_data = {
            'url': url,
            'method': method,
            'parameters': params or {},
            'discovered_at': datetime.now().isoformat()
        }
        
        self.endpoints.append(endpoint_data)
        self.methods.add(method)
        
        # Add parameters to directory's parameter set
        if params:
            self.parameters.update(params.keys())
    
    def add_link(self, target_directory):
        """Add link to another directory"""
        self.linked_directories.add(target_directory)
        target_directory.backlinks.add(self)
    
    def get_full_path(self):
        """Get full path from root"""
        path_parts = []
        current = self
        while current and current.path != "/":
            path_parts.append(current.path.strip('/'))
            current = current.parent
        return "/" + "/".join(reversed(path_parts)) if path_parts else "/"

class DirectoryWebCrawler:
    def __init__(self, base_url, output_dir="directory_sitemap", max_depth=3, delay=1):
        self.base_url = base_url.rstrip('/')
        self.domain = urlparse(base_url).netloc
        self.output_dir = output_dir
        self.max_depth = max_depth
        self.delay = delay
        
        # Directory tree
        self.root = DirectoryNode("/")
        self.all_directories = {"/": self.root}  # path -> DirectoryNode
        self.visited_urls = set()
        self.discovered_urls = set()
        
        # Request session
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
        })
        
        os.makedirs(self.output_dir, exist_ok=True)
    
    def normalize_path(self, url):
        """Extract and normalize directory path from URL"""
        parsed = urlparse(url)
        path = parsed.path
        
        # If it's a file (has extension), get directory
        if '.' in path.split('/')[-1] and not path.endswith('/'):
            path = '/'.join(path.split('/')[:-1]) + '/'
        
        # Ensure it ends with / for directories
        if not path.endswith('/') and path != '/':
            path += '/'
        
        # Clean up double slashes
        path = re.sub(r'/+', '/', path)
        
        return path if path else '/'
    
    def get_or_create_directory(self, url):
        """Get or create directory node for URL"""
        dir_path = self.normalize_path(url)
        
        if dir_path in self.all_directories:
            return self.all_directories[dir_path]
        
        # Create directory hierarchy
        path_parts = [p for p in dir_path.split('/') if p]
        current_path = "/"
        current_node = self.root
        
        for part in path_parts:
            current_path = current_path.rstrip('/') + '/' + part + '/'
            current_path = re.sub(r'/+', '/', current_path)  # Clean double slashes
            
            if current_path not in self.all_directories:
                new_node = current_node.add_child(current_path)
                self.all_directories[current_path] = new_node
            
            current_node = self.all_directories[current_path]
        
        return current_node
    
    def extract_parameters(self, url):
        """Extract parameters from URL"""
        parsed = urlparse(url)
        params = {}
        
        if parsed.query:
            params = dict(parse_qs(parsed.query, keep_blank_values=True))
            # Flatten single-item lists
            for key, value in params.items():
                if isinstance(value, list) and len(value) == 1:
                    params[key] = value[0]
        
        return params
    
    def extract_links(self, soup, current_url):
        """Extract all valid links from page"""
        links = set()
        
        # Standard links
        for link_tag in soup.find_all('a', href=True):
            href = link_tag['href']
            full_url = urljoin(current_url, href)
            full_url = full_url.split('#')[0]  # Remove fragments
            
            if self.is_valid_url(full_url):
                links.add(full_url)
        
        # Form actions
        for form in soup.find_all('form'):
            action = form.get('action', '')
            if action:
                full_url = urljoin(current_url, action)
                full_url = full_url.split('#')[0]
                
                if self.is_valid_url(full_url):
                    links.add(full_url)
        
        return links
    
    def is_valid_url(self, url):
        """Check if URL should be crawled"""
        parsed = urlparse(url)
        
        if parsed.netloc != self.domain:
            return False
        
        # Skip certain file types
        skip_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.pdf', '.zip', 
                          '.exe', '.doc', '.docx', '.css', '.js', '.ico', '.svg']
        if any(url.lower().endswith(ext) for ext in skip_extensions):
            return False
        
        return True
    
    def crawl_url(self, url, depth=0):
        """Crawl a single URL and organize by directory"""
        if depth > self.max_depth or url in self.visited_urls:
            return
        
        print(f"{'  ' * depth}[D{depth}] Crawling: {url}")
        self.visited_urls.add(url)
        
        try:
            response = self.session.get(url, timeout=10)
            
            # Get directory for this URL
            directory = self.get_or_create_directory(url)
            
            # Extract parameters
            params = self.extract_parameters(url)
            
            # Add endpoint to directory
            directory.add_endpoint(url, "GET", params)
            
            if response.status_code != 200:
                return
            
            # Parse content
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract all links
            links = self.extract_links(soup, url)
            
            # Process forms for POST endpoints
            for form in soup.find_all('form'):
                action = form.get('action', url)
                method = form.get('method', 'GET').upper()
                full_action = urljoin(url, action)
                
                if self.is_valid_url(full_action):
                    form_dir = self.get_or_create_directory(full_action)
                    
                    # Extract form parameters
                    form_params = {}
                    for field in form.find_all(['input', 'select', 'textarea']):
                        name = field.get('name')
                        if name:
                            form_params[name] = field.get('value', '')
                    
                    form_dir.add_endpoint(full_action, method, form_params)
            
            # Rate limiting
            time.sleep(self.delay)
            
            # Continue crawling discovered links
            for link in links:
                if link not in self.visited_urls:
                    self.discovered_urls.add(link)
                    self.crawl_url(link, depth + 1)
        
        except Exception as e:
            print(f"{'  ' * depth}Error crawling {url}: {str(e)}")
    
    def build_directory_links(self):
        """Build cross-references between directories"""
        print("\nBuilding directory cross-references...")
        
        for directory in self.all_directories.values():
            for endpoint in directory.endpoints:
                url = endpoint['url']
                
                try:
                    # Re-fetch to get links
                    response = self.session.get(url, timeout=5)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        links = self.extract_links(soup, url)
                        
                        # Link to other directories
                        for link in links:
                            target_dir_path = self.normalize_path(link)
                            if target_dir_path in self.all_directories:
                                target_dir = self.all_directories[target_dir_path]
                                if target_dir != directory:
                                    directory.add_link(target_dir)
                
                except Exception:
                    continue
    
    def generate_tree_visualization(self, node=None, prefix="", is_last=True):
        """Generate ASCII tree of directories"""
        if node is None:
            node = self.root
        
        tree_str = ""
        
        # Current directory
        connector = "└── " if is_last else "├── "
        endpoint_count = len(node.endpoints)
        param_info = f"({len(node.parameters)} params)" if node.parameters else ""
        
        tree_str += f"{prefix}{connector}{node.title} [{endpoint_count} endpoints] {param_info}\n"
        
        # Show sample endpoints if any
        if node.endpoints:
            sample_endpoints = node.endpoints[:3]  # Show first 3
            for i, endpoint in enumerate(sample_endpoints):
                is_last_endpoint = (i == len(sample_endpoints) - 1) and not node.children
                endpoint_prefix = prefix + ("    " if is_last else "│   ")
                endpoint_connector = "└── " if is_last_endpoint else "├── "
                
                parsed = urlparse(endpoint['url'])
                endpoint_display = parsed.path
                if parsed.query:
                    endpoint_display += f"?{parsed.query[:30]}{'...' if len(parsed.query) > 30 else ''}"
                
                tree_str += f"{endpoint_prefix}{endpoint_connector}📄 {endpoint_display}\n"
            
            if len(node.endpoints) > 3:
                more_prefix = prefix + ("    " if is_last else "│   ")
                tree_str += f"{more_prefix}└── ... and {len(node.endpoints) - 3} more\n"
        
        # Children directories
        children = list(node.children.values())
        for i, child in enumerate(children):
            child_prefix = prefix + ("    " if is_last else "│   ")
            child_is_last = (i == len(children) - 1)
            tree_str += self.generate_tree_visualization(child, child_prefix, child_is_last)
        
        return tree_str
    
    def generate_obsidian_note(self, directory):
        """Generate Obsidian note for directory"""
        content = f"""# {directory.title}

**Directory Path:** `{directory.path}`
**Full Path:** `{directory.get_full_path()}`
**Depth:** {directory.depth}
**Endpoints Found:** {len(directory.endpoints)}

## Directory Structure

### Parent Directory
"""
        
        if directory.parent:
            content += f"- [[{directory.parent.filename}|{directory.parent.title}]] (Parent)\n"
        else:
            content += "- *Root Directory*\n"
        
        content += "\n### Subdirectories\n"
        if directory.children:
            for child in directory.children.values():
                content += f"- [[{child.filename}|{child.title}]] `{child.path}` ({len(child.endpoints)} endpoints)\n"
        else:
            content += "- *No subdirectories*\n"
        
        # Endpoints found in this directory
        content += f"\n## Endpoints ({len(directory.endpoints)})\n"
        
        if directory.endpoints:
            # Group by method
            by_method = defaultdict(list)
            for endpoint in directory.endpoints:
                by_method[endpoint['method']].append(endpoint)
            
            for method in sorted(by_method.keys()):
                endpoints = by_method[method]
                content += f"\n### {method} Endpoints ({len(endpoints)})\n"
                
                for endpoint in endpoints[:10]:  # Limit to first 10
                    parsed = urlparse(endpoint['url'])
                    display_url = parsed.path
                    if parsed.query:
                        display_url += f"?{parsed.query}"
                    
                    content += f"- `{display_url}`"
                    
                    if endpoint['parameters']:
                        param_list = [f"{k}={v}" for k, v in list(endpoint['parameters'].items())[:3]]
                        content += f" - Params: {', '.join(param_list)}"
                        if len(endpoint['parameters']) > 3:
                            content += f" (+ {len(endpoint['parameters']) - 3} more)"
                    
                    content += "\n"
                
                if len(endpoints) > 10:
                    content += f"- ... and {len(endpoints) - 10} more {method} endpoints\n"
        
        # Parameter analysis
        if directory.parameters:
            content += f"\n## Parameters Analysis\n"
            content += f"**Unique Parameters Found:** {len(directory.parameters)}\n\n"
            
            # Count parameter frequency
            param_counts = defaultdict(int)
            param_values = defaultdict(set)
            
            for endpoint in directory.endpoints:
                for param, value in endpoint['parameters'].items():
                    param_counts[param] += 1
                    if isinstance(value, str):
                        param_values[param].add(value)
            
            content += "### Parameter Details\n"
            for param in sorted(directory.parameters):
                count = param_counts[param]
                values = param_values[param]
                sample_values = list(values)[:5]  # Show first 5 values
                
                content += f"- **{param}** (used {count} times)"
                if sample_values:
                    content += f" - Sample values: {', '.join(f'`{v}`' for v in sample_values)}"
                    if len(values) > 5:
                        content += f" (+ {len(values) - 5} more)"
                content += "\n"
        
        # Cross-references
        content += "\n## Directory Links\n"
        content += "### Directories This Links To\n"
        if directory.linked_directories:
            for linked_dir in sorted(directory.linked_directories, key=lambda x: x.path):
                content += f"- [[{linked_dir.filename}|{linked_dir.title}]] `{linked_dir.path}`\n"
        else:
            content += "- *No outbound directory links*\n"
        
        content += "\n### Directories That Link Here\n"
        if directory.backlinks:
            for backlink_dir in sorted(directory.backlinks, key=lambda x: x.path):
                content += f"- [[{backlink_dir.filename}|{backlink_dir.title}]] `{backlink_dir.path}`\n"
        else:
            content += "- *No backlinks*\n"
        
        content += f"\n---\n#webmap #directory #{self.domain.replace('.', '_')}\n"
        
        return content
    
    def export_to_obsidian(self):
        """Export directory structure to Obsidian"""
        print(f"\nExporting directory structure to Obsidian...")
        
        # Generate tree visualization
        tree_viz = self.generate_tree_visualization()
        
        # Create overview
        overview_content = f"""# Directory Structure: {self.domain}

**Base URL:** {self.base_url}
**Crawl Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**Total Directories:** {len(self.all_directories)}
**Total Endpoints:** {sum(len(d.endpoints) for d in self.all_directories.values())}

## Directory Tree
```
{tree_viz}
```

## Directory Index
"""
        
        # List all directories by depth
        by_depth = defaultdict(list)
        for directory in self.all_directories.values():
            by_depth[directory.depth].append(directory)
        
        for depth in sorted(by_depth.keys()):
            overview_content += f"\n### Depth {depth}\n"
            for directory in sorted(by_depth[depth], key=lambda x: x.path):
                endpoint_count = len(directory.endpoints)
                param_count = len(directory.parameters)
                overview_content += f"- [[{directory.filename}|{directory.title}]] `{directory.path}` ({endpoint_count} endpoints, {param_count} params)\n"
        
        # Statistics
        total_endpoints = sum(len(d.endpoints) for d in self.all_directories.values())
        total_params = sum(len(d.parameters) for d in self.all_directories.values())
        
        overview_content += f"""
## Statistics
- **Total Directories:** {len(self.all_directories)}
- **Total Endpoints:** {total_endpoints}
- **Unique Parameters:** {total_params}
- **Max Directory Depth:** {max(d.depth for d in self.all_directories.values())}

---
#webmap #directory #overview #{self.domain.replace('.', '_')}
"""
        
        # Write overview
        with open(os.path.join(self.output_dir, "00_DIRECTORY_OVERVIEW.md"), 'w', encoding='utf-8') as f:
            f.write(overview_content)
        
        # Generate individual directory notes
        for directory in self.all_directories.values():
            content = self.generate_obsidian_note(directory)
            filename = f"{directory.filename}.md"
            
            # Handle filename conflicts
            filepath = os.path.join(self.output_dir, filename)
            counter = 1
            while os.path.exists(filepath):
                base_name = directory.filename
                filepath = os.path.join(self.output_dir, f"{base_name}_{counter}.md")
                counter += 1
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
        
        print(f"✅ Generated {len(self.all_directories)} directory notes + overview")
    
    def run(self):
        """Run the directory-based crawler"""
        print(f"🗂️  Starting directory-based crawl of {self.base_url}")
        print(f"Max depth: {self.max_depth}, Delay: {self.delay}s\n")
        
        start_time = time.time()
        
        # Crawl and organize by directories
        self.crawl_url(self.base_url)
        
        # Build cross-references
        self.build_directory_links()
        
        end_time = time.time()
        
        print(f"\n🎯 Crawl completed in {end_time - start_time:.2f} seconds")
        print(f"📊 Directory stats:")
        print(f"   - Total directories: {len(self.all_directories)}")
        print(f"   - Total endpoints: {sum(len(d.endpoints) for d in self.all_directories.values())}")
        print(f"   - Max depth: {max(d.depth for d in self.all_directories.values())}")
        
        # Export to Obsidian
        self.export_to_obsidian()

# Example usage
if __name__ == "__main__":
    TARGET_URL = input("provide your link")  # Replace with your target
    OUTPUT_DIR = "directory_sitemap"
    MAX_DEPTH = 5
    DELAY = 0
    
    crawler = DirectoryWebCrawler(
        base_url=TARGET_URL,
        output_dir=OUTPUT_DIR,
        max_depth=MAX_DEPTH,
        delay=DELAY
    )
    
    try:
        crawler.run()
        print(f"\n✅ Directory sitemap generated in '{OUTPUT_DIR}' directory")
        print("📁 Import this folder into Obsidian to explore the directory structure!")
    except KeyboardInterrupt:
        print("\n⚠️  Crawl interrupted")
        if crawler.all_directories:
            crawler.export_to_obsidian()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")