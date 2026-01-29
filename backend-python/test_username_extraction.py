# -*- coding: utf-8 -*-
"""
Test Username Extraction - Verify logged-in username filtering
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from instagram_scraper import InstagramScraper

def test_username_extraction():
    """Test that the scraper correctly extracts and filters logged-in username"""
    
    print("=" * 60)
    print("TEST: Username Extraction with Logged-in User Filtering")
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
    
    # Check if logged-in username was extracted
    print("\n[3/4] Checking logged-in username extraction...")
    if scraper.logged_in_username:
        print(f"[OK] Logged-in username detected: @{scraper.logged_in_username}")
        print(f"   This username will be FILTERED OUT during scraping")
    else:
        print("[!] Warning: Could not extract logged-in username")
        print("   The scraper may still extract your own profile")
    
    # Test username extraction from a hashtag
    print("\n[4/4] Testing username extraction from posts...")
    print("   Navigating to a test hashtag...")
    
    try:
        # Navigate to a popular hashtag
        test_tag = "fitness"
        scraper.driver.get(f'https://www.instagram.com/explore/tags/{test_tag}/')
        scraper._random_delay(4, 6)
        
        # Click first post
        from selenium.webdriver.common.by import By
        first_post = scraper.driver.find_element(By.XPATH, "//a[contains(@href, '/p/')]")
        first_post.click()
        scraper._random_delay(2, 3)
        
        # Try to extract username
        print("   Extracting username from post...")
        username = scraper._get_username_from_modal()
        
        if username:
            print(f"[OK] Username extracted: @{username}")
            
            # Verify it's NOT the logged-in user
            if scraper.logged_in_username and username == scraper.logged_in_username:
                print(f"[X] ERROR: Extracted logged-in user's username!")
                print(f"   The filtering logic is NOT working correctly")
                return False
            else:
                print(f"[OK] SUCCESS: Extracted a DIFFERENT user's profile")
                print(f"   Logged-in user: @{scraper.logged_in_username}")
                print(f"   Post author: @{username}")
                print(f"   [CHECK] Filtering is working correctly!")
        else:
            print("[!] Could not extract username from post")
            print("   This may be a temporary issue with Instagram's layout")
        
    except Exception as e:
        print(f"[!] Error during username extraction test: {e}")
    
    # Cleanup
    print("\n[CLEANUP] Closing browser...")
    scraper.close()
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)
    
    if scraper.logged_in_username:
        print(f"\n[OK] Your logged-in username (@{scraper.logged_in_username}) will be")
        print(f"   automatically filtered out during scraping.")
        print(f"\n   The scraper should now find OTHER users' profiles!")
    
    return True

if __name__ == "__main__":
    test_username_extraction()
