import feedparser
import json
import datetime
import uuid
import time

# TARGET: Ben's Bites
# URL: https://www.bensbites.com/feed
# STRATEGY: RSS Feed

def scrape_bens_bytes():
    feed_url = "https://www.bensbites.com/feed"
    
    try:
        feed = feedparser.parse(feed_url)
        
        if hasattr(feed, 'bozo_exception') and feed.bozo_exception:
            return {"error": str(feed.bozo_exception)}
            
        articles = []
        
        for entry in feed.entries[:10]: # Limit to 10 latest
            # Extract Image if available (Media RSS)
            image_url = None
            if 'media_content' in entry:
                image_url = entry.media_content[0]['url']
            elif 'media_thumbnail' in entry:
                image_url = entry.media_thumbnail[0]['url']
            
            # Extract Summary
            summary = entry.summary if 'summary' in entry else entry.description if 'description' in entry else None
            # Clean up summary (remove HTML tags if raw) - Keep simple for now
            if summary and '<' in summary:
                # Naive strip or just take first 200 chars
                pass 

            published_at = datetime.datetime.now().isoformat()
            if hasattr(entry, 'published_parsed'):
                 published_at = datetime.datetime.fromtimestamp(time.mktime(entry.published_parsed)).isoformat()

            articles.append({
                "id": str(uuid.uuid4()),
                "title": entry.title,
                "url": entry.link,
                "source": "Ben's Bites",
                "published_at": published_at,
                "summary": summary[:200] + "..." if summary else None,
                "image_url": image_url,
                "tags": ["AI News"],
                "is_saved": False
            })
            
        return articles

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    print(json.dumps(scrape_bens_bytes(), indent=2))
