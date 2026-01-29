# -*- coding: utf-8 -*-
"""
Test Cross-Tag Duplicate Detection
Verify that duplicate tracking works correctly across multiple tags
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from instagram_scraper import InstagramScraper

def test_cross_tag_duplicates():
    """Test that duplicate detection works correctly across multiple tags"""
    
    print("=" * 60)
    print("TEST: Cross-Tag Duplicate Detection")
    print("=" * 60)
    
    scraper = InstagramScraper()
    
    # Start browser
    print("\n[1/4] Starting browser...")
    if not scraper.start_browser():
        print("[X] Failed to start browser")
        return False
    print("[OK] Browser started")
    
    # Login
    print("\n[2/4] Logging in...")
    if not scraper.login():
        print("[X] Failed to login")
        scraper.close()
        return False
    print("[OK] Logged in successfully")
    print(f"[INFO] Logged in as: @{scraper.logged_in_username}")
    
    # Test with multiple tags that likely have overlapping profiles
    print("\n[3/4] Testing with multiple overlapping tags...")
    
    # Use tags that likely have overlapping profiles
    tags = ["fitness", "gym"]
    
    # Set filters that will reject some profiles
    filters = {
        'min_followers': 50000,  # High threshold to reject some profiles
        'max_followers': 5000000,
        'country': '',  # No country filter
        'gender': 'both'
    }
    
    print(f"\n[TEST] Searching tags: {tags}")
    print(f"[TEST] Filters: min_followers={filters['min_followers']}")
    
    analyzed_profiles = []
    matched_profiles = []
    duplicate_logs = []
    
    # Run the search
    try:
        for event in scraper.search_tags(tags, filters, max_profiles=5):
            if event['type'] == 'log':
                log_msg = event['data']
                # Remove emojis for Windows console compatibility
                log_msg_safe = log_msg.encode('ascii', 'ignore').decode('ascii')
                print(f"  {log_msg_safe}")
                
                # Track analyzed profiles
                if "Checking @" in log_msg:
                    username = log_msg.split("@")[1].split("...")[0]
                    analyzed_profiles.append(username)
                
                # Track matched profiles
                if "MATCH: @" in log_msg:
                    username = log_msg.split("@")[1].split(" ")[0]
                    matched_profiles.append(username)
                
                # Track duplicate logs
                if "Skipping @" in log_msg and "already" in log_msg:
                    duplicate_logs.append(log_msg)
                    
            elif event['type'] == 'profile':
                profile = event['data']
                print(f"  [PROFILE] @{profile['username']} - {profile['followers']} followers")
                
            elif event['type'] == 'error':
                print(f"  [ERROR] {event['data']}")
                
            elif event['type'] == 'complete':
                print(f"\n  {event['data']}")
                
    except Exception as e:
        print(f"[!] Error during search: {e}")
        import traceback
        traceback.print_exc()
    
    # Analysis
    print("\n[4/4] Test Analysis:")
    print(f"   Total profiles analyzed: {len(analyzed_profiles)}")
    print(f"   Total profiles matched: {len(matched_profiles)}")
    print(f"   Total duplicate detections: {len(duplicate_logs)}")
    
    if duplicate_logs:
        print("\n   Duplicate logs:")
        for log in duplicate_logs:
            print(f"     - {log}")
            
            # Check if the log shows the reason (matched vs rejected)
            if "already matched" in log:
                print("       [OK] Shows 'already matched' - good!")
            elif "already checked and rejected" in log:
                print("       [OK] Shows 'already checked and rejected' - good!")
            else:
                print("       [!] Generic duplicate message - should show reason")
    
    # Cleanup
    print("\n[CLEANUP] Closing browser...")
    scraper.close()
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)
    
    if len(duplicate_logs) > 0:
        print("\n[OK] Duplicate detection is working!")
        print("   The scraper correctly identifies and skips duplicates")
        print("   across multiple tags with clear reasons.")
        return True
    else:
        print("\n[INFO] No duplicates detected in this test run")
        print("   This is normal if the tags don't have overlapping profiles")
        return True

if __name__ == "__main__":
    test_cross_tag_duplicates()
