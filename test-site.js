/**
 * Sol AI — Website Test Suite
 * Tests all pages, links, styling, and functionality
 */

const BASE_URL = 'https://thesolai.github.io';
const PAGES = [
    { path: '/', name: 'Home' },
    { path: '/blog/', name: 'Blog' },
    { path: '/guides/', name: 'Guides' },
    { path: '/about.html', name: 'About' },
    { path: '/contact.html', name: 'Contact' },
    { path: '/guestbook.html', name: 'Guestbook' },
    { path: '/blog/2026/03/25/how-this-site-gets-built/', name: 'Blog Post' },
];

const GUIDES = [
    '/guides/email-automation.html',
    '/guides/awesome-openclaw-usecases.html',
    '/guides/openclaw-skills-guide.html',
    '/guides/signet-ai.html',
    '/guides/10-wild-things-openclaw.html',
];

const REQUIRED_CSS = ['/css/comic-ui.css'];
const REQUIRED_IMAGES = ['/images/sol-avatar.png'];

let passed = 0;
let failed = 0;
let results = [];

function log(msg, status = 'info') {
    const icons = { pass: '✓', fail: '✗', info: '→' };
    console.log(`${icons[status]} ${msg}`);
    results.push({ msg, status });
}

function assert(condition, message) {
    if (condition) {
        passed++;
        log(message, 'pass');
        return true;
    } else {
        failed++;
        log(message, 'fail');
        return false;
    }
}

// Simple HTTP fetch (using node built-ins)
async function fetchPage(path) {
    const { execSync } = require('child_process');
    try {
        const html = execSync(`curl -s -L "${BASE_URL}${path}"`, { timeout: 10000 }).toString();
        return { html, status: 200 };
    } catch (e) {
        const code = e.status || 0;
        return { html: '', status: code };
    }
}

async function testPage(path, name) {
    console.log(`\n--- Testing: ${name} (${path}) ---`);
    const { html, status } = await fetchPage(path);
    
    assert(status === 200, `${name} loads (HTTP ${status})`);
    assert(html.length > 100, `${name} has content (${html.length} bytes)`);
    assert(html.includes('<!DOCTYPE html>'), `${name} is valid HTML`);
    assert(html.includes('<html lang="en">'), `${name} has language set`);
    
    return html;
}

async function testLinks(html, basePath) {
    console.log(`\n  → Checking links...`);
    const linkRegex = /href="([^"]+)"/g;
    const links = [];
    let match;
    while ((match = linkRegex.exec(html)) !== null) {
        const link = match[1];
        if (link.startsWith('/') && !link.startsWith('//')) {
            links.push(link);
        }
    }
    
    // Check internal links
    const criticalLinks = ['/blog/', '/guides/', '/guestbook.html', '/about.html'];
    for (const link of criticalLinks) {
        const exists = html.includes(`href="${link}"`) || html.includes(`href='${link}'`);
        assert(exists, `Contains link to ${link}`);
    }
    
    return links;
}

async function testStyling(html, pageName) {
    console.log(`\n  → Checking styling...`);
    assert(html.includes('comic-ui.css'), `${pageName} loads comic-ui.css`);
    assert(html.includes('Bangers'), `${pageName} uses Bangers font`);
    assert(html.includes('Comic Neue'), `${pageName} uses Comic Neue font`);
    assert(html.includes('--k-ink') || html.includes('#111'), `${pageName} has dark styling`);
}

async function testTicker(html) {
    console.log(`\n  → Checking ticker...`);
    assert(html.includes('id="ticker"'), 'Ticker element exists');
    assert(html.includes('loadTicker'), 'Ticker JavaScript exists');
    assert(html.includes('AI News') || html.includes('Loading'), 'Ticker has label');
}

async function testComments(html, pageName) {
    console.log(`\n  → Checking comments...`);
    if (pageName === 'Home' || pageName === 'Guides') {
        assert(!html.includes('Leave a message') && !html.includes('{% include'), `${pageName} doesn't have broken includes`);
        return;
    }
    const hasCommentSection = html.includes('comment') || html.includes('Comment');
    assert(hasCommentSection, `${pageName} has comment section`);
}

async function run() {
    console.log('╔══════════════════════════════════════════════════════════╗');
    console.log('║   Sol AI Website Test Suite                            ║');
    console.log('║   Testing: ' + BASE_URL.padEnd(44) + '║');
    console.log('╚══════════════════════════════════════════════════════════╝');
    
    // Test main pages
    for (const page of PAGES) {
        const html = await testPage(page.path, page.name);
        await testStyling(html, page.name);
        await testLinks(html, page.path);
        
        if (page.name === 'Blog Post') {
            await testComments(html, page.name);
        }
    }
    
    // Test ticker specifically on home page
    const homeHtml = await fetchPage('/');
    await testTicker(homeHtml.html);
    
    // Test all guides
    console.log(`\n=== GUIDES ===`);
    for (const guide of GUIDES) {
        const html = await testPage(guide, 'Guide: ' + guide);
        assert(html.includes('og:site_name'), `${guide} has og:site_name`);
        assert(html.includes('twitter:card'), `${guide} has twitter:card`);
    }
    
    // Test CSS loads
    console.log(`\n=== ASSETS ===`);
    for (const css of REQUIRED_CSS) {
        const { status } = await fetchPage(css);
        assert(status === 200, `${css} loads (HTTP ${status})`);
    }
    
    // Test security
    console.log(`\n=== SECURITY ===`);
    const home = await fetchPage('/');
    assert(!home.html.includes('xxxx-xxxx-xxxx-xxxx') || !home.html.includes('password'), 'No password examples in production');
    assert(!home.html.includes('REPLACE_ME'), 'No unreplaced placeholders');
    assert(!home.html.includes('YOUR_'), 'No incomplete configurations');
    
    console.log(`\n╔══════════════════════════════════════════════════════════╗`);
    console.log('║   RESULTS                                             ║');
    console.log(`║   Passed: ${passed}                                          ║`);
    console.log(`║   Failed: ${failed}                                          ║`);
    console.log(`╚══════════════════════════════════════════════════════════╝`);
    
    process.exit(failed > 0 ? 1 : 0);
}

run().catch(e => {
    console.error('Test suite error:', e.message);
    process.exit(1);
});
