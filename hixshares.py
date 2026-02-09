#!/usr/bin/env python3
"""
HixShares - YouTube Storage System
Encodes data into videos and decodes it back using error correction
"""

import os
import sys
import cv2
import numpy as np
from PIL import Image
import reedsolo
from tqdm import tqdm
import argparse
import hashlib
import json
from datetime import datetime
import base64

class HixSharesEncoder:
    def __init__(self, block_size=4, ecc_ratio=0.2):
        """
        Initialize the encoder with parameters
        
        Args:
            block_size: Size of pixel blocks (2, 4, 8, etc.)
            ecc_ratio: Error correction ratio (0.0 to 1.0)
        """
        self.block_size = block_size
        self.ecc_ratio = ecc_ratio
        self.rs_codec = None
        
    def _initialize_rs_codec(self, data_length):
        """Initialize Reed-Solomon codec based on data length"""
        ecc_length = max(4, min(int(data_length * self.ecc_ratio), 255))
        try:
            self.rs_codec = reedsolo.RSCodec(ecc_length)
        except Exception as e:
            print(f"Warning: Could not initialize RS codec with {ecc_length} symbols: {e}")
            # Fallback to minimal error correction
            self.rs_codec = reedsolo.RSCodec(min(4, data_length // 2))
            
    def encode_data_to_video(self, input_file, output_video, fps=30, resolution=(1920, 1080)):
        """
        Encode a file into a video
        
        Args:
            input_file: Path to input file
            output_video: Output video filename
            fps: Frames per second
            resolution: Video resolution (width, height)
        """
        print(f"Encoding {input_file} to {output_video}...")
        
        # Read input file
        with open(input_file, 'rb') as f:
            data = f.read()
        
        # Add header with metadata
        file_size = len(data)
        filename = os.path.basename(input_file)
        header = {
            'filename': filename,
            'size': file_size,
            'block_size': self.block_size,
            'timestamp': datetime.now().isoformat()
        }
        header_json = json.dumps(header).encode('utf-8')
        
        # Combine header and data
        combined_data = len(header_json).to_bytes(4, 'big') + header_json + data
        
        # Apply Reed-Solomon error correction
        self._initialize_rs_codec(len(combined_data))
        try:
            encoded_data = self.rs_codec.encode(combined_data)
        except Exception as e:
            print(f"Error applying error correction: {e}")
            encoded_data = combined_data
            
        # Calculate required frames
        width, height = resolution
        pixels_per_frame = (width // self.block_size) * (height // self.block_size)
        bytes_per_frame = pixels_per_frame // 8  # 8 bits per byte
        total_frames = (len(encoded_data) + bytes_per_frame - 1) // bytes_per_frame
        
        print(f"Data size: {len(encoded_data)} bytes")
        print(f"Video resolution: {width}x{height}")
        print(f"Block size: {self.block_size}x{self.block_size}")
        print(f"Frames needed: {total_frames}")
        print(f"Estimated video duration: {total_frames/fps:.2f} seconds")
        
        # Create video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        video_writer = cv2.VideoWriter(output_video, fourcc, fps, resolution, True)
        
        if not video_writer.isOpened():
            raise RuntimeError("Could not open video writer")
            
        # Encode data frame by frame
        data_index = 0
        progress_bar = tqdm(total=total_frames, desc="Encoding frames")
        
        for frame_num in range(total_frames):
            # Create frame
            frame = np.ones((height, width, 3), dtype=np.uint8) * 128  # Gray background
            
            # Fill frame with data
            y_blocks = height // self.block_size
            x_blocks = width // self.block_size
            
            for y in range(y_blocks):
                for x in range(x_blocks):
                    if data_index >= len(encoded_data) * 8:  # 8 bits per byte
                        break
                        
                    # Get bit value
                    byte_index = data_index // 8
                    bit_index = 7 - (data_index % 8)  # MSB first
                    
                    if byte_index < len(encoded_data):
                        bit_value = (encoded_data[byte_index] >> bit_index) & 1
                    else:
                        bit_value = 0
                        
                    # Set pixel block color
                    color = (255, 255, 255) if bit_value == 1 else (0, 0, 0)
                    
                    # Fill the block
                    y_start = y * self.block_size
                    y_end = min((y + 1) * self.block_size, height)
                    x_start = x * self.block_size
                    x_end = min((x + 1) * self.block_size, width)
                    
                    frame[y_start:y_end, x_start:x_end] = color
                    data_index += 1
                    
                if data_index >= len(encoded_data) * 8:
                    break
            
            # Write frame
            video_writer.write(frame)
            progress_bar.update(1)
            
        progress_bar.close()
        video_writer.release()
        
        # Create metadata file
        metadata = {
            'input_file': input_file,
            'output_video': output_video,
            'file_hash': hashlib.md5(data).hexdigest(),
            'encoded_size': len(encoded_data),
            'frames': total_frames,
            'fps': fps,
            'resolution': resolution,
            'block_size': self.block_size,
            'ecc_ratio': self.ecc_ratio,
            'encoding_date': datetime.now().isoformat()
        }
        
        metadata_file = output_video.replace('.mp4', '_metadata.json')
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
            
        print(f"✅ Encoding complete!")
        print(f"🎥 Video saved: {output_video}")
        print(f"📋 Metadata saved: {metadata_file}")
        print(f"📊 File hash: {metadata['file_hash']}")
        
    def decode_video_to_data(self, input_video, output_file=None):
        """
        Decode a video back to original file
        
        Args:
            input_video: Path to input video
            output_file: Output filename (optional, will use embedded filename)
        """
        print(f"Decoding {input_video}...")
        
        # Open video
        cap = cv2.VideoCapture(input_video)
        if not cap.isOpened():
            raise RuntimeError(f"Could not open video: {input_video}")
            
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"Video info: {width}x{height} @ {fps}fps, {total_frames} frames")
        
        # Extract data from frames
        extracted_bits = []
        progress_bar = tqdm(total=total_frames, desc="Decoding frames")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Convert to grayscale
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Extract bits from pixel blocks
            y_blocks = height // self.block_size
            x_blocks = width // self.block_size
            
            for y in range(y_blocks):
                for x in range(x_blocks):
                    # Get average pixel value in block
                    y_start = y * self.block_size
                    y_end = min((y + 1) * self.block_size, height)
                    x_start = x * self.block_size
                    x_end = min((x + 1) * self.block_size, width)
                    
                    block = gray_frame[y_start:y_end, x_start:x_end]
                    avg_value = np.mean(block)
                    
                    # Apply threshold (128) to determine bit value
                    bit_value = 1 if avg_value > 128 else 0
                    extracted_bits.append(bit_value)
                    
            progress_bar.update(1)
            
        cap.release()
        progress_bar.close()
        
        # Convert bits to bytes
        extracted_bytes = bytearray()
        for i in range(0, len(extracted_bits), 8):
            if i + 8 <= len(extracted_bits):
                byte_val = 0
                for j in range(8):
                    byte_val |= (extracted_bits[i + j] << (7 - j))
                extracted_bytes.append(byte_val)
                
        print(f"Extracted {len(extracted_bytes)} bytes")
        
        # Apply error correction
        try:
            if self.rs_codec:
                corrected_bytes = self.rs_codec.decode(extracted_bytes)
            else:
                # Try to decode without knowing exact ECC length
                # This is a simplified approach - in practice, you'd need the exact parameters
                corrected_bytes = extracted_bytes
                print("⚠️  Warning: No RS codec initialized, skipping error correction")
        except Exception as e:
            print(f"⚠️  Error correction failed: {e}")
            print("⚠️  Proceeding with raw data...")
            corrected_bytes = extracted_bytes
            
        # Parse header
        try:
            header_length = int.from_bytes(bytes(corrected_bytes[:4]), 'big')
            header_json = bytes(corrected_bytes[4:4+header_length]).decode('utf-8')
            header = json.loads(header_json)
            file_data = bytes(corrected_bytes[4+header_length:])
            
            print(f"Header parsed:")
            print(f"  Filename: {header.get('filename', 'unknown')}")
            print(f"  Original size: {header.get('size', 0)} bytes")
            print(f"  Block size: {header.get('block_size', self.block_size)}")
            
            # Use embedded filename if output_file not specified
            if not output_file:
                output_file = header.get('filename', 'decoded_file.dat')
                
        except Exception as e:
            print(f"⚠️  Could not parse header: {e}")
            print("⚠️  Assuming raw data without header")
            file_data = bytes(corrected_bytes)
            if not output_file:
                output_file = "decoded_data.bin"
                
        # Save decoded file
        with open(output_file, 'wb') as f:
            f.write(file_data)
            
        # Verify integrity if we have original hash
        file_hash = hashlib.md5(file_data).hexdigest()
        print(f"✅ Decoding complete!")
        print(f"💾 File saved: {output_file}")
        print(f"📊 File size: {len(file_data)} bytes")
        print(f"🔍 File hash: {file_hash}")
        
        return output_file, file_hash

def main():
    parser = argparse.ArgumentParser(description='HixShares - YouTube Storage System')
    parser.add_argument('mode', choices=['encode', 'decode'], help='Operation mode')
    parser.add_argument('input', help='Input file/video')
    parser.add_argument('output', help='Output video/file')
    parser.add_argument('--block-size', type=int, default=4, help='Block size for encoding (default: 4)')
    parser.add_argument('--ecc-ratio', type=float, default=0.2, help='Error correction ratio (default: 0.2)')
    parser.add_argument('--fps', type=int, default=30, help='Video FPS (default: 30)')
    parser.add_argument('--resolution', nargs=2, type=int, default=[1920, 1080], 
                       help='Video resolution width height (default: 1920 1080)')
    
    args = parser.parse_args()
    
    try:
        encoder = HixSharesEncoder(block_size=args.block_size, ecc_ratio=args.ecc_ratio)
        
        if args.mode == 'encode':
            encoder.encode_data_to_video(
                args.input, 
                args.output, 
                fps=args.fps, 
                resolution=tuple(args.resolution)
            )
        elif args.mode == 'decode':
            output_file, file_hash = encoder.decode_video_to_data(args.input, args.output)
            
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()