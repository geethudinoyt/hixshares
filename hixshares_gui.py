#!/usr/bin/env python3
"""
HixShares GUI - Graphical interface for YouTube storage system
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
from hixshares import HixSharesEncoder
import sys

class HixSharesGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("HixShares - YouTube Storage System")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Configure styles
        style = ttk.Style()
        style.theme_use('clam')
        
        # Variables
        self.mode_var = tk.StringVar(value="encode")
        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.block_size_var = tk.IntVar(value=4)
        self.ecc_ratio_var = tk.DoubleVar(value=0.2)
        self.fps_var = tk.IntVar(value=30)
        self.width_var = tk.IntVar(value=1920)
        self.height_var = tk.IntVar(value=1080)
        
        self.encoder = None
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Mode selection
        ttk.Label(main_frame, text="Mode:").grid(row=0, column=0, sticky=tk.W, pady=5)
        mode_frame = ttk.Frame(main_frame)
        mode_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Radiobutton(mode_frame, text="Encode (File → Video)", 
                       variable=self.mode_var, value="encode",
                       command=self.on_mode_change).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Radiobutton(mode_frame, text="Decode (Video → File)", 
                       variable=self.mode_var, value="decode",
                       command=self.on_mode_change).pack(side=tk.LEFT)
        
        # Input file
        ttk.Label(main_frame, text="Input:").grid(row=1, column=0, sticky=tk.W, pady=5)
        input_frame = ttk.Frame(main_frame)
        input_frame.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        input_frame.columnconfigure(0, weight=1)
        
        ttk.Entry(input_frame, textvariable=self.input_var).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(input_frame, text="Browse", command=self.browse_input).grid(row=0, column=1)
        
        # Output file
        ttk.Label(main_frame, text="Output:").grid(row=2, column=0, sticky=tk.W, pady=5)
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        output_frame.columnconfigure(0, weight=1)
        
        ttk.Entry(output_frame, textvariable=self.output_var).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(output_frame, text="Browse", command=self.browse_output).grid(row=0, column=1)
        
        # Parameters frame
        params_frame = ttk.LabelFrame(main_frame, text="Parameters", padding="10")
        params_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        params_frame.columnconfigure(1, weight=1)
        
        # Block size
        ttk.Label(params_frame, text="Block Size:").grid(row=0, column=0, sticky=tk.W, pady=2)
        block_combo = ttk.Combobox(params_frame, textvariable=self.block_size_var, 
                                  values=[2, 4, 8, 16], state="readonly", width=10)
        block_combo.grid(row=0, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        ttk.Label(params_frame, text="(Pixels per data bit)").grid(row=0, column=2, sticky=tk.W, pady=2, padx=(5, 0))
        
        # ECC Ratio
        ttk.Label(params_frame, text="ECC Ratio:").grid(row=1, column=0, sticky=tk.W, pady=2)
        ecc_combo = ttk.Combobox(params_frame, textvariable=self.ecc_ratio_var,
                               values=[0.1, 0.15, 0.2, 0.25, 0.3], state="readonly", width=10)
        ecc_combo.grid(row=1, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        ttk.Label(params_frame, text="(Error correction strength)").grid(row=1, column=2, sticky=tk.W, pady=2, padx=(5, 0))
        
        # FPS (encode only)
        self.fps_label = ttk.Label(params_frame, text="FPS:")
        self.fps_label.grid(row=2, column=0, sticky=tk.W, pady=2)
        self.fps_combo = ttk.Combobox(params_frame, textvariable=self.fps_var,
                                     values=[15, 24, 30, 60], state="readonly", width=10)
        self.fps_combo.grid(row=2, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        # Resolution (encode only)
        self.resolution_label = ttk.Label(params_frame, text="Resolution:")
        self.resolution_label.grid(row=3, column=0, sticky=tk.W, pady=2)
        
        res_frame = ttk.Frame(params_frame)
        res_frame.grid(row=3, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        ttk.Entry(res_frame, textvariable=self.width_var, width=8).pack(side=tk.LEFT)
        ttk.Label(res_frame, text="x").pack(side=tk.LEFT, padx=2)
        ttk.Entry(res_frame, textvariable=self.height_var, width=8).pack(side=tk.LEFT)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, 
                                          maximum=100, length=300)
        self.progress_bar.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # Status text
        self.status_text = scrolledtext.ScrolledText(main_frame, height=10, state=tk.DISABLED)
        self.status_text.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        main_frame.rowconfigure(5, weight=1)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=10)
        
        self.start_button = ttk.Button(button_frame, text="Start Process", command=self.start_process)
        self.start_button.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="Clear Log", command=self.clear_log).pack(side=tk.LEFT)
        ttk.Button(button_frame, text="Exit", command=self.root.quit).pack(side=tk.LEFT, padx=(10, 0))
        
        # Initial mode setup
        self.on_mode_change()
        
        # Add initial log message
        self.log_message("HixShares GUI initialized. Select mode and files to begin.")
        
    def on_mode_change(self):
        """Update UI based on selected mode"""
        mode = self.mode_var.get()
        
        if mode == "encode":
            self.fps_label.grid()
            self.fps_combo.grid()
            self.resolution_label.grid()
            # Show resolution controls
            res_parent = self.resolution_label.master
            res_widgets = [w for w in res_parent.winfo_children() if isinstance(w, tk.Frame)]
            for widget in res_widgets:
                if widget.grid_info():  # If it's gridded
                    widget.grid()
            self.root.title("HixShares - Encode Mode")
        else:
            self.fps_label.grid_remove()
            self.fps_combo.grid_remove()
            self.resolution_label.grid_remove()
            # Hide resolution controls
            res_parent = self.resolution_label.master
            res_widgets = [w for w in res_parent.winfo_children() if isinstance(w, tk.Frame)]
            for widget in res_widgets:
                if widget.grid_info():  # If it's gridded
                    widget.grid_remove()
            self.root.title("HixShares - Decode Mode")
            
    def browse_input(self):
        """Browse for input file"""
        mode = self.mode_var.get()
        if mode == "encode":
            filetypes = [("All Files", "*.*")]
            title = "Select File to Encode"
        else:
            filetypes = [("MP4 Videos", "*.mp4"), ("All Files", "*.*")]
            title = "Select Video to Decode"
            
        filename = filedialog.askopenfilename(title=title, filetypes=filetypes)
        if filename:
            self.input_var.set(filename)
            
    def browse_output(self):
        """Browse for output file"""
        mode = self.mode_var.get()
        if mode == "encode":
            filetypes = [("MP4 Videos", "*.mp4")]
            title = "Save Encoded Video As"
            default_ext = ".mp4"
        else:
            filetypes = [("All Files", "*.*")]
            title = "Save Decoded File As"
            default_ext = ""
            
        filename = filedialog.asksaveasfilename(title=title, filetypes=filetypes, 
                                              defaultextension=default_ext)
        if filename:
            self.output_var.set(filename)
            
    def log_message(self, message):
        """Add message to log"""
        self.status_text.config(state=tk.NORMAL)
        self.status_text.insert(tk.END, f"[{self.get_timestamp()}] {message}\n")
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)
        self.root.update_idletasks()
        
    def get_timestamp(self):
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")
        
    def clear_log(self):
        """Clear the log text"""
        self.status_text.config(state=tk.NORMAL)
        self.status_text.delete(1.0, tk.END)
        self.status_text.config(state=tk.DISABLED)
        
    def start_process(self):
        """Start the encoding/decoding process"""
        # Validate inputs
        if not self.input_var.get():
            messagebox.showerror("Error", "Please select an input file")
            return
            
        if not self.output_var.get():
            messagebox.showerror("Error", "Please select an output file")
            return
            
        # Disable start button
        self.start_button.config(state=tk.DISABLED)
        self.progress_var.set(0)
        
        # Start process in separate thread
        thread = threading.Thread(target=self.process_thread)
        thread.daemon = True
        thread.start()
        
    def process_thread(self):
        """Processing thread"""
        try:
            mode = self.mode_var.get()
            self.log_message(f"Starting {mode} process...")
            
            # Initialize encoder
            self.encoder = HixSharesEncoder(
                block_size=self.block_size_var.get(),
                ecc_ratio=self.ecc_ratio_var.get()
            )
            
            if mode == "encode":
                # Override progress callback for encoding
                self.encoder.encode_data_to_video = self.wrap_encode_method(
                    self.encoder.encode_data_to_video
                )
                self.encoder.encode_data_to_video(
                    self.input_var.get(),
                    self.output_var.get(),
                    fps=self.fps_var.get(),
                    resolution=(self.width_var.get(), self.height_var.get())
                )
            else:
                # Override progress callback for decoding
                self.encoder.decode_video_to_data = self.wrap_decode_method(
                    self.encoder.decode_video_to_data
                )
                output_file, file_hash = self.encoder.decode_video_to_data(
                    self.input_var.get(),
                    self.output_var.get()
                )
                
            self.log_message("Process completed successfully!")
            messagebox.showinfo("Success", f"{mode.capitalize()} completed successfully!")
            
        except Exception as e:
            error_msg = str(e)
            self.log_message(f"Error: {error_msg}")
            messagebox.showerror("Error", f"Process failed: {error_msg}")
            
        finally:
            # Re-enable start button
            self.start_button.config(state=tk.NORMAL)
            self.progress_var.set(0)
            
    def wrap_encode_method(self, original_method):
        """Wrap encode method to add progress reporting"""
        def wrapped_method(*args, **kwargs):
            # This would need to be modified in the original class to accept callbacks
            # For now, we'll just call the original method
            return original_method(*args, **kwargs)
        return wrapped_method
        
    def wrap_decode_method(self, original_method):
        """Wrap decode method to add progress reporting"""
        def wrapped_method(*args, **kwargs):
            # This would need to be modified in the original class to accept callbacks
            # For now, we'll just call the original method
            return original_method(*args, **kwargs)
        return wrapped_method

def main():
    root = tk.Tk()
    app = HixSharesGUI(root)
    root.mainloop()

if __name__ == '__main__':
    main()