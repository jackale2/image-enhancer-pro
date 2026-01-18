# Image Enhancer Pro ✨

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Platform](https://img.shields.io/badge/Platform-Windows%20|%20macOS%20|%20Linux-blue?style=for-the-badge)

A modern, professional desktop image enhancement application with a stunning dark UI. Enhance your photos with intelligent auto-enhancement or fine-tune them manually with intuitive sliders.

<p align="center">
  <img src="screenshots/02_image_loaded.png" alt="Image Enhancer Pro Main Interface" width="800">
</p>

---

## ✨ Features

- **🪄 Auto-Enhance** - One-click intelligent enhancement using advanced image analysis
- **☀️ Brightness Control** - Adjust image brightness with real-time preview
- **🔲 Contrast** - Fine-tune contrast for better depth and clarity
- **🔍 Sharpness** - Enhance details and reduce blur
- **🎨 Saturation** - Control color vibrancy and intensity
- **🔎 Zoom & Pan** - Navigate large images with smooth zoom (Ctrl+Scroll) and pan controls
- **👁️ Compare Mode** - Toggle between original and enhanced view instantly
- **💾 Multiple Formats** - Support for PNG, JPG, WebP, BMP, and GIF

---

## 📸 Screenshots

### Startup Screen
<p align="center">
  <img src="screenshots/01_startup.png" alt="Startup Screen" width="700">
</p>

### Auto-Enhanced Image
<p align="center">
  <img src="screenshots/03_auto_enhanced.png" alt="Auto Enhanced" width="700">
</p>

### Custom Adjustments
<p align="center">
  <img src="screenshots/04_custom_adjustments.png" alt="Custom Adjustments" width="700">
</p>

---

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/image-enhancer-pro.git
   cd image-enhancer-pro
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python image_enhancer.py
   ```

---

## 🎮 Usage

### Basic Workflow

1. Click **📂 Open Image** or press `Ctrl+O` to load an image
2. Click **🪄 Auto Enhance** or press `Ctrl+E` for instant enhancement
3. Fine-tune with the adjustment sliders if needed
4. Click **💾 Save Image** or press `Ctrl+S` to export

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+O` | Open Image |
| `Ctrl+S` | Save Image |
| `Ctrl+E` | Auto Enhance |
| `Ctrl+R` | Reset Controls |
| `Space` | Toggle Original/Enhanced |
| `Ctrl+Scroll` | Zoom In/Out |
| `Ctrl+0` | Reset Zoom |
| `Double-Click` | Reset Zoom |

### Mouse Controls

- **Click & Drag** - Pan around the image
- **Ctrl + Mouse Wheel** - Zoom in/out
- **Double Click** - Reset zoom to 100%

---

## 🔧 Auto-Enhancement Algorithm

The app uses an advanced multi-factor analysis algorithm:

1. **Brightness Analysis** - Uses ITU-R BT.709 luminance formula and histogram percentiles
2. **Contrast Analysis** - Evaluates dynamic range and standard deviation
3. **Sharpness Detection** - Employs Laplacian variance for blur detection
4. **Saturation Analysis** - HSV color space analysis for optimal color boost

---

## 📋 Requirements

- **Python** >= 3.8
- **Pillow** >= 9.0.0 (PIL Fork)
- **tkinter** (Usually bundled with Python)

See [requirements.txt](requirements.txt) for full dependency list.

---

## 📁 Project Structure

```
image-enhancer-pro/
├── image_enhancer.py     # Main application
├── requirements.txt      # Python dependencies
├── LICENSE               # MIT License
├── README.md             # This file
└── screenshots/          # Application screenshots
    ├── 01_startup.png
    ├── 02_image_loaded.png
    ├── 03_auto_enhanced.png
    └── 04_custom_adjustments.png
```

---

## 🤝 Contributing

Contributions are welcome! Feel free to:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Built with [Python](https://www.python.org/) and [Tkinter](https://docs.python.org/3/library/tkinter.html)
- Image processing powered by [Pillow](https://python-pillow.org/)

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/YOUR_USERNAME">Your Name</a>
</p>
