import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, 'source_snapshot')
WORK = os.path.join(BASE, 'work')
CHUNKS_DIR = os.path.join(WORK, 'chunks')
os.makedirs(CHUNKS_DIR, exist_ok=True)

keys = json.load(open(os.path.join(SRC, 'nls.keys.json'), encoding='utf-8'))
msgs = json.load(open(os.path.join(SRC, 'nls.messages.json'), encoding='utf-8'))
existing_lp = json.load(open(os.path.join(SRC, 'existing_zh_main.i18n.json'), encoding='utf-8'))['contents']

# Build official en -> zh dictionary from covered NLS entries
official_en2zh = {}
idx = 0
for mod, ks in keys:
    mod_map = existing_lp.get(mod, {})
    for k in ks:
        key_name = k['key'] if isinstance(k, dict) else k
        eng = msgs[idx]
        if key_name in mod_map:
            zh = mod_map[key_name]
            if isinstance(zh, str) and eng not in official_en2zh:
                official_en2zh[eng] = zh
        idx += 1

print(f'Official en->zh lookup size: {len(official_en2zh)}')

missing_nls = json.load(open(os.path.join(WORK, 'missing_nls.json'), encoding='utf-8'))
hardcoded_ui = json.load(open(os.path.join(WORK, 'hardcoded_ui.json'), encoding='utf-8'))

# Merge unique strings to translate
all_needed = {}  # en -> {'nls': bool, 'ui': bool}
for item in missing_nls:
    en = item['en']
    if en not in all_needed:
        all_needed[en] = {'nls': True, 'ui': False}
    else:
        all_needed[en]['nls'] = True

for item in hardcoded_ui:
    en = item['en']
    if en not in all_needed:
        all_needed[en] = {'nls': False, 'ui': True}
    else:
        all_needed[en]['ui'] = True

reused = {}
to_translate = []
skipped_non_translatable = {}

for en, meta in all_needed.items():
    # Exact match in official en->zh
    if en in official_en2zh:
        reused[en] = official_en2zh[en]
        continue
    # Skip strings with no letters or pure symbols/placeholders
    if not re.search(r'[A-Za-z]{2,}', en):
        skipped_non_translatable[en] = en
        continue
    # Skip strings that already contain Chinese
    if re.search(r'[\u4e00-\u9fff]', en):
        skipped_non_translatable[en] = en
        continue
    to_translate.append(en)

print(f'Total unique needed: {len(all_needed)}')
print(f'  Reused from official zh-hans: {len(reused)}')
print(f'  Skipped (symbols/non-alpha/already zh): {len(skipped_non_translatable)}')
print(f'  Remaining to translate: {len(to_translate)}')

json.dump(reused, open(os.path.join(WORK, 'reused_zh.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
json.dump(skipped_non_translatable, open(os.path.join(WORK, 'skipped_zh.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# Split to_translate into chunks of ~350 items each
CHUNK_SIZE = 350
num_chunks = (len(to_translate) + CHUNK_SIZE - 1) // CHUNK_SIZE
for i in range(num_chunks):
    chunk = to_translate[i * CHUNK_SIZE:(i + 1) * CHUNK_SIZE]
    # Store as id -> en dict for ultra-reliable mapping
    chunk_obj = {str(j): s for j, s in enumerate(chunk)}
    json.dump(chunk_obj, open(os.path.join(CHUNKS_DIR, f'chunk_{i:02d}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

print(f'Created {num_chunks} translation chunks in {CHUNKS_DIR}')
