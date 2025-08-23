#!/usr/bin/env python3
"""
FIT Device Editor - Command Line Interface
Professional tool for modifying device information in Garmin FIT files.

Usage:
    python fit_device_editor.py [input_file] [output_file] [device_name]
    python fit_device_editor.py --interactive
    python fit_device_editor.py --list-devices [category]
    python fit_device_editor.py --analyze [file]
"""

import argparse
import sys
import json
from pathlib import Path
from fit_targeted_editor import TargetedFITEditor
from analyze_fit import analyze_fit_file

def load_device_database(json_path: str = "garmin_devices.json") -> dict:
    """Load the Garmin device database."""
    try:
        with open(json_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading device database: {e}")
        return {}

def list_devices(device_db: dict, category: str = None):
    """List available devices, optionally filtered by category."""
    devices = device_db.get('devices', {})
    categories = device_db.get('categories', {})
    
    if category and category not in categories:
        print(f"Error: Unknown category '{category}'")
        print(f"Available categories: {', '.join(categories.keys())}")
        return
    
    if category:
        print(f"\n{category.upper()} DEVICES - {categories[category]}")
        print("=" * 60)
        filtered_devices = {k: v for k, v in devices.items() if v.get('category') == category}
    else:
        print("\nALL GARMIN DEVICES")
        print("=" * 60)
        filtered_devices = devices
    
    # Group by category for better organization
    if not category:
        for cat in sorted(categories.keys()):
            cat_devices = {k: v for k, v in filtered_devices.items() if v.get('category') == cat}
            if cat_devices:
                print(f"\n{cat.upper()} ({len(cat_devices)} devices):")
                for name, info in sorted(cat_devices.items()):
                    print(f"  {name:<30} ID: {info['product_id']:<6}")
    else:
        for name, info in sorted(filtered_devices.items()):
            print(f"  {name:<30} ID: {info['product_id']:<6}")
    
    print(f"\nTotal devices: {len(filtered_devices)}")

def interactive_mode(device_db: dict):
    """Interactive device selection and file modification."""
    print("\n" + "="*60)
    print("FIT DEVICE EDITOR - INTERACTIVE MODE")
    print("="*60)
    
    # Get input file
    while True:
        input_file = input("\nEnter input FIT file path: ").strip()
        if input_file and Path(input_file).exists():
            break
        elif input_file:
            print(f"Error: File '{input_file}' not found")
        else:
            print("Please enter a file path")
    
    # Get output file
    default_output = input_file.replace('.fit', '_modified.fit')
    output_file = input(f"Enter output file path [{default_output}]: ").strip()
    if not output_file:
        output_file = default_output
    
    # Device selection
    print("\nDevice Selection:")
    print("1. Browse by category")
    print("2. Search by name")
    print("3. Enter device name directly")
    
    choice = input("Select option (1-3): ").strip()
    
    device_name = None
    product_id = None
    
    if choice == "1":
        # Browse by category
        categories = device_db.get('categories', {})
        print("\nAvailable categories:")
        cat_list = list(categories.keys())
        for i, cat in enumerate(cat_list, 1):
            count = sum(1 for d in device_db['devices'].values() if d.get('category') == cat)
            print(f"  {i:2d}. {cat:<15} ({count} devices)")
        
        try:
            cat_choice = int(input("Select category: ")) - 1
            if 0 <= cat_choice < len(cat_list):
                selected_category = cat_list[cat_choice]
                list_devices(device_db, selected_category)
                device_name = input("\nEnter device name: ").strip()
            else:
                print("Invalid selection")
                return False
        except ValueError:
            print("Invalid input")
            return False
    
    elif choice == "2":
        # Search by name
        search_term = input("Enter search term: ").lower().strip()
        matches = {k: v for k, v in device_db['devices'].items() 
                  if search_term in k.lower()}
        
        if matches:
            print(f"\nFound {len(matches)} matches:")
            for name, info in sorted(matches.items()):
                print(f"  {name:<30} ID: {info['product_id']:<6} ({info['category']})")
            device_name = input("\nEnter device name: ").strip()
        else:
            print("No matches found")
            return False
    
    elif choice == "3":
        # Direct entry
        device_name = input("Enter device name: ").strip()
    
    else:
        print("Invalid choice")
        return False
    
    # Validate device
    if device_name in device_db['devices']:
        product_id = device_db['devices'][device_name]['product_id']
        category = device_db['devices'][device_name]['category']
        
        print(f"\nSelected device:")
        print(f"  Name: {device_name}")
        print(f"  Product ID: {product_id}")
        print(f"  Category: {category}")
        
        confirm = input("\nProceed with modification? (y/N): ").lower().strip()
        if confirm != 'y':
            print("Cancelled")
            return False
    else:
        print(f"Error: Device '{device_name}' not found")
        return False
    
    # Perform modification
    editor = TargetedFITEditor()
    success = editor.modify_fit_device(
        input_file,
        output_file,
        product_id,
        device_name.replace('_', ' ').title()
    )
    
    return success

def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="FIT Device Editor - Modify device information in Garmin FIT files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python fit_device_editor.py activity.fit modified.fit forerunner_945
  python fit_device_editor.py --interactive
  python fit_device_editor.py --list-devices cycling
  python fit_device_editor.py --analyze activity.fit
        """
    )
    
    parser.add_argument('input_file', nargs='?', help='Input FIT file')
    parser.add_argument('output_file', nargs='?', help='Output FIT file')
    parser.add_argument('device_name', nargs='?', help='Target Garmin device name')
    
    parser.add_argument('--interactive', '-i', action='store_true',
                       help='Interactive mode for device selection')
    parser.add_argument('--list-devices', '-l', metavar='CATEGORY', nargs='?', const='all',
                       help='List available devices (optionally by category)')
    parser.add_argument('--analyze', '-a', metavar='FILE',
                       help='Analyze a FIT file structure')
    parser.add_argument('--database', '-d', default='garmin_devices.json',
                       help='Path to device database JSON file')
    
    args = parser.parse_args()
    
    # Load device database
    device_db = load_device_database(args.database)
    if not device_db and not args.analyze:
        print("Error: Could not load device database")
        return 1
    
    # Handle different modes
    if args.analyze:
        # Analyze mode
        if not Path(args.analyze).exists():
            print(f"Error: File '{args.analyze}' not found")
            return 1
        
        print(f"Analyzing FIT file: {args.analyze}")
        analysis = analyze_fit_file(args.analyze)
        if analysis:
            print("Analysis completed successfully")
            return 0
        else:
            print("Analysis failed")
            return 1
    
    elif args.list_devices:
        # List devices mode
        category = None if args.list_devices == 'all' else args.list_devices
        list_devices(device_db, category)
        return 0
    
    elif args.interactive:
        # Interactive mode
        success = interactive_mode(device_db)
        return 0 if success else 1
    
    elif args.input_file and args.output_file and args.device_name:
        # Command line mode
        if not Path(args.input_file).exists():
            print(f"Error: Input file '{args.input_file}' not found")
            return 1
        
        if args.device_name not in device_db['devices']:
            print(f"Error: Device '{args.device_name}' not found")
            print("Use --list-devices to see available devices")
            return 1
        
        device_info = device_db['devices'][args.device_name]
        
        editor = TargetedFITEditor()
        success = editor.modify_fit_device(
            args.input_file,
            args.output_file,
            device_info['product_id'],
            args.device_name.replace('_', ' ').title()
        )
        
        return 0 if success else 1
    
    else:
        # No valid arguments provided
        parser.print_help()
        return 1

if __name__ == "__main__":
    sys.exit(main())
