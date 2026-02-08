import requests
import json
import datetime
import uuid

# TARGET: Reddit (r/ArtificialInteligence)
# URL: https://www.reddit.com/r/ArtificialInteligence/new/.json
# STRATEGY: JSON API

def scrape_reddit(limit=10):
    url = f"https://www.reddit.com/r/ArtificialInteligence/new/.json?limit={limit}"
    # Reddit requires a unique User-Agent to avoid 429 Too Many Requests
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36 detailed-dashboard/1.0'
    }

    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 429:
            return {"error": "Rate limited (429)"}
        response.raise_for_status()
        
        data = response.json()
        articles = []
        
        children = data.get('data', {}).get('children', [])
        
        for child in children:
            post = child.get('data', {})
            
            # Filter: Stickys or very low score? Maybe just take all new.
            # Convert UTC timestamp
            created_utc = post.get('created_utc', 0)
            published_at = datetime.datetime.fromtimestamp(created_utc).isoformat()
            
            # filtering for last 24h could happen here or in aggregator.
            # Let's just fetch latest `limit` for now.

            articles.append({
                "id": str(uuid.uuid4()),
                "title": post.get('title'),
                "url": f"https://www.reddit.com{post.get('permalink')}",
                "source": "Reddit",
                "published_at": published_at,
                "summary": post.get('selftext', '')[:200] + "..." if post.get('selftext') else None,
                "image_url": post.get('thumbnail') if post.get('thumbnail') and post.get('thumbnail').startswith('http') else None,
                "tags": [post.get('link_flair_text')] if post.get('link_flair_text') else [],
                "is_saved": False
            })
        
        return articles

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    print(json.dumps(scrape_reddit(), indent=2))
