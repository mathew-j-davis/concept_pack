# Concept Pack

Table-based architecture diagram generator. Write clean YAML table definitions and generate beautifully formatted architecture diagrams.

## Overview

Concept Pack provides an intuitive table-based approach to creating architecture diagrams. Instead of positioning each element manually, you define your architecture as nested tables with rows and columns. The generator handles all the positioning, spacing, and layout automatically.

## Features

- **Table-based layout** - Intuitive rows and columns structure
- **Nested tables** - Create complex layouts with recursive nesting
- **Auto-sizing** - Automatic height and width calculations
- **Variable spacing** - Control gaps between elements at multiple levels
- **Background colors** - Add backgrounds to entire rows or columns
- **Gradient colors** - Smooth color transitions across layers
- **Icon support** - Embed SVG icons in cells with dual layout modes
- **Style system** - Reusable color schemes and typography

## Installation

No build required - runs directly with Python 3:

```bash
git clone https://github.com/mathew-j-davis/concept_pack.git
cd concept_pack
```

Requirements:
- Python 3.7+
- PyYAML (usually pre-installed)

## Quick Start

### 1. Create a table definition

```yaml
# architecture.yaml
table:
  width: 46.6
  height: 20.0
  spacing: 0.1
  
  rows:
    - height: auto
      columns:
        # Users column
        - width: 8.0
          cells_stack:
            - label: "USERS"
              style: header
              height: 2.0
            - label: "Customers"
              height: auto
            - label: "Staff"
              height: auto

        # Application layers
        - width: auto
          table:
            column_widths: [8.0, auto]
            rows:
              # Presentation Layer
              - height: auto
                columns:
                  - cell:
                      label: "PRESENTATION"
                      style: header
                  - table:
                      rows:
                        - height: auto
                          columns:
                            - cell:
                                label: "Web UI"
                            - cell:
                                label: "Mobile App"
                            - cell:
                                label: "API Gateway"
```

### 2. Generate the diagram

```bash
python3 table-to-diagram.py architecture.yaml output.yaml
```

This produces a positioned YAML file ready for boxesandarrows.

### 3. Render to SVG

```bash
# Requires boxesandarrows (https://github.com/mathew-j-davis/boxesandarrows)
node ../boxesandarrows/src/index.js -y output.yaml -r svg -o diagram
```

Creates `diagram.svg` - a beautiful architecture diagram!

## Key Concepts

### cells_stack vs table

**cells_stack** - Simple vertical stack (1D):
```yaml
cells_stack:
  - label: "Header"
    height: 2.0
  - label: "Item 1"
    height: auto
  - label: "Item 2"
    height: auto
```

**table** - Rows and columns (2D):
```yaml
table:
  rows:
    - height: auto
      columns:
        - width: 8.0
          cell: { label: "Left" }
        - width: auto
          cell: { label: "Right" }
```

### Auto-sizing

Use `auto` for dynamic sizing:

```yaml
# Fixed width, auto height
- width: 8.0
  height: auto

# Auto width fills remaining space
- width: auto
  height: 5.0
```

### Spacing

Control gaps at multiple levels:

```yaml
table:
  spacing: 0.1  # Default for whole table
  rows:
    - spacing: 0.5  # Override for this row
      columns:
        - spacing: 0.2  # Override for this column
```

### Backgrounds

Add colored backgrounds to rows or columns:

```yaml
columns:
  - width: 8.0
    background: dark_navy_bg  # Style name from config
    cells_stack: [...]
```

### Icons

Add icons to cells with automatic layout:

```yaml
# Regular cell: icon at top, text below
- cell:
    label: "Web UI"
    icon: "icons/web.svg"

# Header cell: icon on left, text centered
- cell:
    label: "PRESENTATION"
    style: header
    icon: "icons/presentation.svg"
```

## Style Configuration

Create a config file for colors and styles:

```yaml
# diagram-config.yaml
colors:
  header: '#1F4A70'
  default: '#2E5C8A'
  foundation: '#7FA8C9'
  dark_navy_bg: '#1A2332'

styles:
  font_size: 18
  font_weight: 500
  font_family: 'Arial, sans-serif'
  
  header:
    font_size: 20
    font_weight: 700
    fill: '#1F4A70'
    textcolor: '#FFFFFF'
```

Pass it to the generator:

```bash
python3 table-to-diagram.py \
  architecture.yaml \
  output.yaml \
  --config diagram-config.yaml
```

## PowerPoint Generation

The system includes a PowerPoint generator that creates presentations from markdown content with Microsoft Information Protection sensitivity labels.

### Title Slide Metadata

Add metadata fields to your markdown file frontmatter:

```markdown
# Your Presentation
slide-type:: title-slide
title:: Your Presentation Title
subtitle:: Your Subtitle
author:: Your Name
date:: 2024-11-27
data-classification:: Official
```

The `data-classification` field appears in the bottom right corner of the title slide for user visibility.

### Generate PowerPoint

