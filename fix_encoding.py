import os
import chardet

def fix_encoding(filepath):
    with open(filepath, 'rb') as f:
        raw = f.read()
        result = chardet.detect(raw)
        encoding = result['encoding']
        print(f"{filepath}: {encoding}")
        if encoding and encoding.lower() != 'utf-8':
            try:
                content = raw.decode(encoding)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"✅ Исправлен: {filepath}")
            except:
                pass

for root, dirs, files in os.walk('.'):
    for file in files:
        if file.endswith('.py'):
            fix_encoding(os.path.join(root, file))
