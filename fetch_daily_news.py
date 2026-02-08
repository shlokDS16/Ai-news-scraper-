import json
import os
import datetime
from tools.scrape_therundown import scrape_therundown
from tools.scrape_reddit import scrape_reddit
from tools.scrape_bens_bytes import scrape_bens_bytes

# LAYER 2: NAVIGATION (Aggregator)

DATA_FILE = "data/articles.json"

def fetch_daily_news():
    print("🚀 Starting Daily News Fetch...")
    
    # 1. Fetch from Sources
    rundown_articles = scrape_therundown()
    if isinstance(rundown_articles, dict) and "error" in rundown_articles:
        print(f"❌ The Rundown Error: {rundown_articles['error']}")
        rundown_articles = []
    else:
        print(f"✅ The Rundown: Fetched {len(rundown_articles)} articles")

    reddit_articles = scrape_reddit(limit=15)
    if isinstance(reddit_articles, dict) and "error" in reddit_articles:
        print(f"❌ Reddit Error: {reddit_articles['error']}")
        reddit_articles = []
    else:
        print(f"✅ Reddit: Fetched {len(reddit_articles)} articles")

    bens_articles = scrape_bens_bytes()
    if isinstance(bens_articles, dict) and "error" in bens_articles:
        print(f"❌ Ben's Bites Error: {bens_articles['error']}")
        bens_articles = []
    else:
        print(f"✅ Ben's Bites: Fetched {len(bens_articles)} articles")
    
    current_batch = rundown_articles + reddit_articles + bens_articles
    
    # 2. Load Existing Data
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                existing_data = json.load(f)
                existing_articles = existing_data.get('articles', [])
        except:
            existing_articles = []
    else:
        existing_articles = []
    
    # 3. Deduplicate (by URL)
    # create a map of url -> article
    article_map = {a['url']: a for a in existing_articles}
    
    new_count = 0
    for article in current_batch:
        # Always update with the latest version (to capture new images, title fixes, etc.)
        if article['url'] not in article_map:
            new_count += 1
        article_map[article['url']] = article
    
    # 4. Sort by Date (Newest First)
    final_articles = list(article_map.values())
    final_articles.sort(key=lambda x: x.get('published_at', ''), reverse=True)
    
    # 5. Save Source of Truth
    output = {
        "last_updated": datetime.datetime.now().isoformat(),
        "articles": final_articles
    }
    
    with open(DATA_FILE, 'w') as f:
        json.dump(output, f, indent=2)
        
    print(f"✨ Aggregation Complete. Added {new_count} new articles. Total: {len(final_articles)}")
    return output

if __name__ == "__main__":
    fetch_daily_news()
