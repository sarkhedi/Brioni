"""
apply_theme.py  -  Brioni Luxury Theme + Josefin Sans (full global patch)
==========================================================================
Pass 1:  Update :root palette in every .html file that has one
Pass 2:  Ensure every .html with a <head> or <style> has Josefin Sans
Pass 3:  Replace ALL other font-family references with Josefin Sans
Pass 4:  Add Josefin Sans @import to any <style> block missing it
Pass 5:  Fix footer's own self-contained CSS tokens
"""
import os, re

TEMPLATES = r"d:\brioni\templates"

JOSEFIN_LINK = (
    '<link href="https://fonts.googleapis.com/css2?'
    'family=Josefin+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">'
)
JOSEFIN_IMPORT_LINE = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Josefin+Sans:wght@300;400;500;600;700&display=swap');\n"
)
JOSEFIN_FAMILY = "'Josefin Sans', sans-serif"

# ─── New colour palette ─────────────────────────────────────────────────────
NEW_ROOT = """\
        :root {
            /* Brioni Italian Luxury - Quiet Elegance Palette */
            --bg-color:      #FFFFFF;   /* Pure White primary background      */
            --section-alt:   #F5F2EE;   /* Warm Cream alternate sections       */
            --text-color:    #1A1A1A;   /* Near Black primary text             */
            --text-muted:    #6B6560;   /* Warm Muted Gray secondary text      */
            --accent-color:  #D0C8BE;   /* Soft Greige borders and accents     */
            --button-bg:     #1A1A1A;   /* Dark button background              */
            --button-text:   #FFFFFF;   /* White button text                   */
            --button-hover:  #2C2825;   /* Deep Warm Brown-Black hover         */
            --card-bg:       #FFFFFF;   /* Card backgrounds                    */
            --border-color:  #E8E2DB;   /* Hairline border very light greige   */
            --header-bg:     #FFFFFF;   /* Header background pure white        */
            --header-text:   #1A1A1A;   /* Header text near black              */
            --input-bg:      #FFFFFF;

            /* Legacy aliases for backward compatibility */
            --charcoal:      #1A1A1A;
            --gold:          #D0C8BE;
            --off-white:     #F5F2EE;
            --white:         #FFFFFF;

            /* Typography */
            --font-main:     'Josefin Sans', sans-serif;
        }"""

# ─── Regexes ────────────────────────────────────────────────────────────────
re_root    = re.compile(r"[ \t]*:root\s*\{[^}]+\}", re.MULTILINE)
re_import  = re.compile(
    r"@import url\(['\"]https://fonts\.googleapis\.com/css2\?[^'\"]+['\"][ ]?\);",
    re.IGNORECASE
)
re_link    = re.compile(
    r"<link[^>]+fonts\.googleapis\.com/css2\?family=[^>]+>",
    re.IGNORECASE | re.DOTALL
)
# Matches any font-family declaration that is NOT already Josefin Sans
re_fontfam = re.compile(
    r"(font-family\s*:\s*)"
    r"(?!'Josefin Sans')"       # not already Josefin
    r"[^;{]+;",                 # rest of the declaration
    re.IGNORECASE
)
re_style_open = re.compile(r"<style[^>]*>", re.IGNORECASE)
re_josefin_present = re.compile(r"Josefin", re.IGNORECASE)


def needs_josefin(content):
    return not re_josefin_present.search(content)


def patch_file(content: str) -> tuple[str, bool]:
    original = content
    changed = False

    # 1. :root palette
    new = re_root.sub(NEW_ROOT, content)
    if new != content:
        content = new
        changed = True

    # 2. Replace Google Fonts <link> with Josefin
    new = re_link.sub(JOSEFIN_LINK, content)
    if new != content:
        content = new
        changed = True

    # 3. Replace @import with Josefin
    new = re_import.sub(
        f"@import url('https://fonts.googleapis.com/css2?family=Josefin+Sans:wght@300;400;500;600;700&display=swap');",
        content
    )
    if new != content:
        content = new
        changed = True

    # 4. Replace every non-Josefin font-family declaration
    def repl_font(m):
        return m.group(1) + f"{JOSEFIN_FAMILY};"
    new = re_fontfam.sub(repl_font, content)
    if new != content:
        content = new
        changed = True

    # 5. If file has a <style> block but still no Josefin, inject import
    if re_style_open.search(content) and needs_josefin(content):
        new = re_style_open.sub(
            lambda m: m.group(0) + "\n        " + JOSEFIN_IMPORT_LINE.strip() + "\n",
            content,
            count=1
        )
        if new != content:
            content = new
            changed = True

    return content, changed


# ─── Walk templates ─────────────────────────────────────────────────────────
total = 0
for dirpath, _, files in os.walk(TEMPLATES):
    for fname in files:
        if not fname.endswith(".html"):
            continue
        path = os.path.join(dirpath, fname)
        rel  = os.path.relpath(path, TEMPLATES)
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        new_content, changed = patch_file(content)
        if changed:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new_content)
            total += 1
            print(f"  [PATCHED] {rel}")

print(f"\n[DONE]  {total} file(s) patched with Josefin Sans + Luxury Palette.")

# ─── Verification pass ───────────────────────────────────────────────────────
print("\n--- Verification ---")
missing_josefin = []
for dirpath, _, files in os.walk(TEMPLATES):
    for fname in files:
        if not fname.endswith(".html"):
            continue
        path = os.path.join(dirpath, fname)
        rel  = os.path.relpath(path, TEMPLATES)
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        if re.search(r"font-family\s*:", content, re.I) and needs_josefin(content):
            missing_josefin.append(rel)

if missing_josefin:
    print("  [WARNING] Still missing Josefin Sans:")
    for f in missing_josefin:
        print(f"    {f}")
else:
    print("  [OK] Josefin Sans confirmed in ALL files that declare font-family.")
