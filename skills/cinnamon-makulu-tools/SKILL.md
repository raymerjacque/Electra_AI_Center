---
name: cinnamon-makulu-tools
description: Control and automate MakuluLinux AI-OS custom tools and utilities
---

# makulu-tools Skill

## MakuluLinux Tools Skill

This skill provides automation and control capabilities for MakuluLinux AI-OS custom tools and utilities.

### Supported Applications
- AI-Image-Generator (/usr/share/MakuluSetup/tools/image-gen.bin)
- AI Manager (/usr/share/MakuluSetup/tools/manager.bin)
- Electra-AI Editor (editor.bin)
- Makulu StoryBoard (/usr/bin/makululinux-storyblocks.bin)
- MakuluLinux-AI-TV-Viewer (makulu-tv-viewer)
- Makulu World Monitor (/usr/lib/makulu-world-monitor/makulu-desktop/makulu-world-monitor)
- Backup Tool (mintbackup)
- Antigravity (AppImage: Antigravity-x86_64.AppImage)
- CoreCtrl (corectrl) - GPU management
- GPU Manager (lact) - NVIDIA/AMD GPU tool
- Rea (rea-app) - audio/utility tool
- Pix (pix) - image tool
- CadCraft (cadcraft) - CAD tool
- DeckCraft (deckcraft) - deck building tool
- DesignCraft (designcraft) - design tool
- EffectsCraft (effectcraft) - effects tool
- FilmCraft (/usr/share/filmcraft/filmcraft) - film tool
- GridCraft (/usr/share/gridcraft/gridcraft) - grid tool
- PDFCraft (/usr/share/pdfcraft/pdfcraft) - PDF tool
- SoundCraft (/usr/share/soundcraft/soundcraft) - sound tool
- WordCraft (/usr/share/wordcraft/wordcraft) - word tool

### Usage
```bash
# AI tools
ai-image-generator-open  # Open AI image generator
ai-manager-open  # Open AI manager
ai-editor-open  # Open Electra AI editor

# Makulu tools
makulu-storyboard-open  # Open story blocks
makulu-tv-viewer-open  # Open AI TV viewer
makulu-world-monitor-open  # Open world monitor

# Backup and utilities
mintbackup-open  # Open backup tool
corectrl-open  # Open GPU control
lact-open  # Open GPU manager

# Creative tools
cadcraft-open  # Open CAD
deckcraft-open  # Open deck builder
designcraft-open  # Open design tool
effectscraft-open  # Open effects tool
filmcraft-open  # Open film tool
gridcraft-open  # Open grid tool
pdfcraft-open  # Open PDF tool
soundcraft-open  # Open sound tool
wordcraft-open  # Open word tool

# Get status
app-status <app-name>
```

### Available Commands
- `app-open <app>` - Open specified Makulu tool
- `app-close <app>` - Close specified app
- `app-status <app>` - Check if app is running
- `ai-generate <type>` - Generate AI content (image, text, etc.)
- `backup-run` - Run backup operation

### Dependencies
- Each Makulu tool must be installed (most come pre-installed with AI-OS)
- Some tools are .bin AppImages or custom scripts

### Example Use Cases
1. AI workflow: Chain image generation, editing, and export
2. System monitoring: Quick access to world monitor and GPU tools
3. Creative pipeline: Design → craft → export workflow
