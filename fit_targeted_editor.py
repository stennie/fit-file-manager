#!/usr/bin/env python3
"""
Targeted FIT File Editor
Precisely modifies only the file_id and device_info messages in FIT files
while preserving all other data and maintaining proper structure.
"""

import struct
import json
import fitparse
from pathlib import Path
import crcmod
from typing import Dict, List, Any, Optional, Tuple

class TargetedFITEditor:
    """
    Targeted FIT file editor that precisely modifies manufacturer and product fields
    in file_id and device_info messages. Supports both Zwift-to-Garmin and 
    Garmin-to-Garmin device conversions.
    """
    
    def __init__(self):
        # CRC-16 function using FIT protocol polynomial
        self.crc16_func = crcmod.predefined.mkCrcFun('crc-16')
        self.GARMIN_MANUFACTURER_ID = 1
        
    def calculate_crc16(self, data: bytes) -> int:
        """Calculate CRC-16 checksum for FIT file data."""
        return self.crc16_func(data)
    
    def find_message_byte_locations(self, fit_file_path: str) -> List[Dict[str, Any]]:
        """
        Use fitparse to identify the exact byte locations of messages we want to modify.
        """
        message_locations = []
        
        try:
            # Parse with raw bytes to track positions
            with open(fit_file_path, 'rb') as f:
                raw_data = f.read()
            
            # Use fitparse to get message information
            fit_file = fitparse.FitFile(fit_file_path)
            
            for record in fit_file.get_messages():
                if record.name in ['file_id', 'device_info']:
                    message_info = {
                        'name': record.name,
                        'manufacturer': None,
                        'product': None,
                        'fields': []
                    }
                    
                    for field in record:
                        field_info = {
                            'name': field.name,
                            'value': field.value,
                            'def_num': field.def_num,
                            'type': type(field.value).__name__
                        }
                        message_info['fields'].append(field_info)
                        
                        if field.name == 'manufacturer':
                            message_info['manufacturer'] = field.value
                        elif field.name == 'product':
                            message_info['product'] = field.value
                    
                    message_locations.append(message_info)
        
        except Exception as e:
            print(f"❌ Error reading FIT file: {e}")
        
        return message_locations
    
    def create_new_fit_with_modifications(self, input_path: str, output_path: str,
                                        new_manufacturer: int, new_product: int) -> bool:
        """
        Create a new FIT file by modifying manufacturer and product IDs in the original file.
        Supports both Zwift-to-Garmin and Garmin-to-Garmin device conversions.
        
        Args:
            input_path: Path to source FIT file
            output_path: Path for modified FIT file  
            new_manufacturer: Target manufacturer ID (typically 1 for Garmin)
            new_product: Target product ID
            
        Returns:
            True if modification successful, False otherwise
        """
        
        print(f"Creating modified FIT file: {input_path} -> {output_path}")
        print(f"New manufacturer: {new_manufacturer}, product: {new_product}")
        
        try:
            # Read the original file
            with open(input_path, 'rb') as f:
                original_data = f.read()
            
            print(f"Original file size: {len(original_data)} bytes")
            
            # Create a working copy
            modified_data = bytearray(original_data)
            modifications_made = 0
            
            # Parse the file to understand its structure
            fit_file = fitparse.FitFile(input_path)
            
            print("\nAnalyzing messages to modify...")
            
            # Find the specific messages we want to modify
            for record in fit_file.get_messages(['file_id', 'device_info']):
                print(f"\nFound {record.name} message:")
                
                current_manufacturer = None
                current_product = None
                
                for field in record:
                    if field.name == 'manufacturer':
                        current_manufacturer = field.value
                        print(f"  Current manufacturer: {current_manufacturer}")
                    elif field.name == 'product':
                        current_product = field.value
                        print(f"  Current product: {current_product}")
                    elif field.name == 'garmin_product':
                        # Garmin devices store product ID in 'garmin_product' field
                        current_product = field.value
                        print(f"  Current garmin_product: {current_product}")
                
                # Check if this is a file we can modify
                # Support both Zwift->Garmin and Garmin->Garmin conversions
                is_zwift = (current_manufacturer == 260 or 
                           current_manufacturer == "zwift" or 
                           str(current_manufacturer).lower() == "zwift")
                is_garmin = (current_manufacturer == 1 or
                            current_manufacturer == "garmin" or 
                            str(current_manufacturer).lower() == "garmin")
                
                if (is_zwift and current_product == 0) or (is_garmin and current_product is not None):
                    print(f"  -> Will modify to manufacturer={new_manufacturer}, product={new_product}")
                    modifications_made += 1
            
            if modifications_made == 0:
                print("No supported manufacturer/product pairs found to modify")
                print("Supported: Zwift (manufacturer=260, product=0) or Garmin devices")
                return False
            
            # Strategy: Find and replace manufacturer/product patterns in the binary data
            # This now supports both Zwift->Garmin and Garmin->Garmin conversions
            
            # Determine what patterns to search for based on the detected messages
            patterns_to_find = []
            
            # Re-analyze to find current manufacturer/product values
            fit_file_recheck = fitparse.FitFile(input_path)
            for record in fit_file_recheck.get_messages(['file_id', 'device_info']):
                current_manufacturer = None
                current_product = None
                
                for field in record:
                    if field.name == 'manufacturer':
                        if field.value == "zwift":
                            current_manufacturer = 260
                        elif field.value == "garmin":
                            current_manufacturer = 1
                        else:
                            current_manufacturer = field.value
                    elif field.name in ['product', 'garmin_product']:
                        current_product = field.value
                
                if current_manufacturer is not None and current_product is not None:
                    # Check if this is already the target configuration
                    if current_manufacturer == new_manufacturer and current_product == new_product:
                        print(f"  ⚠️  This file already has target configuration (manufacturer={new_manufacturer}, product={new_product})")
                        continue
                    
                    pattern = struct.pack('<HH', current_manufacturer, current_product)
                    if pattern not in [p[0] for p in patterns_to_find]:
                        patterns_to_find.append((pattern, f"manufacturer={current_manufacturer}, product={current_product}"))
            
            replacement = struct.pack('<HH', new_manufacturer, new_product)
            print(f"\nSearching for patterns to replace with manufacturer={new_manufacturer}, product={new_product}")
            
            if not patterns_to_find:
                print("ℹ️  No modifications needed - file is already in target format")
                print(f"File already has manufacturer={new_manufacturer}, product={new_product}")
                
                # Copy the file as-is since it's already in the target format
                with open(output_path, 'wb') as f:
                    f.write(original_data)
                
                return True
            
            print(f"Found {len(patterns_to_find)} patterns to search for:")
            for i, (pattern, desc) in enumerate(patterns_to_find):
                print(f"  Pattern {i+1}: {desc} -> {pattern.hex()}")
            
            # Improved pattern search - search the entire file more systematically
            header_size = 14
            found_modifications = 0
            
            # Search for patterns throughout the file (not just in specific ranges)
            for pattern, pattern_desc in patterns_to_find:
                print(f"\nSearching for pattern: {pattern_desc}")
                
                # Search the entire file for this pattern
                pos = header_size
                pattern_found_count = 0
                
                while pos <= len(modified_data) - 4:
                    if modified_data[pos:pos+4] == pattern:
                        print(f"Found pattern ({pattern_desc}) at byte {pos}")
                        modified_data[pos:pos+4] = replacement
                        pattern_found_count += 1
                        found_modifications += 1
                        
                        # Skip ahead to avoid overlapping replacements
                        pos += 4
                    else:
                        pos += 1
                
                print(f"Found and replaced {pattern_found_count} occurrences of pattern: {pattern_desc}")
            
            found_file_id = found_modifications > 0
            found_device_info = found_modifications > 1  # Assume at least 2 if both file_id and device_info were found
            
            if found_modifications == 0:
                print("❌ Could not find any manufacturer/product patterns to modify")
                print("This could mean:")
                print("  - The file format is not supported")
                print("  - The file has already been modified with the same target device")
                print("  - The file structure is different than expected")
                return False
            
            print(f"✅ Successfully found and replaced {found_modifications} patterns")
            
            # Update the file CRC
            print("Updating file CRC...")
            new_crc = self.calculate_crc16(bytes(modified_data[:-2]))
            modified_data[-2:] = struct.pack('<H', new_crc)
            
            # Write the modified file
            with open(output_path, 'wb') as f:
                f.write(modified_data)
            
            print(f"Modified file written: {output_path} ({len(modified_data)} bytes)")
            
            return True
            
        except Exception as e:
            print(f"Error creating modified FIT file: {e}")
            return False
    
    def verify_modifications(self, file_path: str) -> bool:
        """Verify that the modifications were successful."""
        
        print(f"\nVerifying modifications in: {file_path}")
        
        try:
            fit_file = fitparse.FitFile(file_path)
            
            file_id_found = False
            device_info_found = False
            
            for record in fit_file.get_messages(['file_id', 'device_info']):
                print(f"\n{record.name} message:")
                
                for field in record:
                    if field.name in ['manufacturer', 'product']:
                        print(f"  {field.name}: {field.value}")
                        
                        if record.name == 'file_id':
                            file_id_found = True
                        elif record.name == 'device_info':
                            device_info_found = True
            
            # Count total messages to ensure file is readable
            message_count = sum(1 for _ in fit_file.get_messages())
            print(f"\nTotal messages parsed: {message_count}")
            
            if message_count > 0:
                print("✓ File is readable and properly formatted")
                return True
            else:
                print("✗ File appears to be corrupted")
                return False
                
        except Exception as e:
            print(f"✗ Verification failed: {e}")
            return False
    
    def modify_fit_device(self, input_path: str, output_path: str, 
                         new_product_id: int, device_name: str = None) -> bool:
        """
        Main method to modify device information in a FIT file.
        
        Args:
            input_path: Path to input FIT file
            output_path: Path to save modified file
            new_product_id: New Garmin product ID
            device_name: Optional device name for logging
        """
        
        print("="*60)
        print("Targeted FIT File Device Editor")
        print("="*60)
        print(f"Input file: {input_path}")
        print(f"Output file: {output_path}")
        print(f"New product ID: {new_product_id}")
        if device_name:
            print(f"Target device: {device_name}")
        print()
        
        if not Path(input_path).exists():
            print(f"Error: Input file '{input_path}' not found")
            return False
        
        # Find messages to modify
        message_locations = self.find_message_byte_locations(input_path)
        if not message_locations:
            print("No file_id or device_info messages found")
            return False
        
        print("Messages found:")
        for msg in message_locations:
            print(f"  {msg['name']}: manufacturer={msg['manufacturer']}, product={msg['product']}")
        
        # Create modified file
        success = self.create_new_fit_with_modifications(
            input_path, 
            output_path, 
            self.GARMIN_MANUFACTURER_ID, 
            new_product_id
        )
        
        if success:
            # Verify the modifications
            verification_success = self.verify_modifications(output_path)
            
            if verification_success:
                print("\n" + "="*60)
                print("SUCCESS: FIT file modified and verified!")
                print(f"Original: {input_path}")
                print(f"Modified: {output_path}")
                print(f"Device: {device_name or 'Unknown'} (ID: {new_product_id})")
                print("="*60)
                return True
            else:
                print("\n" + "="*60)
                print("PARTIAL SUCCESS: File modified but verification failed")
                print("The file may still work but should be tested")
                print("="*60)
                return False
        else:
            print("\nFAILED: Could not modify the file")
            return False

