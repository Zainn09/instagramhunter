"""
Test script to verify profile skipping behavior
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from instagram_scraper import InstagramScraper

def test_scraper():
    print("=" * 80)
    print("TESTING INSTAGRAM SCRAPER - PROFILE SKIPPING VERIFICATION")
    print("=" * 80)
    
    scraper = InstagramScraper(headless=False)
    
    try:
        # Start browser
        print("\n[1] Starting browser...")
        if not scraper.start_browser():
            print("❌ Failed to start browser")
            return
        print("✅ Browser started")
        
        # Login
        print("\n[2] Logging in...")
        if not scraper.login():
            print("❌ Login failed")
            return
        print("✅ Logged in successfully")
        
        # Test search with a small tag
        print("\n[3] Starting search...")
        print("-" * 80)
        
        tags = ['fitness']  # Use a popular tag
        filters = {
            'gender': 'both',
            'country': '',  # No country filter for testing
            'min_followers': 1000,
            'max_followers': 10000
        }
        max_profiles = 5  # Small number for testing
        
        print(f"Tags: {tags}")
        print(f"Filters: {filters}")
        print(f"Max profiles: {max_profiles}")
        print("-" * 80)
        
        profiles_found = 0
        posts_checked = 0
        
        for event in scraper.search_tags(tags, filters, max_profiles):
            event_type = event.get('type')
            event_data = event.get('data')
            
            if event_type == 'log':
                print(f"📝 {event_data}")
                # Count posts
                if "Processing post #" in event_data:
                    posts_checked += 1
                    
            elif event_type == 'profile':
                profiles_found += 1
                username = event_data.get('username')
                followers = event_data.get('followers')
                print(f"\n✅ PROFILE FOUND #{profiles_found}:")
                print(f"   Username: @{username}")
                print(f"   Followers: {followers}")
                print(f"   Bio: {event_data.get('biography', 'N/A')[:50]}...")
                print()
                
            elif event_type == 'error':
                print(f"❌ ERROR: {event_data}")
                
            elif event_type == 'complete':
                print(f"\n{'=' * 80}")
                print(f"🏁 {event_data}")
                print(f"{'=' * 80}")
        
        print(f"\n📊 FINAL RESULTS:")
        print(f"   Posts checked: {posts_checked}")
        print(f"   Profiles found: {profiles_found}")
        
        if posts_checked > 0 and profiles_found == 0:
            print("\n⚠️ WARNING: Posts were checked but no profiles matched filters")
            print("   This could be normal if filters are too strict")
        elif posts_checked == 0:
            print("\n❌ ERROR: No posts were checked at all!")
            print("   This indicates a problem with the scraper")
            
    except Exception as e:
        print(f"\n❌ EXCEPTION: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        print("\n[4] Closing browser...")
        scraper.close()
        print("✅ Browser closed")

if __name__ == '__main__':
    test_scraper()
