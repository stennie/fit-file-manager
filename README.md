# FIT File Device Editor

A comprehensive Python toolkit for analyzing, decoding, and modifying Garmin FIT files. This project focuses on changing device information (manufacturer and product ID) while maintaining proper file structure and CRC checksums.

**✨ NEW: Now supports Garmin-to-Garmin device conversions in addition to Zwift-to-Garmin!**

## Overview

This toolkit was developed based on the [Garmin FIT SDK documentation](https://developer.garmin.com/fit/cookbook/encoding-activity-files/) and provides tools to:

- **Decode and analyze** FIT files to understand their structure
- **Modify device information** to change how activities appear on different platforms
- **Convert between devices** - supports both Zwift-to-Garmin and Garmin-to-Garmin conversions
- **Maintain file integrity** with proper CRC checksums
- **Support all Garmin devices** with a comprehensive device database

## Features

- ✅ **Binary-level FIT file modification** with precise targeting
- ✅ **CRC checksum validation and correction** 
- ✅ **Comprehensive Garmin device database** (200+ devices)
- ✅ **Universal device conversion** - Zwift↔Garmin and Garmin↔Garmin
- ✅ **Command-line interface** with multiple operation modes
- ✅ **Interactive device selection** for ease of use
- ✅ **File structure analysis** and verification
- ✅ **Batch processing support** for multiple files

## Installation

### Prerequisites

- Python 3.8 or higher (tested with Python 3.13.5)
- Virtual environment (recommended)

### Setup

```bash
# Clone or download the project files
cd fit-file-manager

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

## Quick Start

### Command Line Usage

```bash
# Convert a Zwift activity to appear as a Garmin Forerunner 945
python fit_device_editor.py input.fit output.fit forerunner_945

# Convert between Garmin devices (e.g., Forerunner 945 to Edge 1030)
python fit_device_editor.py garmin_watch.fit garmin_bike.fit edge_1030

# Interactive mode with device selection
python fit_device_editor.py --interactive

# List all cycling devices
python fit_device_editor.py --list-devices cycling

# Analyze a FIT file structure
python fit_device_editor.py --analyze input.fit
```

### Python API Usage

```python
from fit_targeted_editor import TargetedFITEditor

editor = TargetedFITEditor()
success = editor.modify_fit_device(
    "input.fit",
    "output.fit", 
    3113,  # Forerunner 945 product ID
    "Forerunner 945"
)
```

### Demo Script

Run the comprehensive demonstration:

```bash
python demo.py
```

This script demonstrates:
- Loading the device database
- Converting Zwift files to multiple Garmin devices
- Converting between different Garmin devices  
- File analysis and verification
- Error handling examples

## File Structure

```
fit-file-manager/
├── fit_device_editor.py          # Main CLI interface
├── fit_targeted_editor.py        # Core binary editing logic
├── analyze_fit.py                # FIT file content analyzer
├── demo.py                       # Demonstration script
├── garmin_devices.json           # Comprehensive device database (200+ devices)
├── requirements.txt              # Python package dependencies
├── 2025-08-22-10-02-37_original.fit  # Example Zwift FIT file
└── README.md                     # This file
```

## Device Database

The `garmin_devices.json` file contains 200+ Garmin devices organized by category:

- **Running**: Forerunner series, running watches
- **Cycling**: Edge series, cycling computers  
- **Multisport**: Fenix series, triathlon watches
- **Fitness**: Venu, Vivoactive series
- **Outdoor**: Instinct, MARQ series
- **And more**: Aviation, diving, golf, marine, etc.

Each device entry includes:
- Product ID (required for FIT modification)
- Category classification
- Device name and model information

## How It Works

### FIT File Structure

FIT (Flexible and Interoperable Data Transfer) files contain:

1. **Header** (14 bytes): File metadata and CRC
2. **Data Messages**: Encoded activity information
3. **File CRC** (2 bytes): Integrity checksum

### Device Modification Process

The toolkit now supports multiple conversion types:

#### **Zwift → Garmin Conversion**
1. **Parse** the Zwift FIT file using `fitparse`
2. **Locate** Zwift manufacturer (260) and product (0) in file_id and device_info messages
3. **Replace** with target Garmin manufacturer (1) and product ID
4. **Recalculate** and update CRC checksums
5. **Verify** the modified file can be parsed correctly

#### **Garmin → Garmin Conversion** 
1. **Parse** the Garmin FIT file and detect current device
2. **Read** current manufacturer (1) and `garmin_product` field value
3. **Replace** existing product ID with target Garmin product ID
4. **Recalculate** and update CRC checksums
5. **Verify** the modified file maintains integrity

### Technical Details

- **Zwift Manufacturer ID**: 260 (appears as "zwift" in parsed data)
- **Garmin Manufacturer ID**: 1 (appears as "garmin" in parsed data)
- **Target Messages**: `file_id` and `device_info`
- **Product Field Handling**: `product` field for Zwift, `garmin_product` field for Garmin devices
- **Binary Pattern**: Little-endian uint16 pairs for manufacturer/product
- **CRC Algorithm**: CRC-16 with FIT protocol polynomial

## Usage Examples

### Basic Device Conversion

Convert a Zwift activity to appear as a Garmin Edge 1030:

```bash
python fit_device_editor.py zwift_ride.fit garmin_ride.fit edge_1030
```

Convert between Garmin devices (Forerunner 945 to Fenix 7):

```bash
python fit_device_editor.py forerunner_activity.fit fenix_activity.fit fenix_7
```

### Interactive Mode

For guided device selection:

```bash
python fit_device_editor.py --interactive
```

This will prompt for:
- Input file path
- Output file path  
- Device category browsing or search
- Confirmation before modification

### Batch Processing

Process multiple files (create a script):

```python
from fit_targeted_editor import TargetedFITEditor
import json
from pathlib import Path

# Load device database
with open('garmin_devices.json', 'r') as f:
    devices = json.load(f)

editor = TargetedFITEditor()

# Convert Zwift files to Garmin
target_device = devices['devices']['forerunner_945']
for fit_file in Path('.').glob('zwift_*.fit'):
    output_file = fit_file.stem + '_garmin.fit'
    editor.modify_fit_device(
        str(fit_file),
        output_file,
        target_device['product_id'],
        'Forerunner 945'
    )

# Convert between Garmin devices
source_device = 'forerunner_945'  # Current device in file
target_device = devices['devices']['edge_1030']
for fit_file in Path('.').glob('garmin_*.fit'):
    output_file = fit_file.stem + '_edge.fit'
    editor.modify_fit_device(
        str(fit_file),
        output_file,
        target_device['product_id'],
        'Edge 1030'
    )
```

### File Analysis

Analyze any FIT file structure:

```bash
python fit_device_editor.py --analyze my_activity.fit
```

This shows:
- Message types and counts
- Device information
- Session summary (distance, time, heart rate, etc.)
- File structure details

## Advanced Features

### Custom Device Database

You can extend the device database by adding entries to `garmin_devices.json`:

```json
{
  "devices": {
    "my_custom_device": {
      "product_id": 9999,
      "category": "custom"
    }
  }
}
```

### Error Handling

The toolkit includes comprehensive error handling:
- File existence validation
- FIT format verification
- CRC checksum validation
- Device ID validation
- Modification success verification

### Verification

After modification, files are automatically verified:
- Parsing with `fitparse` library
- Message count comparison
- Manufacturer/product ID confirmation
- CRC integrity check

## Use Cases

### Fitness Platform Compatibility

Some fitness platforms have different feature sets or analytics based on the source device. Converting activities can:

- **Unlock advanced metrics** available for specific devices
- **Improve platform integration** for better data presentation
- **Standardize device reporting** across different activities from various sources
- **Enable device-specific features** in fitness apps (e.g., cycling vs running metrics)
- **Cross-platform migration** when switching between fitness ecosystems

### Multi-Device Workflow

For athletes using multiple devices:
- **Consolidate activity sources**: Make Zwift rides appear as outdoor Garmin rides
- **Device standardization**: Present all activities as coming from your preferred device
- **Training platform consistency**: Ensure consistent device reporting across platforms
- **Historical data migration**: Update old activities to match current device setup

### Data Analysis

For research or personal analysis:
- **Standardize data sources** for consistent analysis across device types
- **Test platform behavior** with different device configurations
- **Create synthetic device data** for development and testing
- **Migrate between fitness ecosystems** with consistent device identification
- **A/B testing** of how different devices affect platform analytics

## Limitations

### Current Limitations

- **Device ID modification focus**: Specialized for manufacturer/product ID changes
- **Binary pattern matching**: Optimized for Zwift and Garmin device structures
- **Message type scope**: Targets file_id and device_info messages specifically
- **FIT SDK alternative**: For full FIT file creation, use the official Garmin FIT SDK

### Supported Conversion Types

| Source | Target | Status |
|--------|--------|--------|
| Zwift → Garmin | ✅ **Fully Supported** | Original core functionality |
| Garmin → Garmin | ✅ **Fully Supported** | **NEW**: Recently added |
| Other → Garmin | ⚠️ **Experimental** | May work depending on file structure |
| Garmin → Other | ❌ **Not Supported** | Would require additional manufacturer databases |

### Recommended Use

This toolkit is ideal for:
- ✅ Converting Zwift activities to any Garmin device
- ✅ Converting between different Garmin devices  
- ✅ Analyzing FIT file structures and content
- ✅ Research and development with FIT files
- ✅ Personal use and fitness data management
- ✅ Multi-platform fitness data consistency

For production applications requiring full FIT file creation, consider the official [Garmin FIT SDK](https://developer.garmin.com/fit/download/).

## Technical Implementation

### Core Algorithm

```python
def modify_fit_device(input_path, output_path, new_product_id):
    # 1. Read original file
    with open(input_path, 'rb') as f:
        data = bytearray(f.read())
    
    # 2. Detect current device and build search patterns
    current_patterns = detect_device_patterns(input_path)
    
    # 3. Replace manufacturer/product patterns dynamically
    garmin_pattern = struct.pack('<HH', 1, new_product_id)  # Target: Garmin manufacturer=1
    
    for pattern in current_patterns:
        data = replace_patterns(data, pattern, garmin_pattern)
    
    # 4. Update CRC checksum
    new_crc = calculate_crc16(data[:-2])
    data[-2:] = struct.pack('<H', new_crc)
    
    # 5. Write modified file
    with open(output_path, 'wb') as f:
        f.write(data)
```

### CRC Calculation

Uses the FIT protocol CRC-16 polynomial:

```python
import crcmod
crc16_func = crcmod.predefined.mkCrcFun('crc-16')
checksum = crc16_func(data)
```

## Contributing

This project was developed as a comprehensive solution for FIT file device modification. Contributions are welcome for:

- **Additional manufacturer support** (Polar, Suunto, Wahoo, etc.)
- **Enhanced message encoding** for full FIT file creation capabilities
- **Performance optimizations** for large file and batch processing
- **Additional analysis features** for comprehensive FIT file inspection
- **Platform-specific integrations** for popular fitness applications
- **GUI interface** for non-technical users

## License

This project is provided for educational and personal use. Please respect the intellectual property rights of Garmin and other manufacturers when using this toolkit.

## Acknowledgments

- **Garmin** for the comprehensive FIT SDK documentation
- **fitparse library** maintainers for the excellent Python FIT parsing library
- **FIT protocol specification** for technical implementation details

## Support

For issues or questions:
1. Check the error messages and verification output
2. Ensure input files are valid FIT format
3. Verify device names exist in the database
4. Test with the provided example files

The toolkit includes extensive logging and verification to help diagnose any issues with file processing.

## Recent Updates

### Version 2.0 - Enhanced Device Support (August 2025)

**🎉 Major Feature Addition: Garmin-to-Garmin Device Conversion**

- **✅ Universal device conversion**: Now supports changing between any Garmin devices
- **✅ Enhanced field detection**: Properly handles `garmin_product` vs `product` field differences  
- **✅ Dynamic pattern matching**: Automatically detects current device signature for replacement
- **✅ Backward compatibility**: All existing Zwift-to-Garmin functionality preserved
- **✅ Improved error handling**: Better feedback for unsupported file types

**Technical Improvements:**
- Enhanced manufacturer detection logic for multiple device types
- Dynamic binary pattern generation based on detected device characteristics  
- Improved product ID field handling across different manufacturer formats
- More robust CRC validation and error reporting

**Before vs After:**
```bash
# Before: Only Zwift → Garmin
python fit_device_editor.py zwift.fit garmin.fit forerunner_945

# After: Supports both Zwift → Garmin AND Garmin → Garmin  
python fit_device_editor.py zwift.fit garmin.fit forerunner_945
python fit_device_editor.py forerunner.fit edge.fit edge_1030  # NEW!
```

---

**Note**: This toolkit is designed for personal use and research. Always backup original files before modification and verify results with your target fitness platform.
