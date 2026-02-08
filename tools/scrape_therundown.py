import requests
from bs4 import BeautifulSoup
import json
import datetime
import uuid

# TARGET: The Rundown AI
# URL: https://www.therundown.ai/
# STRATEGY: HTML Parsing

def scrape_therundown():
    url = "https://www.therundown.ai/" 
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        articles = []
        
        # Strategy: Find all links that look like posts
        links = soup.find_all('a', href=True)
        seen = set()

        for link in links:
            href = link['href']
            
            # Filter for likely article links
            if '/p/' in href or '/archive/' in href or 'beehiiv.com' in href:
                full_url = href if href.startswith('http') else f"https://www.therundown.ai{href}"
                
                if full_url == url or full_url in seen: continue
                seen.add(full_url)
                
                # 1. Extract Title
                title = link.get_text(strip=True)
                
                # 2. Extract Image
                image_url = None
                img_tag = link.find('img')
                if img_tag and img_tag.get('src'):
                    image_url = img_tag['src']
                
                # If title is empty but there's an image alt, use that? 
                # Or look for sibling text?
                if not title and img_tag and img_tag.get('alt'):
                    title = img_tag['alt']

                if not title or len(title) < 5: 
                    # Try to find a sibling or parent's text if the link is just the image
                    # check parent
                    parent = link.parent
                    if parent:
                        title = parent.get_text(strip=True)

                if not title or len(title) < 10: continue

                articles.append({
                    "id": str(uuid.uuid4()),
                    "title": title[:150], # Limit title length
                    "url": full_url,
                    "source": "The Rundown AI",
                    "published_at": datetime.datetime.now().isoformat(), 
                    "summary": None,
                    "image_url": image_url,
                    "tags": ["AI News"],
                    "is_saved": False
                })
        
        return articles

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    print(json.dumps(scrape_therundown(), indent=2))
