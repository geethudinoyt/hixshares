#!/usr/bin/env python3
"""
HixShares - Simplified YouTube Storage System
"""

import cv2
import numpy as np
import json
import hashlib
import os
import sys
from datetime import datetime

class SimpleHixShares:
    def __init__(self, block_size=4):
        self.block_size = block_size
        
    def encode_file(self, input_file, output_video, fps=30, resolution=(1280, 720)):
        """Simple encode function"""
        print(f"Encoding {input_file} to {output_video}...")
        
        # Read file
        with open(input_file, 'rb') as f:
            data = f.read()
            
        # Add simple header
        header = {
            'filename': os.path.basename(input_file),
            'size': len(data),
            'timestamp': datetime.now().isoformat()
        }
        header_bytes = json.dumps(header).encode('utf-8')
        
        # Combine data
        full_data = len(header_bytes).to_bytes(4, 'big') + header_bytes + data
        
        # Calculate video parameters
        width, height = resolution
        pixels_per_frame = (width // self.block_size) * (height // self.block_size)
        bits_per_frame = pixels_per_frame
        bytes_per_frame = bits_per_frame // 8
        
        total_frames = (len(full_data) * 8 + bits_per_frame - 1) // bits_per_frame
        
        print(f"Data size: {len(full_data)} bytes")
        print(f"Frames needed: {total_frames}")
        
        # Create video
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        video_writer = cv2.VideoWriter(output_video, fourcc, fps, resolution, True)
        
        if not video_writer.isOpened():
            raise Exception("Could not create video writer")
            
        # Encode data
        bit_index = 0
        total_bits = len(full_data) * 8
        
        for frame_num in range(total_frames):
            # Create frame
            frame = np.full((height, width, 3), 128, dtype=np.uint8)
            
            # Fill with data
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
                        
                    # Set color
                    color = (255, 255, 255) if bit_value == 1 else (0, 0, 0)
                    
                    # Fill block
                    y_start = y * self.block_size
                    y_end = min((y + 1) * self.block_size, height)
                    x_start = x * self.block_size
                    x_end = min((x + 1) * self.block_size, width)
                    
                    frame[y_start:y_end, x_start:x_end] = color
                    bit_index += 1
                    
                if bit_index >= total_bits:
                    break
            
            video_writer.write(frame)
            
        video_writer.release()
        
        # Save metadata
        metadata = {
            'input_file': input_file,
            'output_video': output_video,
            'file_hash': hashlib.md5(data).hexdigest(),
            'data_size': len(data),
            'encoded_size': len(full_data),
            'frames': total_frames,
            'resolution': resolution,
            'block_size': self.block_size
        }
        
        meta_file = output_video.replace('.mp4', '_meta.json')
        with open(meta_file, 'w') as f:
            json.dump(metadata, f, indent=2)
            
        print(f"✅ Encoding complete!")
        print(f"🎥 Video: {output_video}")
        print(f"📋 Metadata: {meta_file}")
        
    def decode_file(self, input_video, output_file=None):
        """Simple decode function"""
        print(f"Decoding {input_video}...")
        
        # Open video
        cap = cv2.VideoCapture(input_video)
        if not cap.isOpened():
            raise Exception(f"Could not open video: {input_video}")
            
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video: {width}x{height}, {total_frames} frames")
        
        # Extract data
        extracted_bits = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Extract bits
            y_blocks = height // self.block_size
            x_blocks = width // self.block_size
            
            for y in range(y_blocks):
                for x in range(x_blocks):
                    # Get average pixel value
                    y_start = y * self.block_size
                    y_end = min((y + 1) * self.block_size, height)
                    x_start = x * self.block_size
                    x_end = min((x + 1) * self.block_size, width)
                    
                    block = gray[y_start:y_end, x_start:x_end]
                    avg_value = np.mean(block)
                    
                    # Convert to bit
                    bit_value = 1 if avg_value > 128 else 0
                    extracted_bits.append(bit_value)
                    
        cap.release()
        
        # Convert bits to bytes
        extracted_bytes = bytearray()
        for i in range(0, len(extracted_bits), 8):
            if i + 8 <= len(extracted_bits):
                byte_val = 0
                for j in range(8):
                    byte_val |= (extracted_bits[i + j] << (7 - j))
                extracted_bytes.append(byte_val)
                
        print(f"Extracted {len(extracted_bytes)} bytes")
        
        # Parse header
        try:
            header_length = int.from_bytes(extracted_bytes[:4], 'big')
            header_json = extracted_bytes[4:4+header_length].decode('utf-8')
            header = json.loads(header_json)
            file_data = bytes(extracted_bytes[4+header_length:])
            
            print(f"Filename: {header.get('filename', 'unknown')}")
            print(f"Size: {header.get('size', 0)} bytes")
            
            if not output_file:
                output_file = header.get('filename', 'decoded_file.dat')
                
        except Exception as e:
            print(f"Could not parse header: {e}")
            file_data = bytes(extracted_bytes)
            if not output_file:
                output_file = "decoded_data.bin"
                
        # Save file
        with open(output_file, 'wb') as f:
            f.write(file_data)
            
        file_hash = hashlib.md5(file_data).hexdigest()
        print(f"✅ Decoding complete!")
        print(f"💾 File: {output_file}")
        print(f"🔍 Hash: {file_hash}")
        
        return output_file, file_hash

def main():
    if len(sys.argv) < 4:
        print("Usage:")
        print("  Encode: python simple_hixshares.py encode <input_file> <output_video>")
        print("  Decode: python simple_hixshares.py decode <input_video> <output_file>")
        print("  Options: --block-size N (default: 4)")
        return
        
    mode = sys.argv[1]
    input_path = sys.argv[2]
    output_path = sys.argv[3]
    
    # Parse block size
    block_size = 4
    for i, arg in enumerate(sys.argv):
        if arg == "--block-size" and i + 1 < len(sys.argv):
            block_size = int(sys.argv[i + 1])
            
    try:
        encoder = SimpleHixShares(block_size=block_size)
        
        if mode == "encode":
            encoder.encode_file(input_path, output_path)
        elif mode == "decode":
            result_file, file_hash = encoder.decode_file(input_path, output_path)
        else:
            print("Invalid mode. Use 'encode' or 'decode'")
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()