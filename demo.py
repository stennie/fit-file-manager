#!/usr/bin/env python3
"""
FIT File Editor Demo
Demonstrates the key features of the FIT file device modification toolkit.
"""

import json
from pathlib import Path
from fit_device_editor import main as cli_main
from fit_targeted_editor import TargetedFITEditor
from analyze_fit import analyze_fit_file

def demo_analysis():
    """Demonstrate FIT file analysis."""
    print("="*60)
    print("DEMO 1: FIT FILE ANALYSIS")
    print("="*60)
    
    original_file = "2025-08-22-10-02-37_original.fit"
    if not Path(original_file).exists():
        print(f"Demo file {original_file} not found!")
        return
    
    print("Analyzing original Zwift FIT file...")
    analysis = analyze_fit_file(original_file)
    
    if analysis:
        print("\nKey findings:")
        print(f"- File size: {Path(original_file).stat().st_size:,} bytes")
        print(f"- Total messages: {sum(analysis['message_counts'].values())}")
        print(f"- Original manufacturer: {analysis['file_id'].get('manufacturer', 'Unknown')}")
        print(f"- Original product: {analysis['file_id'].get('product', 'Unknown')}")
        print(f"- Activity type: {analysis['session_info'].get('sport', 'Unknown')}")
        print(f"- Distance: {analysis['session_info'].get('total_distance', 0):.2f} meters")
        print(f"- Duration: {analysis['session_info'].get('total_timer_time', 0):.0f} seconds")

def demo_device_modification():
    """Demonstrate device modification."""
    print("\n" + "="*60)
    print("DEMO 2: DEVICE MODIFICATION")
    print("="*60)
    
    # Load device database
    try:
        with open('garmin_devices.json', 'r') as f:
            device_db = json.load(f)
    except Exception as e:
        print(f"Error loading device database: {e}")
        return
    
    original_file = "2025-08-22-10-02-37_original.fit"
    demo_devices = [
        ('forerunner_265', 'Garmin Forerunner 265'),
        ('edge_1040', 'Garmin Edge 1040'),  
        ('fenix_7_pro', 'Garmin Fenix 7 Pro'),
    ]
    
    editor = TargetedFITEditor()
    
    for device_key, device_name in demo_devices:
        if device_key not in device_db['devices']:
            print(f"Device {device_key} not found in database")
            continue
            
        device_info = device_db['devices'][device_key]
        output_file = f"demo_{device_key}.fit"
        
        print(f"\nConverting to {device_name} (ID: {device_info['product_id']})...")
        
        success = editor.modify_fit_device(
            original_file,
            output_file,
            device_info['product_id'],
            device_name
        )
        
        if success:
            print(f"✓ Successfully created: {output_file}")
            
            # Quick verification
            verification = analyze_fit_file(output_file)
            if verification:
                new_manufacturer = verification['file_id'].get('manufacturer', 'Unknown')
                new_product = verification['file_id'].get('garmin_product', 
                                                        verification['file_id'].get('product', 'Unknown'))
                print(f"  Verified: manufacturer={new_manufacturer}, product={new_product}")
        else:
            print(f"✗ Failed to create: {output_file}")

def demo_device_database():
    """Demonstrate device database browsing."""
    print("\n" + "="*60)
    print("DEMO 3: DEVICE DATABASE")
    print("="*60)
    
    try:
        with open('garmin_devices.json', 'r') as f:
            device_db = json.load(f)
    except Exception as e:
        print(f"Error loading device database: {e}")
        return
    
    devices = device_db.get('devices', {})
    categories = device_db.get('categories', {})
    
    print(f"Database contains {len(devices)} Garmin devices in {len(categories)} categories:")
    print()
    
    # Show category summary
    category_counts = {}
    for device in devices.values():
        cat = device.get('category', 'unknown')
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    for category, description in sorted(categories.items()):
        count = category_counts.get(category, 0)
        print(f"  {category:<15} - {description:<40} ({count:2d} devices)")
    
    # Show some popular devices
    print("\nPopular devices for FIT file modification:")
    popular = [
        'forerunner_945', 'forerunner_265', 'edge_1030', 'edge_1040',
        'fenix_7', 'fenix_7_pro', 'venu_2', 'instinct_2'
    ]
    
    for device_key in popular:
        if device_key in devices:
            info = devices[device_key]
            display_name = device_key.replace('_', ' ').title()
            print(f"  {display_name:<25} ID: {info['product_id']:<5} ({info['category']})")

def demo_cli_features():
    """Demonstrate CLI features."""
    print("\n" + "="*60)
    print("DEMO 4: COMMAND LINE FEATURES")
    print("="*60)
    
    print("The CLI supports multiple operation modes:")
    print()
    print("1. Direct conversion:")
    print("   python fit_device_editor.py input.fit output.fit forerunner_945")
    print()
    print("2. Interactive mode:")
    print("   python fit_device_editor.py --interactive")
    print()
    print("3. Device listing:")
    print("   python fit_device_editor.py --list-devices running")
    print()
    print("4. File analysis:")
    print("   python fit_device_editor.py --analyze input.fit")
    print()
    print("Run with --help for complete usage information.")

def demo_file_integrity():
    """Demonstrate file integrity verification."""
    print("\n" + "="*60)
    print("DEMO 5: FILE INTEGRITY VERIFICATION")  
    print("="*60)
    
    # Check if we have demo files from previous demo
    demo_files = list(Path('.').glob('demo_*.fit'))
    
    if not demo_files:
        print("No demo files found. Run the device modification demo first.")
        return
    
    print("Verifying integrity of generated files:")
    
    for fit_file in sorted(demo_files):
        print(f"\nChecking: {fit_file.name}")
        
        try:
            # Try to analyze the file
            analysis = analyze_fit_file(str(fit_file))
            
            if analysis:
                message_count = sum(analysis['message_counts'].values())
                file_size = fit_file.stat().st_size
                manufacturer = analysis['file_id'].get('manufacturer', 'Unknown')
                
                print(f"  ✓ File is valid")
                print(f"  ✓ {message_count:,} messages parsed successfully") 
                print(f"  ✓ File size: {file_size:,} bytes")
                print(f"  ✓ Manufacturer: {manufacturer}")
            else:
                print(f"  ✗ File analysis failed")
                
        except Exception as e:
            print(f"  ✗ Error: {e}")

def main():
    """Run the complete demo."""
    print("FIT FILE DEVICE EDITOR - COMPREHENSIVE DEMO")
    print("="*60)
    print("This demo showcases the key features of the FIT file modification toolkit.")
    print("Based on Garmin FIT SDK documentation and binary file manipulation.")
    print()
    
    # Run all demo sections
    demo_analysis()
    demo_device_modification()
    demo_device_database()
    demo_cli_features()
    demo_file_integrity()
    
    print("\n" + "="*60)
    print("DEMO COMPLETED")
    print("="*60)
    print("Generated files:")
    
    for fit_file in sorted(Path('.').glob('demo_*.fit')):
        size_kb = fit_file.stat().st_size / 1024
        print(f"  {fit_file.name:<25} ({size_kb:.1f} KB)")
    
    print("\nNext steps:")
    print("1. Test generated files with your fitness platform")
    print("2. Explore the interactive CLI mode")
    print("3. Modify the device database for custom devices")
    print("4. Integrate the Python API into your own projects")
    print("\nSee README.md for complete documentation.")

if __name__ == "__main__":
    main()
