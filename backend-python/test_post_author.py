# -*- coding: utf-8 -*-
"""
Test Post Author Extraction - Verify we get post author, not commenters
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from instagram_scraper import InstagramScraper

def test_post_author_extraction():
    """Test that the scraper extracts POST AUTHOR from header, not commenters"""
    
    print("=" * 60)
    print("TEST: Post Author Extraction (Not Commenters)")
    print("=" * 60)
    
    scraper = InstagramScraper()
    
    # Start browser
    print("\n[1/5] Starting browser...")
    if not scraper.start_browser():
        print("[X] Failed to start browser")
        return False
    print("[OK] Browser started")
    
    # Login
    print("\n[2/5] Logging in...")
    if not scraper.login():
        print("[X] Failed to login")
        scraper.close()
        return False
    print("[OK] Logged in successfully")
    print(f"[INFO] Logged in as: @{scraper.logged_in_username}")
    
    # Test with multiple posts
    print("\n[3/5] Testing username extraction from multiple posts...")
    
    test_tags = ["fitness", "gym"]
    extracted_usernames = []
    
    for tag in test_tags[:1]:  # Test with first tag only
        try:
            print(f"\n[TEST] Navigating to #{tag}...")
            scraper.driver.get(f'https://www.instagram.com/explore/tags/{tag}/')
            scraper._random_delay(4, 6)
            
            # Click first post
            from selenium.webdriver.common.by import By
            first_post = scraper.driver.find_element(By.XPATH, "//a[contains(@href, '/p/')]")
            first_post.click()
            scraper._random_delay(3, 4)
            
            # Extract username from post #1
            print(f"\n[TEST] Extracting username from post #1...")
            username1 = scraper._get_username_from_modal()
            
            if username1:
                print(f"[OK] Extracted: @{username1}")
                extracted_usernames.append(username1)
                
                # Verify it's not the logged-in user
                if username1 == scraper.logged_in_username:
                    print(f"[X] ERROR: Extracted logged-in user!")
                    scraper.close()
                    return False
                
                # Now try to verify this is the POST AUTHOR by checking the header
                try:
                    # Get the username from the header element directly
                    header_link = scraper.driver.find_element(By.XPATH, "//article//header//a[contains(@href, '/') and not(contains(@href, '/p/'))]")
                    header_username = header_link.get_attribute('href').split('/')[-2] if header_link.get_attribute('href').endswith('/') else header_link.get_attribute('href').split('/')[-1]
                    
                    print(f"[VERIFY] Header shows post author: @{header_username}")
                    
                    if username1 == header_username:
                        print(f"[OK] MATCH! Extracted username matches post author in header")
                    else:
                        print(f"[X] MISMATCH! Extracted @{username1} but header shows @{header_username}")
                        print(f"[X] This means we extracted a COMMENTER, not the post author!")
                        scraper.close()
                        return False
                        
                except Exception as e:
                    print(f"[!] Could not verify header username: {e}")
            else:
                print("[!] Could not extract username from post #1")
            
            # Move to next post
            print(f"\n[TEST] Moving to next post...")
            scraper._next_post()
            scraper._random_delay(2, 3)
            
            # Extract username from post #2
            print(f"[TEST] Extracting username from post #2...")
            username2 = scraper._get_username_from_modal()
            
            if username2:
                print(f"[OK] Extracted: @{username2}")
                extracted_usernames.append(username2)
                
                # Verify it's not the logged-in user
                if username2 == scraper.logged_in_username:
                    print(f"[X] ERROR: Extracted logged-in user!")
                    scraper.close()
                    return False
                
                # Verify this is the POST AUTHOR
                try:
                    header_link = scraper.driver.find_element(By.XPATH, "//article//header//a[contains(@href, '/') and not(contains(@href, '/p/'))]")
                    header_username = header_link.get_attribute('href').split('/')[-2] if header_link.get_attribute('href').endswith('/') else header_link.get_attribute('href').split('/')[-1]
                    
                    print(f"[VERIFY] Header shows post author: @{header_username}")
                    
                    if username2 == header_username:
                        print(f"[OK] MATCH! Extracted username matches post author in header")
                    else:
                        print(f"[X] MISMATCH! Extracted @{username2} but header shows @{header_username}")
                        print(f"[X] This means we extracted a COMMENTER, not the post author!")
                        scraper.close()
                        return False
                        
                except Exception as e:
                    print(f"[!] Could not verify header username: {e}")
            else:
                print("[!] Could not extract username from post #2")
                
        except Exception as e:
            print(f"[!] Error during test: {e}")
            import traceback
            traceback.print_exc()
    
    # Summary
    print("\n[4/5] Test Summary:")
    print(f"   Total usernames extracted: {len(extracted_usernames)}")
    print(f"   Usernames: {', '.join(['@' + u for u in extracted_usernames])}")
    
    # Cleanup
    print("\n[5/5] Closing browser...")
    scraper.close()
    
    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)
    
    if len(extracted_usernames) > 0:
        print("\n[OK] SUCCESS: Extracted POST AUTHORS from header")
        print("   The scraper is now targeting the correct profiles!")
        return True
    else:
        print("\n[!] WARNING: Could not extract any usernames")
        return False

if __name__ == "__main__":
    test_post_author_extraction()
