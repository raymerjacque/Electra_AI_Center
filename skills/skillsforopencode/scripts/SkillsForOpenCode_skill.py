import os
import sys

# SkillsForOpenCode skill registration
# This script registers the cloned repository as an Electra skill

skill_dir = "/usr/share/MakuluSetup/tools/.electra/skills/SkillsForOpenCode"

# Verify skill directory exists
if not os.path.exists(skill_dir):
    print(f"Error: Skill directory not found at {skill_dir}")
    sys.exit(1)

# List skill contents to verify
print(f"Skill directory verified: {skill_dir}")
print("Contents:")
for item in os.listdir(skill_dir):
    item_path = os.path.join(skill_dir, item)
    if os.path.isdir(item_path):
        print(f"  Directory: {item}")
    else:
        print(f"  File: {item}")

print("\nSkillsForOpenCode skill is ready for use.")
print("Available via: generate_custom_skill or direct path reference")