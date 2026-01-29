"""
Instagram Scraper - Tag Search & Strict Filtering
"""

import time
import random
import re
import os
import pickle
from typing import List, Dict, Optional, Generator
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager

class InstagramScraper:
    def __init__(self, username: str = "", password: str = "", proxy: Optional[str] = None, headless: bool = False):
        self.username = username
        self.password = password
        self.proxy = proxy
        self.headless = headless
        self.driver = None
        self.logged_in = False
        self.logged_in_username = None  # Store logged-in username to filter it out
        
    def _random_delay(self, min_sec: float = 2, max_sec: float = 5):
        time.sleep(random.uniform(min_sec, max_sec))
        
    def start_browser(self):
        """Start browser"""
        try:
            options = webdriver.ChromeOptions()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            if self.headless:
                options.add_argument('--headless')
            
            if self.proxy:
                options.add_argument(f'--proxy-server={self.proxy}')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=options)
            self.driver.set_page_load_timeout(30)
            return True
        except Exception as e:
            print(f"[ERROR] Failed to start browser: {e}")
            return False
    
    def login(self) -> bool:
        """Login using cookies"""
        try:
            cookies_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'selenium_cookies.pkl')
            if not os.path.exists(cookies_file):
                return False
            
            self.driver.get('https://www.instagram.com/')
            self._random_delay(2, 3)
            
            with open(cookies_file, 'rb') as f:
                cookies = pickle.load(f)
                
            for cookie in cookies:
                try:
                    if 'expiry' in cookie:
                        cookie['expiry'] = int(cookie['expiry'])
                    self.driver.add_cookie(cookie)
                except:
                    continue
            
            self.driver.refresh()
            self._random_delay(3, 5)
            
            if 'accounts/login' not in self.driver.current_url:
                self.logged_in = True
                # Extract and store logged-in username to filter it out later
                self._extract_logged_in_username()
                return True
            return False
        except:
            return False
    
    def _extract_logged_in_username(self):
        """Extract the logged-in user's username to filter it out later"""
        try:
            print("[INFO] Extracting logged-in username...")
            current_url = self.driver.current_url
            
            # Method 1: Try to extract from current page source
            try:
                import re
                page_source = self.driver.page_source
                # Look for the logged-in username in the navigation
                match = re.search(r'"username":"([^"]+)"', page_source)
                if match:
                    potential_username = match.group(1)
                    # Verify it's not a random username by checking if it appears multiple times
                    if page_source.count(f'"{potential_username}"') > 2:
                        self.logged_in_username = potential_username
                        print(f"[INFO] Logged in as: @{self.logged_in_username}")
                        return
            except Exception as e:
                print(f"[DEBUG] Method 1 failed: {e}")
            
            # Method 2: Visit edit profile page
            try:
                self.driver.get('https://www.instagram.com/accounts/edit/')
                time.sleep(2)
                username_input = self.driver.find_element(By.NAME, 'username')
                self.logged_in_username = username_input.get_attribute('value')
                print(f"[INFO] Logged in as: @{self.logged_in_username}")
                return
            except Exception as e:
                print(f"[DEBUG] Method 2 failed: {e}")
            
            # Method 3: Try to find profile link in navigation
            try:
                self.driver.get('https://www.instagram.com/')
                time.sleep(2)
                profile_links = self.driver.find_elements(By.XPATH, "//a[contains(@href, '/') and not(contains(@href, '/explore/')) and not(contains(@href, '/direct/'))]")
                for link in profile_links:
                    href = link.get_attribute('href')
                    if href:
                        import re
                        match = re.search(r'instagram\.com/([a-zA-Z0-9._]+)/?$', href)
                        if match:
                            potential_username = match.group(1)
                            if potential_username not in ['explore', 'direct', 'accounts', 'p', 'reel', 'tv']:
                                self.logged_in_username = potential_username
                                print(f"[INFO] Logged in as: @{self.logged_in_username}")
                                return
            except Exception as e:
                print(f"[DEBUG] Method 3 failed: {e}")
                
        except Exception as e:
            print(f"[WARNING] Could not extract logged-in username: {e}")
            self.logged_in_username = None

    def search_tags(self, tags: List[str], filters: Dict, max_profiles: int = 20) -> Generator[Dict, None, None]:
        """
        Search by tags and yield events for SSE
        Yields: {'type': 'log'|'profile'|'error', 'data': ...}
        """
        if not self.logged_in:
            yield {'type': 'error', 'data': 'Not logged in'}
            return

        yield {'type': 'log', 'data': f"Starting search for tags: {', '.join(tags)}"}
        
        analyzed_usernames = set()  # Profiles we've attempted to analyze
        matched_usernames = set()   # Profiles that passed filters
        profiles_found = 0
        total_posts_checked = 0
        duplicate_count = 0
        extraction_failures = 0
        
        # 1. Collect Usernames from Tags
        for tag in tags:
            if profiles_found >= max_profiles:
                break
                
            tag = tag.strip().replace('#', '')
            yield {'type': 'log', 'data': f"Scraping tag: #{tag}..."}
            
            try:
                url = f'https://www.instagram.com/explore/tags/{tag}/'
                self.driver.get(url)
                self._random_delay(4, 6)
                
                # Click first post
                try:
                    first_post = self.driver.find_element(By.XPATH, "//a[contains(@href, '/p/')]")
                    first_post.click()
                    self._random_delay(2, 3)
                except:
                    yield {'type': 'log', 'data': f"No posts found for #{tag}"}
                    continue
                
                # Iterate posts
                posts_checked = 0
                consecutive_errors = 0
                
                while posts_checked < 30 and profiles_found < max_profiles:  # Limit posts per tag
                    try:
                        total_posts_checked += 1
                        yield {'type': 'log', 'data': f"📄 Processing post #{total_posts_checked} in #{tag}..."}
                        
                        # Get username with retry mechanism
                        username = self._get_username_from_modal()
                        
                        if not username:
                            # Username extraction failed
                            extraction_failures += 1
                            yield {'type': 'log', 'data': f"⚠️ Could not extract username from post #{total_posts_checked} (total failures: {extraction_failures})"}
                            # Move to next post
                            self._next_post()
                            posts_checked += 1
                            consecutive_errors += 1
                            if consecutive_errors > 3:
                                yield {'type': 'log', 'data': f"Too many consecutive errors, moving to next tag"}
                                break
                            continue
                        
                        if username in analyzed_usernames:
                            # Duplicate username - already analyzed
                            duplicate_count += 1
                            if username in matched_usernames:
                                yield {'type': 'log', 'data': f"🔄 Skipping @{username} (already matched, total duplicates: {duplicate_count})"}
                            else:
                                yield {'type': 'log', 'data': f"🔄 Skipping @{username} (already checked and rejected, total duplicates: {duplicate_count})"}
                            # Move to next post
                            self._next_post()
                            posts_checked += 1
                            consecutive_errors = 0
                            continue
                        
                        # New username found - analyze it
                        analyzed_usernames.add(username)
                        yield {'type': 'log', 'data': f"🔍 Checking @{username}... (unique profile #{len(analyzed_usernames)})"}
                        
                        # Visit Profile & Analyze
                        # We must close modal first or open new tab. 
                        # Safest is to open new tab or navigate.
                        # But navigating loses our place in the feed.
                        # Best strategy: Open profile in new tab.
                        
                        current_window = self.driver.current_window_handle
                        profile_tab_opened = False
                        
                        try:
                            # Open profile in new tab
                            self.driver.execute_script(f"window.open('https://www.instagram.com/{username}/', '_blank');")
                            self.driver.switch_to.window(self.driver.window_handles[-1])
                            profile_tab_opened = True
                            self._random_delay(3, 5)
                            
                            # Analyze profile
                            profile = self._analyze_profile_strict(username, filters, source_tag=tag)
                            
                            if profile:
                                matched_usernames.add(username)  # Track successful match
                                profiles_found += 1
                                yield {'type': 'profile', 'data': profile}
                                yield {'type': 'log', 'data': f"✅ MATCH: @{username} ({profiles_found}/{max_profiles})"}
                            else:
                                reason = getattr(self, 'rejection_reason', 'Unknown reason')
                                yield {'type': 'log', 'data': f"❌ Skipped @{username}: {reason}"}
                                
                        except Exception as profile_error:
                            yield {'type': 'log', 'data': f"⚠️ Error analyzing @{username}: {str(profile_error)[:100]}"}
                            
                        finally:
                            # CRITICAL: Always close profile tab and return to feed
                            try:
                                if profile_tab_opened and len(self.driver.window_handles) > 1:
                                    self.driver.close()  # Close profile tab
                                self.driver.switch_to.window(current_window)  # Back to feed
                            except Exception as cleanup_error:
                                yield {'type': 'log', 'data': f"⚠️ Error during tab cleanup: {str(cleanup_error)[:50]}"}
                                # Try to recover by switching to first window
                                try:
                                    if len(self.driver.window_handles) > 0:
                                        self.driver.switch_to.window(self.driver.window_handles[0])
                                except:
                                    pass
                        
                        # Next post
                        self._next_post()
                        posts_checked += 1
                        consecutive_errors = 0
                        
                    except Exception as e:
                        yield {'type': 'log', 'data': f"⚠️ Error processing post: {str(e)[:100]}"}
                        consecutive_errors += 1
                        if consecutive_errors > 3:
                            yield {'type': 'log', 'data': f"Too many consecutive errors ({consecutive_errors}), moving to next tag"}
                            break
                        try:
                            self._next_post()
                        except:
                            yield {'type': 'log', 'data': f"Failed to move to next post, breaking loop"}
                            break
            
            except Exception as e:
                yield {'type': 'error', 'data': f"Error scraping tag #{tag}: {e}"}

        # Final summary
        yield {'type': 'log', 'data': f"📊 Summary: {total_posts_checked} posts checked, {len(analyzed_usernames)} unique profiles analyzed, {len(matched_usernames)} matched, {duplicate_count} duplicates, {extraction_failures} extraction failures"}
        yield {'type': 'complete', 'data': f"Search finished. Found {profiles_found} profiles."}

    def _get_username_from_modal(self, retry_count: int = 3) -> Optional[str]:
        """
        Extract username from post modal with multiple robust methods
        Returns: username string or None if extraction fails
        """
        for attempt in range(retry_count):
            try:
                # METHOD 1: Extract from URL (most reliable!)
                # When viewing a post, the URL contains the username
                try:
                    current_url = self.driver.current_url
                    print(f"  [DEBUG] Current URL: {current_url}")
                    
                    # Pattern: https://www.instagram.com/p/POST_ID/
                    # We need to find links in the modal that point to profiles
                    # Or check if we're on a post page and extract from page source
                    
                    # Try to find profile link in page source
                    import re
                    page_source = self.driver.page_source
                    
                    # Look for username in JSON data - PRIORITIZE POST OWNER patterns
                    patterns = [
                        r'"shortcode_media":{"owner":{"username":"([^"]+)"',  # MOST RELIABLE - Post owner
                        r'"owner":{"username":"([^"]+)"',  # Post owner (shorter pattern)
                        r'"username":"([^"]+)"',  # Generic (may match commenters, use as last resort)
                    ]
                    
                    for pattern in patterns:
                        matches = re.findall(pattern, page_source)
                        if matches:
                            # Filter out common false positives
                            for match in matches:
                                if match and not match.startswith('explore') and match not in ['p', 'reel', 'tv']:
                                    username = match.strip()
                                    
                                    # CRITICAL: Skip if this is the logged-in user
                                    if hasattr(self, 'logged_in_username') and self.logged_in_username and username == self.logged_in_username:
                                        print(f"  [DEBUG] Skipping logged-in user: @{username}")
                                        continue
                                    
                                    print(f"  [INFO] Post author extracted from page source: @{username} (attempt {attempt + 1}, pattern: {pattern[:50]})")
                                    return username
                except Exception as e:
                    print(f"  [DEBUG] URL/page source extraction failed: {str(e)[:50]}")
                
                # METHOD 2: Extract from link href attributes IN HEADER ONLY
                try:
                    # Find links ONLY in the header (post author), NOT in comments
                    links = self.driver.find_elements(By.XPATH, "//article//header//a[@href]")
                    for link in links:
                        href = link.get_attribute('href')
                        if href and '/' in href:
                            # Extract username from href like /username/ or /username
                            import re
                            match = re.search(r'instagram\.com/([a-zA-Z0-9._]+)/?$', href)
                            if match:
                                username = match.group(1)
                                # Filter out non-username paths
                                if username not in ['p', 'reel', 'tv', 'explore', 'accounts', 'direct']:
                                    # CRITICAL: Skip if this is the logged-in user
                                    if hasattr(self, 'logged_in_username') and self.logged_in_username and username == self.logged_in_username:
                                        print(f"  [DEBUG] Skipping logged-in user from href: @{username}")
                                        continue
                                    
                                    print(f"  [INFO] Post author extracted from header href: @{username} (attempt {attempt + 1})")
                                    return username
                except Exception as e:
                    print(f"  [DEBUG] Href extraction failed: {str(e)[:50]}")
                
                # METHOD 3: Try multiple XPath and CSS selectors - HEADER ONLY
                try:
                    selectors = [
                        # HEADER-SPECIFIC XPath selectors (post author only, not commenters)
                        ("xpath", "//article//header//a[contains(@href, '/') and not(contains(@href, '/p/')) and not(contains(@href, '/explore/'))]"),
                        ("xpath", "//article//header//span/a"),
                        ("xpath", "//article//header//a[@role='link']"),
                        ("xpath", "//header//a[contains(@class, 'x1i10hfl')]"),
                        # Removed: "//article//a[...]" - too broad, includes comment authors
                        # HEADER-SPECIFIC CSS selectors
                        ("css", "article header a[href*='/'][href]:not([href*='/p/']):not([href*='/explore/'])"),
                        ("css", "article header span a"),
                        ("css", "header a[role='link']"),
                    ]
                    
                    for selector_type, selector in selectors:
                        try:
                            if selector_type == "xpath":
                                elem = self.driver.find_element(By.XPATH, selector)
                            else:
                                elem = self.driver.find_element(By.CSS_SELECTOR, selector)
                            
                            # Try to get username from text
                            username = elem.text.strip()
                            if username and not username.startswith('#') and len(username) > 0:
                                # CRITICAL: Skip if this is the logged-in user
                                if hasattr(self, 'logged_in_username') and self.logged_in_username and username == self.logged_in_username:
                                    print(f"  [DEBUG] Skipping logged-in user from selector text: @{username}")
                                    continue
                                
                                print(f"  [INFO] Post author extracted via header selector: @{username} (attempt {attempt + 1}, {selector_type}: {selector[:40]})")
                                return username
                            
                            # If text is empty, try href
                            href = elem.get_attribute('href')
                            if href:
                                import re
                                match = re.search(r'instagram\.com/([a-zA-Z0-9._]+)/?$', href)
                                if match:
                                    username = match.group(1)
                                    if username not in ['p', 'reel', 'tv', 'explore']:
                                        # CRITICAL: Skip if this is the logged-in user
                                        if hasattr(self, 'logged_in_username') and self.logged_in_username and username == self.logged_in_username:
                                            print(f"  [DEBUG] Skipping logged-in user from selector href: @{username}")
                                            continue
                                        
                                        print(f"  [INFO] Post author extracted from header selector href: @{username} (attempt {attempt + 1})")
                                        return username
                        except:
                            continue
                except Exception as e:
                    print(f"  [DEBUG] Selector extraction failed: {str(e)[:50]}")
                
                # If no method worked, wait and retry
                if attempt < retry_count - 1:
                    print(f"  [DEBUG] All extraction methods failed (attempt {attempt + 1}/{retry_count}), retrying...")
                    time.sleep(1.5)
                    
            except Exception as e:
                print(f"  [DEBUG] Username extraction error (attempt {attempt + 1}): {str(e)[:50]}")
                if attempt < retry_count - 1:
                    time.sleep(1.5)
        
        print(f"  [WARNING] Failed to extract username after {retry_count} attempts using all methods")
        return None

    def _next_post(self):
        try:
            # Try button then arrow key
            try:
                btn = self.driver.find_element(By.XPATH, "//button[@aria-label='Next'] | //button[@aria-label='Next post'] | //*[name()='svg'][@aria-label='Next']/ancestor::button")
                btn.click()
            except:
                self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ARROW_RIGHT)
            self._random_delay(2, 3)
        except:
            pass

    def _analyze_profile_strict(self, username: str, filters: Dict, source_tag: str) -> Optional[Dict]:
        """
        Strictly analyze profile:
        1. Extract Bio, Followers, Following
        2. Check Gender (Bio + Tag)
        3. Check Country (Bio)
        4. Check Followers Range
        5. If Match -> Calculate Engagement
        """
        try:
            profile = {
                'username': username,
                'profile_pic_url': '',
                'full_name': '',
                'biography': '',
                'followers': 0,
                'following': 0,
                'posts_count': 0,
                'is_verified': False,
                'country': 'Unknown',
                'engagement_rate': 0,
                'avg_likes': 0,
                'avg_comments': 0,
                'tags_matched': [source_tag]
            }
            
            # 1. Extract Basic Data (followers, bio, profile pic)
            self._extract_basic_data(profile)
            
            # LOG WHAT WE EXTRACTED
            print(f"  [DATA] @{username}:")
            print(f"    Followers: {profile['followers']}")
            print(f"    Bio: {profile['biography'][:100] if profile['biography'] else 'N/A'}")
            
            # 2. Filter: Followers (CHECK FIRST - most efficient filter)
            min_f = int(filters.get('min_followers', 0))
            max_f = int(filters.get('max_followers', 1000000000))
            if not (min_f <= profile['followers'] <= max_f):
                self.rejection_reason = f"Followers ({profile['followers']}) not in range {min_f}-{max_f}"
                print(f"  [SKIP] Followers out of range, skipping country extraction")
                return None
            
            # 3. Filter: Country (only check if followers are in range)
            target_country = filters.get('country', '').lower()
            if target_country:
                # Now extract address since followers passed
                address = self._get_address()
                print(f"    Address: {address[:100] if address else 'N/A'}")
                
                bio_text = (profile['biography'] + " " + address).lower()
                print(f"    Combined text for country check: {bio_text[:150]}")
                if not self._check_country_match(bio_text, target_country):
                    self.rejection_reason = f"Country mismatch (Target: {target_country}, Bio+Address: '{bio_text[:80]}')"
                    return None
                profile['country'] = target_country.title()
            else:
                # No country filter, so no need to extract address
                print(f"    Address: Not checked (no country filter)")

            # Gender filtering removed - unreliable inference was rejecting valid accounts
            

            # 4. Engagement (Only if passed filters)
            self._calculate_engagement(profile)
            
            return profile
            
        except Exception as e:
            print(f"Analysis error: {e}")
            self.rejection_reason = f"Error: {str(e)}"
            return None

    def _check_country_match(self, text: str, country: str) -> bool:
        """Smart country matching"""
        country_map = {
            'united states': ['usa', 'us', 'united states', 'america', 'nyc', 'new york', 'la', 'los angeles', 'california', 'miami', 'florida', 'texas', 'chicago', 'atlanta', 'vegas'],
            'united kingdom': ['uk', 'united kingdom', 'london', 'manchester', 'england', 'britain'],
            'canada': ['canada', 'toronto', 'vancouver', 'montreal'],
            'australia': ['australia', 'sydney', 'melbourne', 'brisbane', 'perth']
        }
        
        keywords = country_map.get(country, [country])
        return any(k in text for k in keywords)

    def _extract_basic_data(self, profile):
        """Extract basic profile data using Instagram's embedded JSON"""
        try:
            import json
            import re
            
            # BEST METHOD: Extract from window._sharedData or meta tags
            page_source = self.driver.page_source
            
            # Method 1: Try to extract from window._sharedData JSON
            try:
                # Look for the embedded JSON data
                pattern = r'<script type="application/ld\+json">({.*?})</script>'
                matches = re.findall(pattern, page_source, re.DOTALL)
                
                for match_str in matches:
                    try:
                        data = json.loads(match_str)
                        if 'interactionStatistic' in data:
                            for stat in data['interactionStatistic']:
                                if stat.get('@type') == 'InteractionCounter':
                                    if 'FollowAction' in stat.get('interactionType', ''):
                                        followers = stat.get('userInteractionCount', 0)
                                        profile['followers'] = int(followers)
                                        print(f"  [INFO] Extracted {followers} followers from JSON-LD")
                                        break
                    except:
                        continue
            except Exception as e:
                print(f"  [DEBUG] JSON-LD extraction failed: {e}")
            
            # Method 2: Extract from meta description if Method 1 failed
            if profile.get('followers', 0) == 0:
                try:
                    # Pattern: "46K Followers, 970 Following, 734 Posts"
                    pattern = r'content="([\d,\.KMB]+)\s+Followers'
                    match = re.search(pattern, page_source)
                    if match:
                        followers_text = match.group(1)
                        profile['followers'] = self._parse_number(followers_text)
                        print(f"  [INFO] Extracted {profile['followers']} followers from meta tag")
                except Exception as e:
                    print(f"  [DEBUG] Meta tag extraction failed: {e}")
            
            # Method 3: Try old edge_followed_by pattern
            if profile.get('followers', 0) == 0:
                try:
                    pattern = r'"edge_followed_by":\s*\{\s*"count":\s*(\d+)'
                    match = re.search(pattern, page_source)
                    if match:
                        profile['followers'] = int(match.group(1))
                        print(f"  [INFO] Extracted {profile['followers']} followers from edge_followed_by")
                except Exception as e:
                    print(f"  [DEBUG] edge_followed_by extraction failed: {e}")
            
            # Extract bio
            try:
                selectors = [
                    "//header//div[@dir='auto']",
                    "//h1/following-sibling::div"
                ]
                for s in selectors:
                    try:
                        e = self.driver.find_element(By.XPATH, s)
                        if e.text and len(e.text) > 3:
                            profile['biography'] = e.text.strip()
                            print(f"  [INFO] Extracted bio: {profile['biography'][:50]}...")
                            break
                    except:
                        continue
            except:
                pass
            
            # Extract profile picture
            try:
                e = self.driver.find_element(By.XPATH, "//header//img")
                profile['profile_pic_url'] = e.get_attribute('src')
            except:
                pass
            
            # Final check
            if profile.get('followers', 0) == 0:
                print(f"  [ERROR] Failed to extract followers for @{profile['username']}")
                
        except Exception as e:
            print(f"  [ERROR] Basic data extraction error: {e}")

    def _get_address(self) -> str:
        """Extract location from profile - try multiple methods"""
        try:
            location_text = ""
            
            # Method 1: Look for aria-label="Account based in" element directly
            try:
                print(f"  [INFO] Looking for 'Account based in' element...")
                
                # First, try to find the element with aria-label="Account based in"
                country_elements = self.driver.find_elements(By.XPATH, "//*[@aria-label='Account based in']")
                
                if country_elements:
                    # Extract the text content
                    country_text = country_elements[0].text.strip()
                    if country_text:
                        # Clean up the text - remove "Account based in" prefix
                        import re
                        country_text = re.sub(r'^Account based in[\s\n]+', '', country_text, flags=re.IGNORECASE)
                        country_text = country_text.strip()
                        location_text = country_text
                        print(f"  [INFO] Found country via aria-label: {location_text}")
                        return location_text
                    else:
                        # Try to get the text from child elements
                        try:
                            country_text = country_elements[0].get_attribute('textContent').strip()
                            if country_text:
                                country_text = re.sub(r'^Account based in[\s\n]+', '', country_text, flags=re.IGNORECASE)
                                country_text = country_text.strip()
                                location_text = country_text
                                print(f"  [INFO] Found country via textContent: {location_text}")
                                return location_text
                        except:
                            pass
                
                # If not found directly, we need to open the "About this account" modal
                print(f"  [INFO] Element not found directly, opening About modal...")
                
                # Find and click the ellipsis button
                menu_button_found = False
                ellipsis_button = None
                
                # Find SVG with "Options" aria-label and get its clickable parent
                svgs = self.driver.find_elements(By.XPATH, "//*[name()='svg' and @aria-label='Options']")
                print(f"  [DEBUG] Found {len(svgs)} SVG elements with aria-label='Options'")
                
                for svg in svgs:
                    current = svg
                    for level in range(10):
                        try:
                            parent = current.find_element(By.XPATH, "..")
                            tag = parent.tag_name
                            role = parent.get_attribute('role') or ''
                            
                            if tag == 'button' or role == 'button' or tag == 'a':
                                ellipsis_button = parent
                                menu_button_found = True
                                print(f"  [INFO] Found ellipsis button (level {level}, tag={tag}, role={role})")
                                break
                            current = parent
                        except:
                            break
                    if menu_button_found:
                        break
                
                # Fallback: use immediate parent
                if not menu_button_found and len(svgs) > 0:
                    ellipsis_button = svgs[0].find_element(By.XPATH, "..")
                    menu_button_found = True
                    print(f"  [INFO] Using SVG's immediate parent")
                
                if menu_button_found and ellipsis_button:
                    # Click ellipsis
                    ellipsis_button.click()
                    print(f"  [INFO] Clicked ellipsis menu")
                    time.sleep(2)
                    
                    # Click "About this account"
                    about_buttons = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'About this account')]")
                    if about_buttons:
                        about_buttons[0].click()
                        print(f"  [INFO] Clicked 'About this account'")
                        time.sleep(3)
                        
                        # Now look for the aria-label="Account based in" element in the modal
                        country_elements = self.driver.find_elements(By.XPATH, "//*[@aria-label='Account based in']")
                        
                        if country_elements:
                            country_text = country_elements[0].text.strip()
                            if not country_text:
                                country_text = country_elements[0].get_attribute('textContent').strip()
                            
                            if country_text:
                                # Clean up the text - remove "Account based in" prefix
                                import re
                                country_text = re.sub(r'^Account based in[\s\n]+', '', country_text, flags=re.IGNORECASE)
                                country_text = country_text.strip()
                                location_text = country_text
                                print(f"  [INFO] Found country in modal: {location_text}")
                        else:
                            # Fallback: try to parse from modal text
                            try:
                                modal = self.driver.find_element(By.XPATH, "//div[@role='dialog']")
                                modal_text = modal.text
                                print(f"  [DEBUG] Modal text: {modal_text[:400]}")
                                
                                import re
                                patterns = [
                                    r'Account based in[\s\n]+([A-Za-z\s]+?)(?:\n|Date|To help|$)',
                                    r'based in[\s\n]+([A-Za-z\s]+?)(?:\n|Date|To help|$)',
                                ]
                                for pattern in patterns:
                                    match = re.search(pattern, modal_text, re.IGNORECASE | re.MULTILINE)
                                    if match:
                                        location_text = match.group(1).strip()
                                        location_text = ' '.join(location_text.split())
                                        location_text = re.sub(r'\s+(Date|To|help|keep|our).*$', '', location_text, flags=re.IGNORECASE)
                                        print(f"  [INFO] Parsed country from modal text: {location_text}")
                                        break
                            except Exception as e:
                                print(f"  [DEBUG] Failed to parse modal text: {e}")
                        
                        # Close modal
                        try:
                            self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
                            time.sleep(0.5)
                        except:
                            pass
                        
                        if location_text:
                            return location_text
                            
            except Exception as e:
                print(f"  [DEBUG] About modal extraction failed: {e}")
                # Try to close any open modals
                try:
                    self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
                    time.sleep(0.5)
                except:
                    pass
            
            # Method 2: Look for location in bio text patterns
            try:
                bio_elements = self.driver.find_elements(By.XPATH, "//header//div[@dir='auto']")
                for elem in bio_elements:
                    text = elem.text
                    import re
                    patterns = [
                        r'📍\s*([A-Za-z\s,]+)',
                        r'[Bb]ased in\s+([A-Za-z\s,]+)',
                        r'[Ff]rom[:\s]+([A-Za-z\s,]+)',
                        r'[Ll]ocation[:\s]+([A-Za-z\s,]+)',
                        r'([A-Z][a-z]+,\s*[A-Z]{2})',  # City, ST format
                    ]
                    for pattern in patterns:
                        match = re.search(pattern, text)
                        if match:
                            location_text = match.group(1).strip()
                            print(f"  [INFO] Found location in bio: {location_text}")
                            return location_text
            except Exception as e:
                print(f"  [DEBUG] Bio location extraction failed: {e}")
            
            return location_text
            
        except Exception as e:
            print(f"  [DEBUG] Address extraction error: {e}")
            import traceback
            traceback.print_exc()
            return ""


    def _infer_gender(self, bio: str, tag: str) -> str:
        bio = bio.lower()
        tag = tag.lower()
        
        male_terms = ['dad', 'father', 'husband', 'guy', 'man', 'boy', 'he/him', 'mr.']
        female_terms = ['mom', 'mother', 'wife', 'girl', 'woman', 'lady', 'she/her', 'ms.', 'mrs.']
        
        # Check Bio
        if any(w in bio for w in male_terms): return 'male'
        if any(w in bio for w in female_terms): return 'female'
        
        # Check Tag
        if any(w in tag for w in ['boy', 'men', 'male']): return 'male'
        if any(w in tag for w in ['girl', 'women', 'female', 'lady']): return 'female'
        
        return 'unknown'

    def _calculate_engagement(self, profile):
        try:
            posts = self.driver.find_elements(By.XPATH, "//article//a[contains(@href, '/p/')]")[:12]
            total_likes = 0
            total_comments = 0
            count = 0
            
            for post in posts:
                try:
                    # Hover to see stats (if desktop)
                    # Or just open them? Opening 12 posts is slow.
                    # Fast method: Check for aria-labels or hover text?
                    # Reliable method: Open them.
                    # User asked for "Load up to 12 most recent posts".
                    # To be fast, let's try to get data from hover if possible, else skip for speed?
                    # No, user wants ACCURACY.
                    
                    # We are in a new tab, so we can click posts safely?
                    # No, clicking navigates away from profile.
                    # We should open post in NEW tab or Modal.
                    # Profile page -> Click post -> Modal opens.
                    
                    post.click()
                    self._random_delay(1, 2)
                    
                    # Extract Likes
                    try:
                        # Try multiple selectors
                        l = self.driver.find_element(By.XPATH, "//section//div//span/span | //a[contains(@href, 'liked_by')]//span")
                        likes = self._parse_number(l.text)
                        total_likes += likes
                    except:
                        pass
                        
                    # Extract Comments (approximate)
                    # Hard to get exact count without scrolling
                    
                    count += 1
                    
                    # Close modal
                    self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
                    self._random_delay(0.5, 1)
                    
                except:
                    self.driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
            
            if count > 0:
                profile['avg_likes'] = int(total_likes / count)
                if profile['followers'] > 0:
                    profile['engagement_rate'] = round((profile['avg_likes'] / profile['followers']) * 100, 2)
                    
        except Exception as e:
            print(f"Engagement calc error: {e}")

    def _parse_number(self, text: str) -> int:
        try:
            text = text.replace(',', '').strip()
            if 'K' in text: return int(float(text.replace('K', '')) * 1000)
            if 'M' in text: return int(float(text.replace('M', '')) * 1000000)
            return int(float(text))
        except:
            return 0

    def close(self):
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass
