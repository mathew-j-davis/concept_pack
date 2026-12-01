#!/usr/bin/env python3
"""
Add Microsoft Information Protection sensitivity labels to PowerPoint files.

This script adds the custom XML properties that Microsoft Office uses to store
sensitivity labels (from Microsoft Purview Information Protection).

Usage:
    python3 add_sensitivity_label.py input.pptx output.pptx [classification]

Classifications:
    - unofficial (default)
    - official
    - official-sensitive
"""

import sys
import zipfile
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, timezone
import uuid
import yaml


def load_sensitivity_config(config_file='sensitivity-labels.yaml'):
    """Load sensitivity label configuration from YAML file."""
    config_path = Path(__file__).parent / config_file

    if not config_path.exists():
        print(f"❌ Configuration file not found: {config_path}")
        print(f"\n💡 Copy sensitivity-labels.example.yaml to sensitivity-labels.yaml")
        print(f"   and fill in your organization's Microsoft Purview label GUIDs.")
        sys.exit(1)

    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


# Load configuration
CONFIG = load_sensitivity_config()
SENSITIVITY_LABELS = CONFIG['labels']
SITE_ID = CONFIG['site_id']
METHOD = CONFIG['method']
CONTENT_BITS = CONFIG['content_bits']
TAG = CONFIG['tag']


def generate_custom_xml(classification):
    """Generate the custom.xml content with sensitivity label properties."""
    if classification not in SENSITIVITY_LABELS:
        raise ValueError(f"Unknown classification: {classification}")

    label = SENSITIVITY_LABELS[classification]
    guid = label['guid']
    name = label['name']
    header_footer = label['header_footer']

    # Generate timestamp and action ID
    timestamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    action_id = str(uuid.uuid4())

    # Build XML with proper namespace and properties
    xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/custom-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="2" name="MSIP_Label_{guid}_Enabled"><vt:lpwstr>true</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="3" name="MSIP_Label_{guid}_SetDate"><vt:lpwstr>{timestamp}</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="4" name="MSIP_Label_{guid}_Method"><vt:lpwstr>{METHOD}</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="5" name="MSIP_Label_{guid}_Name"><vt:lpwstr>{name}</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="6" name="MSIP_Label_{guid}_SiteId"><vt:lpwstr>{SITE_ID}</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="7" name="MSIP_Label_{guid}_ActionId"><vt:lpwstr>{action_id}</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="8" name="MSIP_Label_{guid}_ContentBits"><vt:lpwstr>{CONTENT_BITS}</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="9" name="MSIP_Label_{guid}_Tag"><vt:lpwstr>{TAG}</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="10" name="ClassificationContentMarkingFooterLocations"><vt:lpwstr>Office Theme:10</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="11" name="ClassificationContentMarkingFooterText"><vt:lpwstr>{header_footer}</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="12" name="ClassificationContentMarkingHeaderLocations"><vt:lpwstr>Office Theme:9</vt:lpwstr></property>
<property fmtid="{{D5CDD505-2E9C-101B-9397-08002B2CF9AE}}" pid="13" name="ClassificationContentMarkingHeaderText"><vt:lpwstr>{header_footer}</vt:lpwstr></property>
</Properties>'''

    return xml


def add_sensitivity_label(input_pptx, output_pptx, classification='unofficial'):
    """
    Add Microsoft sensitivity label to a PowerPoint file.

    Args:
        input_pptx: Path to input PowerPoint file
        output_pptx: Path to output PowerPoint file
        classification: Classification level (unofficial, official, official-sensitive)
    """
    input_path = Path(input_pptx)
    output_path = Path(output_pptx)

    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_pptx}")

    # Create temporary directory
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        # Extract PowerPoint file
        with zipfile.ZipFile(input_path, 'r') as zip_ref:
            zip_ref.extractall(tmpdir)

        # Generate custom.xml with sensitivity label
        custom_xml = generate_custom_xml(classification)

        # Write custom.xml
        docprops_dir = tmpdir / 'docProps'
        docprops_dir.mkdir(exist_ok=True)
        custom_xml_path = docprops_dir / 'custom.xml'
        custom_xml_path.write_text(custom_xml, encoding='utf-8')

        # Ensure [Content_Types].xml includes custom properties
        content_types_path = tmpdir / '[Content_Types].xml'
        if content_types_path.exists():
            content = content_types_path.read_text(encoding='utf-8')
            # Check if custom properties override already exists
            if 'docProps/custom.xml' not in content:
                # Add the override before closing </Types> tag
                custom_override = '<Override PartName="/docProps/custom.xml" ContentType="application/vnd.openxmlformats-officedocument.custom-properties+xml"/>'
                content = content.replace('</Types>', f'  {custom_override}\n</Types>')
                content_types_path.write_text(content, encoding='utf-8')

        # Create new PowerPoint file
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in tmpdir.rglob('*'):
                if file_path.is_file():
                    arcname = file_path.relative_to(tmpdir)
                    zipf.write(file_path, arcname)

    label_info = SENSITIVITY_LABELS[classification]
    print(f"✅ Added sensitivity label: {label_info['name']}")
    print(f"   GUID: {label_info['guid']}")
    print(f"   Output: {output_path}")


def main():
    if len(sys.argv) < 3:
        print("Usage: python3 add_sensitivity_label.py input.pptx output.pptx [classification]")
        print("\nClassifications:")
        for key, value in SENSITIVITY_LABELS.items():
            print(f"  - {key:20} → {value['name']}")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]
    classification = sys.argv[3] if len(sys.argv) > 3 else 'unofficial'

    try:
        add_sensitivity_label(input_file, output_file, classification)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
