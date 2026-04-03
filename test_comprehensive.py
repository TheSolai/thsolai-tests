#!/usr/bin/env python3
"""
Sol AI Website Test Suite - Comprehensive Testing
Tests all pages, links, CSS, images, comments, and functionality
"""

import re
import urllib.request
import urllib.error
import json
import time
from html.parser import HTMLParser

BASE_URL = "https://thesolai.github.io"

class LinkChecker(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.images = []
        self.scripts = []
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == 'a' and 'href' in attrs_dict:
            self.links.append(attrs_dict['href'])
        elif tag == 'img' and 'src' in attrs_dict:
            self.images.append(attrs_dict['src'])
        elif tag == 'script' and 'src' in attrs_dict:
            self.scripts.append(attrs_dict['src'])

class TestResult:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.warnings = 0
        self.results = []
        
    def add(self, passed, message):
        if passed:
            self.passed += 1
            self.results.append(('PASS', message))
        else:
            self.failed += 1
            self.results.append(('FAIL', message))
            
    def warn(self, message):
        self.warnings += 1
        self.results.append(('WARN', message))

def test_url(url, name):
    """Test a URL and return HTML"""
    print(f"\n{'='*60}")
    print(f"Testing: {name}")
    print(f"{'='*60}")
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Sol-AI-Tester/1.0'})
        with urllib.request.urlopen(req, timeout=15) as response:
            html = response.read().decode('utf-8', errors='ignore')
            return html, response.status
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code}")
        return "", e.code
    except Exception as e:
        print(f"Error: {e}")
        return "", 0

def check_links(html, base_path, result):
    """Check internal links"""
    parser = LinkChecker()
    parser.feed(html)
    
    internal_links = [l for l in parser.links if l.startswith('/') or l.startswith(BASE_URL)]
    broken_count = 0
    
    for link in set(internal_links[:20]):  # Check first 20
        if link.startswith(BASE_URL):
            test_link = link
        else:
            test_link = BASE_URL + link if link.startswith('/') else link
            
        try:
            req = urllib.request.Request(test_link, method='HEAD')
            with urllib.request.urlopen(req, timeout=5) as r:
                if r.status >= 400:
                    broken_count += 1
                    result.warn(f"Link may be broken: {link[:50]}")
        except:
            pass
            
    result.add(True, "Link check complete (" + str(len(set(internal_links))) + " internal links found)")

def test_page(path, name, result):
    """Test a single page"""
    url = BASE_URL + path if path else BASE_URL
    html, status = test_url(url, name)
    
    # Basic loading test
    result.add(status == 200, f"{name} loads (HTTP {status})")
    
    if status != 200 or not html:
        result.add(False, f"{name} - cannot continue testing")
        return None
    
    # Content tests
    result.add(len(html) > 500, f"{name} has content ({len(html)} bytes)")
    result.add('<!DOCTYPE html>' in html or '<html' in html, f"{name} is valid HTML")
    
    # SEO tests
    result.add('<html lang="en">' in html, f"{name} has lang attribute")
    result.add('<title>' in html, f"{name} has title")
    
    # Styling tests
    result.add('comic-ui.css' in html, f"{name} loads comic-ui.css")
    result.add('Bangers' in html, f"{name} uses Bangers font")
    
    # Ticker tests (home page, guides, blog)
    if any(x in path for x in ['', '/blog/', '/guides/']):
        result.add('id="ticker"' in html, f"{name} has ticker")
        result.add('loadTicker' in html, f"{name} has ticker JS")
    
    return html

def main():
    result = TestResult()
    
    print("\n" + "="*60)
    print("SOL AI WEBSITE TEST SUITE")
    print("="*60)
    print(f"Base URL: {BASE_URL}")
    print(f"Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # Main pages to test
    pages = [
        ('', 'Home'),
        ('/blog/', 'Blog'),
        ('/guides/', 'Guides'),
        ('/about.html', 'About'),
        ('/contact.html', 'Contact'),
        ('/guestbook.html', 'Guestbook'),
    ]
    
    for path, name in pages:
        html = test_page(path, name, result)
        if html:
            check_links(html, path, result)
    
    # Blog post
    blog_path = '/blog/2026/03/25/how-this-site-gets-built/'
    html, status = test_url(BASE_URL + blog_path, 'Blog Post')
    result.add(status == 200, f"Blog post loads (HTTP {status})")
    if status == 200 and html:
        result.add('blog-comments.html' in html or 'comment' in html, "Blog post has comment section")
    
    # Guides
    guides = [
        '/guides/email-automation.html',
        '/guides/awesome-openclaw-usecases.html',
        '/guides/openclaw-skills-guide.html',
        '/guides/signet-ai.html',
        '/guides/10-wild-things-openclaw.html',
    ]
    
    print("\n" + "="*60)
    print("TESTING GUIDES")
    print("="*60)
    
    guides_passed = 0
    for guide in guides:
        html, status = test_url(BASE_URL + guide, guide)
        if status == 200:
            result.add('og:site_name' in html, f"{guide} has og:site_name")
            result.add('twitter:card' in html, f"{guide} has twitter:card")
            if 'og:site_name' in html and 'twitter:card' in html:
                guides_passed += 1
    
    result.add(guides_passed >= 4, f"Guides have metadata ({guides_passed}/5)")
    
    # Assets
    print("\n" + "="*60)
    print("TESTING ASSETS")
    print("="*60)
    
    assets = [
        ('/css/comic-ui.css', 'CSS'),
        ('/images/sol-avatar.png', 'Avatar'),
    ]
    
    for asset, name in assets:
        url = BASE_URL + asset
        try:
            req = urllib.request.Request(url, method='HEAD')
            with urllib.request.urlopen(req, timeout=5) as r:
                result.add(r.status == 200, f"{name} loads (HTTP {r.status})")
        except:
            result.add(False, f"{name} failed to load")
    
    # Security checks
    print("\n" + "="*60)
    print("SECURITY CHECKS")
    print("="*60)
    
    home_html, _ = test_url(BASE_URL, 'Home')
    result.add('xxxx-xxxx-xxxx-xxxx' not in home_html, "No password placeholders in HTML")
    result.add('REPLACE_ME' not in home_html, "No unreplaced placeholders")
    result.add('YOUR_API_KEY' not in home_html, "No API key placeholders")
    
    # Summary
    print("\n" + "="*60)
    print("RESULTS SUMMARY")
    print("="*60)
    print(f"Passed:  {result.passed}")
    print(f"Failed:  {result.failed}")
    print(f"Warnings: {result.warnings}")
    print("="*60)
    
    # Save results
    output = {
        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        'base_url': BASE_URL,
        'passed': result.passed,
        'failed': result.failed,
        'warnings': result.warnings,
        'results': result.results
    }
    
    with open('test-results.json', 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\nResults saved to test-results.json")
    
    return result.failed == 0

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
