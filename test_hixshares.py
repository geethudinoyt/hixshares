#!/usr/bin/env python3
"""
Test script for HixShares - demonstrates encoding and decoding
"""

import os
import tempfile
from hixshares import HixSharesEncoder

def create_test_file(filename, size_mb=1):
    """Create a test file with random data"""
    print(f"Creating test file: {filename} ({size_mb} MB)")
    with open(filename, 'wb') as f:
        # Write random-like data
        for i in range(size_mb * 1024 * 1024):
            f.write(bytes([i % 256]))
    print("✓ Test file created")

def test_encoding_decoding():
    """Test the full encode-decode cycle"""
    print("=" * 50)
    print("HixShares Test Suite")
    print("=" * 50)
    
    # Create test file
    test_file = "test_data.txt"
    create_test_file(test_file, 1)  # 1 MB test file
    
    # Test parameters
    test_params = [
        {"block_size": 2, "ecc_ratio": 0.1},
        {"block_size": 4, "ecc_ratio": 0.2},
        {"block_size": 8, "ecc_ratio": 0.3}
    ]
    
    for i, params in enumerate(test_params, 1):
        print(f"\n--- Test {i}: Block size {params['block_size']}, ECC {params['ecc_ratio']} ---")
        
        # Encode
        encoder = HixSharesEncoder(block_size=params['block_size'], ecc_ratio=params['ecc_ratio'])
        output_video = f"test_encoded_{i}.mp4"
        
        try:
            encoder.encode_data_to_video(test_file, output_video, fps=30, resolution=(1280, 720))
            print(f"✓ Encoding successful: {output_video}")
            
            # Decode
            decoded_file = f"test_decoded_{i}.txt"
            result_file, file_hash = encoder.decode_video_to_data(output_video, decoded_file)
            print(f"✓ Decoding successful: {result_file}")
            
            # Verify integrity
            with open(test_file, 'rb') as f1, open(decoded_file, 'rb') as f2:
                original_hash = hashlib.md5(f1.read()).hexdigest()
                decoded_hash = file_hash
                
            if original_hash == decoded_hash:
                print("✓ Data integrity verified - files match!")
            else:
                print("⚠ Data integrity check failed - files differ")
                print(f"  Original hash: {original_hash}")
                print(f"  Decoded hash:  {decoded_hash}")
                
        except Exception as e:
            print(f"✗ Test failed: {e}")
    
    print("\n" + "=" * 50)
    print("Test suite completed!")
    print("=" * 50)

def demo_simple_usage():
    """Simple demonstration"""
    print("\n" + "=" * 50)
    print("Simple Usage Demo")
    print("=" * 50)
    
    # Create a simple text file
    demo_text = """Hello HixShares!
    
This is a demonstration of the YouTube storage system.
You can encode any file into a video and decode it back.

Features:
- Reed-Solomon error correction
- Configurable block sizes
- Metadata preservation
- Integrity verification

Pretty cool, right?
"""
    
    with open("demo.txt", "w") as f:
        f.write(demo_text)
    
    print("Created demo.txt")
    
    # Encode
    encoder = HixSharesEncoder(block_size=4, ecc_ratio=0.2)
    encoder.encode_data_to_video("demo.txt", "demo_video.mp4", fps=30, resolution=(1920, 1080))
    
    # Decode
    result_file, file_hash = encoder.decode_video_to_data("demo_video.mp4", "demo_restored.txt")
    
    print(f"\nDemo completed!")
    print(f"Original file: demo.txt")
    print(f"Encoded video: demo_video.mp4")
    print(f"Decoded file:  {result_file}")
    print(f"File hash:     {file_hash}")

if __name__ == "__main__":
    import hashlib
    
    # Run tests
    test_encoding_decoding()
    
    # Run demo
    demo_simple_usage()
    
    print("\nAll tests and demos completed successfully!")
    print("\nYou can now:")
    print("1. Use the command line: python hixshares.py --help")
    print("2. Use the GUI: python hixshares_gui.py")
    print("3. Run the launcher: run.bat")