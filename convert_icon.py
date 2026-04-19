"""
Convert PNG icon to ICO format with multiple sizes for Windows application icon.

Requirements: pip install pillow
Usage: Place your crossfit_icon.png in the same folder and run this script.
"""

from PIL import Image

# Load the PNG image
print("Loading crossfit_icon.png...")
img = Image.open("crossfit_icon.png")

# Define the icon sizes (Windows standard sizes)
icon_sizes = [
    (256, 256),  # Large icons (Windows 10/11)
    (128, 128),  # Medium icons
    (64, 64),    # Standard size
    (32, 32),    # Taskbar/small icons
    (16, 16)     # Very small icons
]

# Save as ICO file with multiple sizes
print(f"Converting to crossfit_icon.ico with sizes: {icon_sizes}")
img.save(
    "crossfit_icon.ico",
    format="ICO",
    sizes=icon_sizes
)

print("✓ Icon created successfully: crossfit_icon.ico")
print("\nTo use in Tkinter, add this line after creating your root window:")
print('root.iconbitmap("crossfit_icon.ico")')
print("\nExample:")
print("```python")
print("import tkinter as tk")
print("root = tk.Tk()")
print('root.title("My App")')
print('root.iconbitmap("crossfit_icon.ico")  # Set custom icon')
print("root.mainloop()")
print("```")
