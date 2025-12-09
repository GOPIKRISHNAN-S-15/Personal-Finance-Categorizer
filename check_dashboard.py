"""
Script to restore dashboard.html with proper line chart implementation
"""
import os

# Read the broken file to see what we have
broken_file = 'templates/dashboard.html'
with open(broken_file, 'r', encoding='utf-8') as f:
    content = f.read()

print(f"Current file size: {len(content)} characters")
print(f"Current line count: {content.count(chr(10))}")

# Check if file has the basic structure
has_html_tag = '<html' in content
has_body_tag = '<body>' in content or '<body' in content  
has_script_tag = '<script>' in content or '<script' in content
has_closing_html = '</html>' in content

print(f"\nFile structure check:")
print(f"  Has <html>: {has_html_tag}")
print(f"  Has <body>: {has_body_tag}")
print(f"  Has <script>: {has_script_tag}")
print(f"  Has </html>: {has_closing_html}")

# Find where the corruption starts
lines = content.split('\n')
print(f"\nLast 10 lines:")
for i, line in enumerate(lines[-10:], start=len(lines)-9):
    print(f"  {i}: {line[:80]}")
