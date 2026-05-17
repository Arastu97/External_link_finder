import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import pandas as pd

# -------- CONFIG --------
DOMAIN = "https://bestestpuns.com/"   # 🔁 replace
SITEMAP_URL = DOMAIN + "/sitemap.xml"

external_links = []

# -------- FUNCTIONS --------
def is_internal(url):
    return urlparse(url).netloc == urlparse(DOMAIN).netloc

def get_sitemap_urls(sitemap_url):
    urls = []
    response = requests.get(sitemap_url)
    soup = BeautifulSoup(response.text, "xml")

    # Check if it's a sitemap index
    sitemap_tags = soup.find_all("sitemap")
    
    if sitemap_tags:
        # Find post sitemap only
        for sitemap in sitemap_tags:
            loc = sitemap.find("loc").text
            
            if "post" in loc.lower():  # 🔑 important filter
                print(f"Found post sitemap: {loc}")
                urls.extend(get_sitemap_urls(loc))
    else:
        # Normal URL list
        for url in soup.find_all("url"):
            loc = url.find("loc").text
            urls.append(loc)

    return urls

def extract_external_links(page_url):
    links = []
    try:
        res = requests.get(page_url, timeout=5)
        soup = BeautifulSoup(res.text, "html.parser")

        for a in soup.find_all("a", href=True):
            href = urljoin(page_url, a['href'])

            if not is_internal(href) and href.startswith("http"):
                links.append({
                    "Post URL": page_url,
                    "External Link": href
                })

    except Exception as e:
        print(f"Error: {page_url} -> {e}")

    return links

# -------- MAIN --------
print("Fetching post URLs from sitemap...")
post_urls = get_sitemap_urls(SITEMAP_URL)

print(f"Total posts found: {len(post_urls)}")

for i, post in enumerate(post_urls, 1):
    print(f"[{i}/{len(post_urls)}] Processing: {post}")
    external_links.extend(extract_external_links(post))

# -------- SAVE --------
df = pd.DataFrame(external_links)
df.drop_duplicates(inplace=True)
df.to_excel("external_links_posts.xlsx", index=False)

print("\nDone! Saved to external_links_posts.xlsx")