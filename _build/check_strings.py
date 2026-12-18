"""Check a translated strings file against en.json.
Usage: python3 _build/check_strings.py de [fr ...]"""
import json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
en = json.load(open(os.path.join(HERE, 'strings', 'en.json'), encoding='utf-8'))
# English text that may legitimately stay in every language (names, in-game English UI labels).
ALLOWED = ["Settings &gt; More &gt; Privacy &gt; Notifications", "Settings &gt; More &gt; Privacy",
           "Restore purchases", "Google ad options", "Campaign measurement", "No Ads", "Continue",
           "Pati Coins", "Pati Coin", "Cat Jam 3D", "Google AdMob", "Google Firebase", "Firebase Analytics",
           "Firebase Crashlytics", "Firebase Remote Config", "User Messaging Platform", "App Tracking Transparency",
           "Google Play", "Apple App Store", "App Store", "Apple ID", "Google LLC", "Tenjin, Inc.", "RevenueCat, Inc.",
           "Android Advertising ID", "SKAdNetwork", "Allow tracking", "Standard End User License Agreement",
           "Google Play Terms of Service", "Remote Config", "Crashlytics", "AdMob", "Firebase", "RevenueCat",
           "Tenjin", "Google", "Apple", "Android", "iPhone", "iOS", "IDFA", "UMP", "GDPR", "KVKK", "USA", "OS"]
TAG = re.compile(r'<(/?)(\w+)([^>]*)>')
def tags(s): return [(m.group(1), m.group(2)) for m in TAG.finditer(s)]
def hrefs(s): return sorted(re.findall(r'href="([^"]*)"', s))
def residue(s):
    t = TAG.sub(' ', s)
    for a in ALLOWED: t = t.replace(a, ' ')
    t = re.sub(r'https?://\S+|[\w.]+\.(com|html)\S*|\S+@\S+', ' ', t)
    words = [w for w in re.findall(r"[^\W\d_]+", t) if w.isascii()]
    common = set("the and you your with from this that which when where while are not our can any will they their these those only after before about would should have has been does into than then there".split())
    hits = [w for w in words if w.lower() in common]
    return hits
def check(lang):
    p = os.path.join(HERE, 'strings', f'{lang}.json')
    d = json.load(open(p, encoding='utf-8'))
    errs = []
    if set(d) != set(en): errs.append(f'keys differ: missing={sorted(set(en)-set(d))} extra={sorted(set(d)-set(en))}')
    for k, v in en.items():
        if k not in d: continue
        t = d[k]
        if not isinstance(t, str) or not t.strip(): errs.append(f'{k}: empty'); continue
        if sorted(tags(t)) != sorted(tags(v)): errs.append(f'{k}: tags differ {tags(t)} vs {tags(v)}')
        if hrefs(t) != hrefs(v): errs.append(f'{k}: hrefs differ {hrefs(t)} vs {hrefs(v)}')
        for ph in re.findall(r'\{\w+\}', v):
            if ph not in t: errs.append(f'{k}: missing placeholder {ph}')
        if 'cankrs@gmail.com' in v and v.count('cankrs@gmail.com') != t.count('cankrs@gmail.com'): errs.append(f'{k}: email count')
        if re.search(r'(?<!&gt)(?<!&lt)(?<!&amp)(?<!&quot);?<(?![/a-z])', t): errs.append(f'{k}: stray <')
        if lang != 'en':
            r = residue(t)
            if len(r) >= 2: errs.append(f'{k}: possible untranslated English: {r[:8]}')
            if t == v and k not in ('index.links',): 
                if residue(v) or len(v) > 25: errs.append(f'{k}: identical to English')
        for num in re.findall(r'\d+', re.sub(r'<[^>]*>|https?://\S+', '', v)):
            if num not in re.sub(r'<[^>]*>', '', t) and lang not in ('ar','hi','th','ja','zh-Hans','zh-Hant','ko'):
                errs.append(f'{k}: number {num} missing')
    return errs
if __name__ == '__main__':
    bad = 0
    for lang in sys.argv[1:]:
        e = check(lang)
        print(f'{lang}: {"OK" if not e else str(len(e))+" problem(s)"}')
        for x in e: print('   ', x)
        bad += len(e)
    sys.exit(1 if bad else 0)
