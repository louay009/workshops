import requests
from bs4 import BeautifulSoup
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

visitedUrl = set()
def formscraper(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')
    form = soup.find_all('form')
    for f in  form:
        inputs = f.find_all('input')
        for i in inputs:
            print(i.get('name'))


def spider(url, keyword,count=4):
    if count == 0:
        return
    try:
        response = requests.get(url, verify=False)
    except:
        print(f"Invalid URL : {url}")
        return
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, 'html.parser')
        tag = soup.find_all('a')
        for link in tag:
            link = link.get('href')
            if link is None:
                continue
            if link not in visitedUrl and keyword in link:
                formscraper(link)
                visitedUrl.add(link)
                if keyword in link:
                    with open('result.md', 'a', encoding='utf-8') as f:
                        level = 4 - count
                        indent = '#' * (level + 1)
                        f.write(f"{indent} {link}\n\n")
                spider(link, keyword, count-1)

url  = "https://estin.dz"
keyword = "//estin"
spider(url, keyword)