```bash
# Step 1: Generate presentation from markdown
python3 generate-concept-pack-v4-dynamic-fixed.py \
  content.md \
  output.pptx \
  template-config-v4.yaml

# Step 2: Add Microsoft sensitivity label metadata
python3 add_sensitivity_label.py \
  output.pptx \
  output.pptx \
  official
```

### Microsoft Sensitivity Labels

The `add_sensitivity_label.py` script adds proper Microsoft Information Protection metadata to PowerPoint files. This metadata is stored in the file's custom XML properties and is recognized by Microsoft Office.

**Setup (First Time):**

1. Copy the example configuration:
   ```bash
   cp sensitivity-labels.example.yaml sensitivity-labels.yaml
   ```

2. Find your organization's label GUIDs:
   - Apply sensitivity labels to test PowerPoint files in Microsoft Office
   - Extract the .pptx file (it's a ZIP archive): `unzip test.pptx -d test/`
   - Look in `test/docProps/custom.xml` for `MSIP_Label_{GUID}_Name` properties
   - Copy the GUIDs for each classification level

3. Edit `sensitivity-labels.yaml` with your organization's values:
   ```yaml
   site_id: "your-site-id-here"
   labels:
     official:
       guid: "your-guid-here"
       name: "OFFICIAL"
       header_footer: "OFFICIAL"
   ```

**Available Classifications:**
- `unofficial` - UNOFFICIAL classification
- `official` - OFFICIAL classification (default government business)
- `official-sensitive` - OFFICIAL: Sensitive classification

Add more classifications by editing `sensitivity-labels.yaml`.

**What It Does:**
- Adds `MSIP_Label_*` custom properties with organization-specific GUIDs
- Sets proper header/footer marking text
- Includes timestamp, site ID, and other Microsoft Purview metadata
- File will show sensitivity label in Microsoft Office applications

**Usage:**
```bash
# Add OFFICIAL label
python3 add_sensitivity_label.py input.pptx output.pptx official

# Add OFFICIAL: Sensitive label
python3 add_sensitivity_label.py input.pptx output.pptx official-sensitive

# Add UNOFFICIAL label (or omit for default)
python3 add_sensitivity_label.py input.pptx output.pptx unofficial
```

**Note:** `sensitivity-labels.yaml` is in .gitignore and contains organization-specific GUIDs that should not be committed to public repositories.

## Documentation

- **[ADVANCED-FEATURES.md](ADVANCED-FEATURES.md)** - Backgrounds, gradients, variable spacing
- **[STYLING-GUIDE.md](STYLING-GUIDE.md)** - Color schemes and typography
- **[MARKDOWN-SUPPORT.md](MARKDOWN-SUPPORT.md)** - Markdown to PowerPoint (legacy)
- **[IMAGE-SIZING.md](IMAGE-SIZING.md)** - Working with images

## Complete Example

See [../example_architecture_template/](../example_architecture_template/) for a complete working project with:
- Build automation
- Icon library
- PNG generation
- Live-reload development

## Integration with BoxesAndArrows

Concept Pack generates YAML that boxesandarrows understands:

```bash
# Option 1: Two-step process
python3 ../concept_pack/table-to-diagram.py diagram.yaml positioned.yaml
node ../boxesandarrows/src/index.js -y positioned.yaml -r svg -o output

# Option 2: One-liner with shell
python3 ../concept_pack/table-to-diagram.py diagram.yaml positioned.yaml && \
  node ../boxesandarrows/src/index.js -y positioned.yaml -r svg -o output
```

## Command Line Options

```bash
python3 table-to-diagram.py <input.yaml> <output.yaml> [options]

Options:
  --config <file>    Style configuration file
  --help            Show help message
```

## Examples

### Three-tier Architecture
```yaml
rows:
  - columns:
      - { label: "Users" }
      - table:
          rows:
            - { label: "Frontend" }
            - { label: "Backend" }
            - { label: "Database" }
      - { label: "External" }
```

### Microservices
```yaml
rows:
  - columns:
      - cells_stack:
          - { label: "API Gateway" }
          - { label: "Service Mesh" }
      - table:
          column_widths: [auto, auto, auto]
          rows:
            - columns:
                - { label: "Service A" }
                - { label: "Service B" }
                - { label: "Service C" }
```

## Troubleshooting

### "Module not found: yaml"
Install PyYAML:
```bash
pip3 install pyyaml
```

### "Invalid YAML syntax"
Check your YAML indentation - must be consistent (2 or 4 spaces).

### "Width/height too small"
Make sure your table dimensions accommodate all content with spacing.

### Icons not showing
Make sure icon paths start with `./` or are absolute:
```yaml
icon: "./icons/icon.svg"  # ✅ Correct
icon: "icons/icon.svg"    # ❌ Won't work
```

## Related Projects

- **[boxesandarrows](https://github.com/mathew-j-davis/boxesandarrows)** - SVG rendering engine
- **[boxwatcher](https://github.com/mathew-j-davis/boxwatcher)** - Build automation
- **[example template](https://github.com/mathew-j-davis/architecture-diagram-template)** - Starter project

## License

MIT

## Contributing

Issues and pull requests welcome!
