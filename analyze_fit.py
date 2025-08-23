#!/usr/bin/env python3
"""
FIT File Analyzer - Analyzes the structure of a FIT file to understand its contents
"""

import fitparse
import json
import struct
from pathlib import Path

def analyze_fit_file(fit_file_path):
    """Analyze a FIT file and extract key information"""
    print(f"Analyzing FIT file: {fit_file_path}")
    print("=" * 60)
    
    try:
        # Parse the FIT file
        fit_file = fitparse.FitFile(fit_file_path)
        
        # Get basic file information
        print("FIT File Information:")
        print(f"  File size: {Path(fit_file_path).stat().st_size} bytes")
        print()
        
        # Track message types and their counts
        message_counts = {}
        file_id_info = None
        device_info = {}
        session_info = {}
        
        # Parse all messages
        for record in fit_file.get_messages():
            msg_type = record.name
            message_counts[msg_type] = message_counts.get(msg_type, 0) + 1
            
            # Extract key information from specific message types
            if msg_type == 'file_id':
                file_id_info = {}
                for field in record:
                    file_id_info[field.name] = field.value
                    
            elif msg_type == 'device_info':
                device_entry = {}
                for field in record:
                    device_entry[field.name] = field.value
                device_info[len(device_info)] = device_entry
                
            elif msg_type == 'session':
                for field in record:
                    session_info[field.name] = field.value
        
        # Display message type summary
        print("Message Types and Counts:")
        for msg_type, count in sorted(message_counts.items()):
            print(f"  {msg_type}: {count}")
        print()
        
        # Display File ID information
        if file_id_info:
            print("File ID Information:")
            for key, value in file_id_info.items():
                print(f"  {key}: {value}")
            print()
        
        # Display Device Information
        if device_info:
            print("Device Information:")
            for idx, device in device_info.items():
                print(f"  Device {idx}:")
                for key, value in device.items():
                    print(f"    {key}: {value}")
            print()
        
        # Display Session Information (summary)
        if session_info:
            print("Session Summary:")
            key_fields = ['start_time', 'sport', 'sub_sport', 'total_distance', 
                         'total_elapsed_time', 'total_timer_time', 'avg_speed', 
                         'max_speed', 'avg_heart_rate', 'max_heart_rate']
            
            for key in key_fields:
                if key in session_info:
                    print(f"  {key}: {session_info[key]}")
            print()
        
        return {
            'file_id': file_id_info,
            'device_info': device_info,
            'session_info': session_info,
            'message_counts': message_counts
        }
        
    except Exception as e:
        print(f"Error analyzing FIT file: {e}")
        return None

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        fit_file_path = sys.argv[1]
    else:
        fit_file_path = "2025-08-22-10-02-37_original.fit"
    
    analysis_result = analyze_fit_file(fit_file_path)
    
    if analysis_result:
        # Save analysis to JSON for reference
        output_json = fit_file_path.replace('.fit', '_analysis.json')
        with open(output_json, "w") as f:
            # Convert any non-serializable values to strings
            serializable_result = json.loads(json.dumps(analysis_result, default=str))
            json.dump(serializable_result, f, indent=2, default=str)
        
        print(f"Analysis saved to {output_json}")
