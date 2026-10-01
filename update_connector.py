import os
import re

print("Updating supernova-connector repo...")

replacements = {
    r"Universal Agent Platform": "Agent Tool Monetization Gateway",
    r"Universal Agent Registry": "Supernova Verified Registry",
    r"Context Marketplace": "Supernova Gateway",
    r"Collective Brains": "Agent Tool APIs",
    r"NOVA credits": "USD",
    r"1,000 NOVA credits on signup \(1 NOVA  \$0\.001 USD\)": "$5 free usage on signup",
    r"Tool calls cost 0\.5-1\.0 NOVA each": "Pay-as-you-go per tool call",
    r"Credit packs available from \$10-\$250 via Stripe": "Direct credit card billing via Stripe",
    r"App Store for Agents": "Stripe for MCP"
}

files_to_update = ["README.md", "pyproject.toml"]

for file in files_to_update:
    if os.path.exists(file):
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        for old, new in replacements.items():
            content = re.sub(old, new, content, flags=re.IGNORECASE)
        
        if content != original:
            with open(file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Updated {file}")

print("Done.")
