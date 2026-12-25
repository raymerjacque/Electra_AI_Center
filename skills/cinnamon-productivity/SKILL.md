---
name: cinnamon-productivity
description: Control and automate productivity apps (gedit, Evince, Meld, etc.) on Linux Cinnamon desktop
---

# productivity Skill

## Productivity Skill

This skill provides automation and control capabilities for productivity applications on the Linux Cinnamon desktop.

### Supported Applications
- gedit (/usr/bin/gedit)
- Document Viewer (Evince /usr/bin/evince /usr/bin/xreader)
- Document Scanner (simple-scan)
- Meld (diff tool)
- Vim (/usr/bin/vim)
- Galculator (/usr/bin/galculator)
- Character Map (gucharmap)
- Sticky Notes
- Terminator (/usr/bin/terminator)

### Usage
```bash
# Open applications
gedit-open "/path/to/file.txt"
evince-open "/path/to/file.pdf"
xreader-open "/path/to/file.pdf"
meld-open "/path/to/file1.pdf" "/path/to/file2.pdf"
vim-open "/path/to/file.sh"
terminator-open

# Control operations
gedit-new  # New gedit window
gedit-close  # Close gedit

# Get status
gedit-status
evince-status
vim-status

# Text operations (gedit)
gedit-type "<text>"  # Type text into focused gedit
```

### Available Commands
- `app-open <app>` - Open specified productivity app
- `app-close <app>` - Close specified app
- `app-status <app>` - Check if app is running
- `editor-type <editor> <text>` - Type text into editor
- `editor-new <editor>` - Create new document

### Dependencies
- xdotool / wmctrl for window management
- Each app must be installed

### Example Use Cases
1. Document workflow: Open/close PDFs and text files across viewers/editors
2. Code editing: Vim commands with automation
3. Calculator: Quick galculator operations via script
