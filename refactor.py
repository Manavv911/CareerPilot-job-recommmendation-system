import os

replacements = {
    "glass-card": "theme-panel",
    "hero-card-premium": "hero-panel",
    "premium-feature-card": "feature-card",
    "premium-feature-panel": "feature-panel",
    "premium-cta-panel": "cta-panel",
    "cyber-glitch": "text-glitch",
    "btn-premium-gradient": "btn-primary-action",
    "btn-gradient": "btn-secondary-action",
    "btn-white-premium": "btn-outline-action",
    "btn-premium-glass": "btn-transparent-action",
    "ambient-blob": "bg-splatter",
    "blob-1": "splatter-1",
    "blob-2": "splatter-2",
    "blob-3": "splatter-3",
    "aurora-border": "animated-border"
}

target_dirs = [
    r"c:\Users\manav\ZCodeProject\job-recommendation-system\templates",
    r"c:\Users\manav\ZCodeProject\job-recommendation-system\static\css",
    r"c:\Users\manav\ZCodeProject\job-recommendation-system\static\js"
]

extensions = [".html", ".css", ".js"]

count = 0
for d in target_dirs:
    for root, dirs, files in os.walk(d):
        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                    
                    new_content = content
                    for old_class, new_class in replacements.items():
                        new_content = new_content.replace(old_class, new_class)
                    
                    if new_content != content:
                        with open(path, "w", encoding="utf-8") as f:
                            f.write(new_content)
                        print(f"Refactored {path}")
                        count += 1
                except Exception as e:
                    print(f"Error processing {path}: {e}")

print(f"Finished. Modified {count} files.")
