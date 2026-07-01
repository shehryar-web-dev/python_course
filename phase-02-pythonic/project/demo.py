# ============================================================
# URL Shortener — Demo Script
# Run: python demo.py
# ============================================================
import time
from url_shortener import URLShortener, URLNotFoundError, URLExpiredError

shortener = URLShortener(base_url="https://short.ly", logging=True)

# Shorten some URLs
code1 = shortener.shorten("https://example.com/very/long/path/to/something")
code2 = shortener.shorten("https://github.com/user/repo/blob/main/README.md")
code3 = shortener.shorten("https://docs.python.org/3/library/functools.html")

print(f"\nShortened:")
print(f"  {code1} → {shortener.short_url('https://example.com/very/long/path/to/something')}")
print(f"  {code2} → https://short.ly/{code2}")
print(f"  {code3} → https://short.ly/{code3}")

# Resolve
print(f"\nResolving {code1}:")
url = shortener.resolve(code1)
print(f"  → {url}")

# Click tracking
shortener.resolve(code1)
shortener.resolve(code1)
shortener.resolve(code2)

print(f"\nStats for {code1}:")
print(shortener.get_stats(code1))

# Top links
print(f"\nTop links:")
for link in shortener.top_links(3):
    print(f"  {link.code}: {link.click_count} clicks")

# TTL — expires in 0.1 seconds
code_temp = shortener.shorten("https://temp.example.com", ttl_seconds=0.1)
print(f"\nCreated expiring link: {code_temp}")
time.sleep(0.15)

try:
    shortener.resolve(code_temp)
except URLExpiredError as e:
    print(f"  Error: {e}")

# Cleanup
removed = shortener.cleanup_expired()
print(f"  Cleaned up {removed} expired link(s)")

# __len__ and __contains__
print(f"\nTotal active links: {len(shortener)}")
print(f"'{code1}' in shortener: {code1 in shortener}")

# Iterate all links using generator
print(f"\nAll links:")
for link in shortener.all_links():
    print(f"  {link.code}: {link.original_url[:50]}...")

print(f"\n{shortener}")
