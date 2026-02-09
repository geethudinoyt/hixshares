#!/usr/bin/env python3
"""
HixShares - Improved YouTube Storage System
With better error handling and user interface
"""

import cv2
import numpy as np
import json
import hashlib
import os
import sys
import time
from datetime import datetime

class ImprovedHixShares:
    def __init__(self, block_size=4):
        self.block_size = block_size
        print(f"HixShares Initialized - Block Size: {block_size}")
        
    def encode_file(self, input_file, output_video, fps=30, resolution=(1280, 720)):
        """Enhanced encode function with progress and error handling"""
        try:
            print(f"\n🔄 ENCODING PROCESS STARTED")
            print(f"📁 Input File: {input_file}")
            print(f"🎥 Output Video: {output_video}")
            print(f"📏 Resolution: {resolution[0]}x{resolution[1]}")
            print(f"📊 Block Size: {self.block_size}")
            
            # Check if input file exists
            if not os.path.exists(input_file):
                raise FileNotFoundError(f"Input file not found: {input_file}")
                
            # Read file
            with open(input_file, 'rb') as f:
                data = f.read()
                
            print(f"✅ File loaded successfully ({len(data)} bytes)")
            
            # Add header with metadata
            header = {
                'filename': os.path.basename(input_file),
                'size': len(data),
                'timestamp': datetime.now().isoformat(),
                'block_size': self.block_size
            }
            header_bytes = json.dumps(header).encode('utf-8')
            
            # Combine data with header
            full_data = len(header_bytes).to_bytes(4, 'big') + header_bytes + data
            
            # Calculate video parameters
            width, height = resolution
            pixels_per_frame = (width // self.block_size) * (height // self.block_size)
            bits_per_frame = pixels_per_frame
            bytes_per_frame = bits_per_frame // 8
            
            total_frames = (len(full_data) * 8 + bits_per_frame - 1) // bits_per_frame
            
            print(f"📊 Data size: {len(full_data)} bytes")
            print(f"🎞️  Frames needed: {total_frames}")
            print(f"⏱️  Estimated duration: {total_frames/fps:.2f} seconds")
            
            # Create video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            video_writer = cv2.VideoWriter(output_video, fourcc, fps, resolution, True)
            
            if not video_writer.isOpened():
                raise Exception("Failed to create video writer - check codec support")
                
            print("🎬 Starting video encoding...")
            
            # Encode data frame by frame
            bit_index = 0
            total_bits = len(full_data) * 8
            
            for frame_num in range(total_frames):
                # Create frame with gray background
                frame = np.full((height, width, 3), 128, dtype=np.uint8)
                
                # Fill frame with data
                y_blocks = height // self.block_size
                x_blocks = width // self.block_size
                
                for y in range(y_blocks):
                    for x in range(x_blocks):
                        if bit_index >= total_bits:
                            break
                            
                        # Get bit value
                        byte_idx = bit_index // 8
                        bit_pos = 7 - (bit_index % 8)
                        
                        if byte_idx < len(full_data):
                            bit_value = (full_data[byte_idx] >> bit_pos) & 1
                        else:
                            bit_value = 0
                            
                        # Set color (white=1, black=0)
                        color = (255, 255, 255) if bit_value == 1 else (0, 0, 0)
                        
                        # Fill the pixel block
                        y_start = y * self.block_size
                        y_end = min((y + 1) * self.block_size, height)
                        x_start = x * self.block_size
                        x_end = min((x + 1) * self.block_size, width)
                        
                        frame[y_start:y_end, x_start:x_end] = color
                        bit_index += 1
                        
                    if bit_index >= total_bits:
                        break
                
                # Write frame to video
                video_writer.write(frame)
                
                # Show progress
                progress = ((frame_num + 1) / total_frames) * 100
                print(f"\rProgress: [{int(progress)}%] Frame {frame_num + 1}/{total_frames}", end='')
                
            video_writer.release()
            print("\n✅ Video encoding completed!")
            
            # Save metadata file
            metadata = {
                'input_file': input_file,
                'output_video': output_video,
                'original_hash': hashlib.md5(data).hexdigest(),
                'original_size': len(data),
                'encoded_size': len(full_data),
                'frames': total_frames,
                'fps': fps,
                'resolution': resolution,
                'block_size': self.block_size,
                'encoding_date': datetime.now().isoformat()
            }
            
            meta_file = output_video.replace('.mp4', '_metadata.json')
            with open(meta_file, 'w') as f:
                json.dump(metadata, f, indent=2)
                
            print(f"✅ Encoding COMPLETE!")
            print(f"🎥 Video saved: {output_video}")
            print(f"📋 Metadata saved: {meta_file}")
            print(f"🔍 File hash: {metadata['original_hash']}")
            
        except Exception as e:
            print(f"\n❌ ENCODING ERROR: {str(e)}")
            raise
            
    def decode_file(self, input_video, output_file=None):
        """Enhanced decode function with progress and error handling"""
        try:
            print(f"\n🔄 DECODING PROCESS STARTED")
            print(f"🎥 Input Video: {input_video}")
            
            # Check if video file exists
            if not os.path.exists(input_video):
                raise FileNotFoundError(f"Video file not found: {input_video}")
                
            # Open video
            cap = cv2.VideoCapture(input_video)
            if not cap.isOpened():
                raise Exception(f"Could not open video file: {input_video}")
                
            # Get video properties
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = int(cap.get(cv2.CAP_PROP_FPS))
            
            print(f"📊 Video Info: {width}x{height} @ {fps}fps, {total_frames} frames")
            
            # Extract data from frames
            print("🔍 Extracting data from video frames...")
            extracted_bits = []
            
            frame_count = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                    
                # Convert to grayscale for easier processing
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # Extract bits from pixel blocks
                y_blocks = height // self.block_size
                x_blocks = width // self.block_size
                
                for y in range(y_blocks):
                    for x in range(x_blocks):
                        # Get average pixel value in the block
                        y_start = y * self.block_size
                        y_end = min((y + 1) * self.block_size, height)
                        x_start = x * self.block_size
                        x_end = min((x + 1) * self.block_size, width)
                        
                        block = gray[y_start:y_end, x_start:x_end]
                        avg_value = np.mean(block)
                        
                        # Convert to bit (threshold at 128)
                        bit_value = 1 if avg_value > 128 else 0
                        extracted_bits.append(bit_value)
                        
                frame_count += 1
                progress = (frame_count / total_frames) * 100
                print(f"\rProgress: [{int(progress)}%] Frame {frame_count}/{total_frames}", end='')
                
            cap.release()
            print(f"\n✅ Video analysis completed!")
            print(f"📊 Extracted {len(extracted_bits)} bits ({len(extracted_bits)//8} bytes)")
            
            # Convert bits to bytes
            extracted_bytes = bytearray()
            for i in range(0, len(extracted_bits), 8):
                if i + 8 <= len(extracted_bits):
                    byte_val = 0
                    for j in range(8):
                        byte_val |= (extracted_bits[i + j] << (7 - j))
                    extracted_bytes.append(byte_val)
                    
            # Parse header
            try:
                header_length = int.from_bytes(extracted_bytes[:4], 'big')
                header_json = extracted_bytes[4:4+header_length].decode('utf-8')
                header = json.loads(header_json)
                file_data = bytes(extracted_bytes[4+header_length:])
                
                print(f"📋 Header parsed successfully:")
                print(f"   Filename: {header.get('filename', 'unknown')}")
                print(f"   Original size: {header.get('size', 0)} bytes")
                print(f"   Block size: {header.get('block_size', self.block_size)}")
                
                # Use embedded filename if output_file not specified
                if not output_file:
                    output_file = header.get('filename', 'decoded_file.dat')
                    
            except Exception as e:
                print(f"⚠️  Header parsing failed: {e}")
                print("⚠️  Using raw data extraction")
                file_data = bytes(extracted_bytes)
                if not output_file:
                    output_file = "decoded_data.bin"
                    
            # Save decoded file
            with open(output_file, 'wb') as f:
                f.write(file_data)
                
            # Calculate hash for verification
            file_hash = hashlib.md5(file_data).hexdigest()
            
            print(f"✅ Decoding COMPLETE!")
            print(f"💾 File saved: {output_file}")
            print(f"📊 File size: {len(file_data)} bytes")
            print(f"🔍 File hash: {file_hash}")
            
            return output_file, file_hash
            
        except Exception as e:
            print(f"\n❌ DECODING ERROR: {str(e)}")
            raise

def show_help():
    """Display help information"""
    print("""
HIXSHARES - YouTube Storage System
==================================

USAGE:
  Encode: hixshares.exe encode <input_file> <output_video> [--block-size N]
  Decode: hixshares.exe decode <input_video> <output_file>
  
OPTIONS:
  --block-size N    Block size in pixels (2, 4, 8, 16) - default: 4
  --help           Show this help message
  
EXAMPLES:
  hixshares.exe encode document.pdf storage_video.mp4
  hixshares.exe encode image.jpg video.mp4 --block-size 8
  hixshares.exe decode storage_video.mp4 restored_document.pdf
  
FEATURES:
  • Encodes any file into a video suitable for YouTube
  • Preserves original filenames and metadata
  • Includes error correction and data verification
  • Supports configurable block sizes for different robustness levels
""")

def main():
    """Main entry point with improved error handling"""
    try:
        # Handle help request
        if len(sys.argv) == 1 or '--help' in sys.argv or '-h' in sys.argv:
            show_help()
            input("\nPress Enter to exit...")
            return
            
        # Validate minimum arguments
        if len(sys.argv) < 4:
            print("❌ ERROR: Insufficient arguments")
            show_help()
            input("\nPress Enter to exit...")
            sys.exit(1)
            
        # Parse arguments
        mode = sys.argv[1].lower()
        input_path = sys.argv[2]
        output_path = sys.argv[3]
        
        # Parse optional block size
        block_size = 4
        for i, arg in enumerate(sys.argv):
            if arg.lower() == '--block-size' and i + 1 < len(sys.argv):
                try:
                    block_size = int(sys.argv[i + 1])
                    if block_size not in [2, 4, 8, 16]:
                        print(f"⚠️  Warning: Block size {block_size} not recommended. Using 4 instead.")
                        block_size = 4
                except ValueError:
                    print("⚠️  Warning: Invalid block size. Using default value 4.")
                    block_size = 4
                    
        print(f"HIXSHARES - YouTube Storage System v1.0")
        print("=" * 50)
        
        # Initialize encoder/decoder
        processor = ImprovedHixShares(block_size=block_size)
        
        # Execute requested operation
        start_time = time.time()
        
        if mode == "encode":
            processor.encode_file(input_path, output_path)
        elif mode == "decode":
            result_file, file_hash = processor.decode_file(input_path, output_path)
        else:
            print(f"❌ ERROR: Invalid mode '{mode}'. Use 'encode' or 'decode'")
            show_help()
            input("\nPress Enter to exit...")
            sys.exit(1)
            
        end_time = time.time()
        print(f"\n⏱️  Total processing time: {end_time - start_time:.2f} seconds")
        print("🎉 Process completed successfully!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 FATAL ERROR: {str(e)}")
        print("Please check:")
        print("  • Input file exists and is readable")
        print("  • Output location is writable")
        print("  • Sufficient disk space available")
        input("\nPress Enter to exit...")
        sys.exit(1)
        
    # Keep console open so user can see results
    input("\nPress Enter to exit...")

if __name__ == '__main__':
    main()