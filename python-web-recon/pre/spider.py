import requests
from bs4 import BeautifulSoup 

proxies = {
    "http": "http://127.0.0.1:8080",
    "https": "http://127.0.0.1:8080",
}

def getPage(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')
    tag = soup.find_all('a')
    for link in tag:
        print(link.get('href'))



getPage("https://estin.dz")