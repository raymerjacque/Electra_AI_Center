---
name: cinnamon-document-to-presentation
description: Automates the conversion of structured Markdown content into professional PowerPoint (.pptx) files using a dedicated Python automation script.
triggers: ["utwórz prezentację", "zrób pptx", "konwertuj markdown na prezentację", "generowanie slajdów"]
---

# Document to Presentation Automation

## Overview
This skill provides a standardized way to convert Markdown-based lecture notes or reports into `.pptx` slide decks. It handles the logic of parsing Markdown headers and lists to generate structured slides, ensuring rapid document production.

## Proven Procedure
1. **Dependencies**: Ensure `python3-pip` is installed and the `python-pptx` library is available:
   ```bash
   pip install python-pptx
   ```
2. **Template Usage**: Utilize the `make_pptx.py` script located in the workspace.
3. **Execution**:
   - Save your content in a Markdown file (`.md`).
   - Run the script pointing to your file:
     ```bash
     python3 /home/chorus/workspace/make_pptx.py /path/to/content.md /home/chorus/Pulpit/output.pptx
     ```
4. **Customization**: The script maps H1 headers as slide titles and bullet points as slide content.

## Pitfalls & Troubleshooting
* **Markdown Formatting**: Ensure the source Markdown file uses standard `#` for titles and `*` or `-` for bullet points; irregular nesting may cause slide generation errors.
* **Missing Library**: If the script fails to run, verify that `python-pptx` is installed for the user environment: `pip install --user python-pptx`.
* **PowerPoint Compatibility**: The generated files use standard `python-pptx` structures compatible with LibreOffice Impress, MS PowerPoint, and WPS Office. If formatting is lost, verify the target viewer is updated.
