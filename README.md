# HixShares - YouTube or video Storage System 

A revolutionary data storage system that encodes files into videos for storage on YouTube or other video platforms. Uses advanced error correction and clever encoding techniques to preserve data integrity despite video compression.

## 🚀 Features

- Advanced Error Correction: Reed-Solomon codes protect against data corruption
- Configurable Encoding: Adjustable block sizes and error correction ratios
- Metadata Preservation: Stores original filenames and file information
- Integrity Verification: Automatic checksum validation
- Multiple Interfaces: Command-line, GUI, and batch launcher
- Cross-platform: Works on Windows, macOS, and Linux

## 📦 Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Quick Setup
```bash
# Clone or download the project
cd ytshares

# Install dependencies
pip install -r requirements.txt
```

## 🎯 Usage

### Method 1: Batch Launcher (Windows)
Double-click `run.bat` for an easy menu-driven interface

### Method 2: Graphical Interface
```bash
python hixshares_gui.py
```

### Method 3: Command Line
```bash
# Encode a file to video
python hixshares.py encode input_file.txt output_video.mp4

# Decode video back to file
python hixshares.py decode input_video.mp4 output_file.txt

# With custom parameters
python hixshares.py encode document.pdf video.mp4 --block-size 4 --ecc-ratio 0.2 --fps 30 --resolution 1920 1080
```

## ⚙️ Parameters Explained

| Parameter | Description | Values | Impact |
|-----------|-------------|---------|---------|
| `--block-size` | Pixels per data bit | 2, 4, 8, 16 | Larger = more robust but lower density |
| `--ecc-ratio` | Error correction strength | 0.1-0.5 | Higher = more protection but larger files |
| `--fps` | Video frames per second | 15-60 | Higher = faster but larger files |
| `--resolution` | Video dimensions | W H | Higher = more capacity but larger files |

## 🔬 How It Works

### Encoding Process
1. **File Analysis**: Reads input file and extracts metadata
2. **Error Correction**: Applies Reed-Solomon codes for data protection
3. **Binary Conversion**: Converts data to binary representation
4. **Pixel Mapping**: Maps bits to black/white pixel blocks
5. **Video Generation**: Creates video frames with the encoded data

### Decoding Process
1. **Video Analysis**: Reads video frame by frame
2. **Pixel Extraction**: Extracts pixel values from blocks
3. **Bit Reconstruction**: Converts pixel values back to bits
4. **Error Correction**: Repairs any corrupted data
5. **File Restoration**: Reconstructs original file with metadata

## 🧪 Testing

Run the built-in test suite:
```bash
python test_hixshares.py
```

This will:
- Create test files of various sizes
- Test different encoding parameters
- Verify data integrity after round-trip encoding/decoding
- Demonstrate basic usage

## 📊 Performance Characteristics

### Storage Density
- **Block size 2**: ~125KB per minute of 1080p video
- **Block size 4**: ~31KB per minute of 1080p video  
- **Block size 8**: ~8KB per minute of 1080p video

### Robustness Levels
- **ECC 0.1**: Can recover from ~10% data corruption
- **ECC 0.2**: Can recover from ~20% data corruption
- **ECC 0.3**: Can recover from ~30% data corruption

## ⚠️ Important Notes

### YouTube Compatibility
- Use high bitrate encoding for better quality
- Avoid copyrighted content in your data
- Respect platform terms of service
- Processing time varies by platform

### Limitations
- Storage density is much lower than raw data
- Encoding/decoding takes time for large files
- Video compression affects data density
- Requires precise timing for frame extraction

## 🛠️ Troubleshooting

### Common Issues

"Could not open video writer"
- Check that you have write permissions
- Ensure sufficient disk space
- Try different video codecs

"Error correction failed"
- Reduce ECC ratio for smaller files
- Increase block size for better robustness
- Check that the video wasn't heavily compressed

"File hash mismatch"
- The video may have been re-encoded/compressed
- Try with higher error correction settings
- Use lossless video formats when possible

### Performance Tips
- Use SSD storage for faster processing
- Close other applications during encoding
- Monitor system resources
- Test with small files first

## 📄 License

This project is for educational and experimental purposes. Use responsibly and in accordance with applicable laws and terms of service.

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests. Areas for improvement include:

- Additional error correction algorithms
- Better compression techniques
- Platform-specific optimizations
- Enhanced GUI features
- Mobile compatibility

---

"Proof that data can live anywhere—even inside a video of what looks like moving static."