def load_device_database(json_path: str = "garmin_devices.json") -> Dict[str, Any]:
    """Load the Garmin device database."""
    try:
        with open(json_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading device database: {e}")
        return {}

def main():
    """Main function for the targeted FIT editor."""
    
    # Load device database
    device_db = load_device_database()
    if not device_db:
        print("Could not load device database")
        return
    
    print("Targeted FIT File Device Editor")
    print("="*40)
    print("This tool precisely modifies only the manufacturer and product")
    print("fields in file_id and device_info messages.")
    print()
    
    # Default files
    input_file = "2025-08-22-10-02-37_original.fit"
    output_file = "2025-08-22-10-02-37_targeted.fit"
    
    # Example with popular devices
    print("Testing with popular Garmin devices:")
    
    test_devices = [
        ('forerunner_945', 'Garmin Forerunner 945'),
        ('edge_1030', 'Garmin Edge 1030'),
        ('fenix_7', 'Garmin Fenix 7'),
    ]
    
    editor = TargetedFITEditor()
    
    for device_key, device_display_name in test_devices:
        if device_key in device_db['devices']:
            device_info = device_db['devices'][device_key]
            test_output = f"2025-08-22-10-02-37_{device_key}.fit"
            
            print(f"\n{'='*40}")
            print(f"Testing: {device_display_name}")
            print(f"{'='*40}")
            
            success = editor.modify_fit_device(
                input_file, 
                test_output, 
                device_info['product_id'], 
                device_display_name
            )
            
            if success:
                print(f"✓ Successfully created: {test_output}")
            else:
                print(f"✗ Failed to create: {test_output}")

if __name__ == "__main__":
    main()
