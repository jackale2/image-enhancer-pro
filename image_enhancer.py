"""
Modern Image Enhancer Application
- Premium dark UI with smooth aesthetics
- Auto-enhance feature with intelligent presets
- Optimized for low CPU/GPU usage
- Debounced updates and lazy processing
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk, ImageEnhance, ImageStat, ImageFilter
import threading
import queue
import math


class ImageEnhancerApp:
    # Color Scheme - Modern Dark Theme
    COLORS = {
        'bg_dark': '#1a1a2e',
        'bg_panel': '#16213e',
        'bg_card': '#1f2937',
        'accent': '#0f3460',
        'primary': '#e94560',
        'secondary': '#00d9ff',
        'success': '#10b981',
        'warning': '#f59e0b',
        'text': '#f1f5f9',
        'text_muted': '#94a3b8',
        'border': '#374151',
        'slider_bg': '#334155',
        'slider_fg': '#06b6d4',
    }

    def __init__(self, root):
        self.root = root
        self.root.title("✨ Image Enhancer Pro")
        self.root.geometry("1200x800")
        self.root.minsize(900, 600)
        self.root.configure(bg=self.COLORS['bg_dark'])
        
        # State variables
        self.original_image = None
        self.display_image = None
        self.filepath = None
        self.processing = False
        self.show_original = False
        
        # Zoom and pan variables
        self.zoom_level = 1.0
        self.min_zoom = 0.1
        self.max_zoom = 10.0
        self.pan_x = 0
        self.pan_y = 0
        self._drag_start_x = 0
        self._drag_start_y = 0
        self._is_dragging = False
        
        # Processing queue for background work
        self.process_queue = queue.Queue()
        self.result_queue = queue.Queue()
        
        # Control Variables with efficient tracking
        self.brightness_val = tk.DoubleVar(value=1.0)
        self.contrast_val = tk.DoubleVar(value=1.0)
        self.sharpness_val = tk.DoubleVar(value=1.0)
        self.color_val = tk.DoubleVar(value=1.0)
        
        # Performance optimization variables
        self._update_job = None
        self._debounce_ms = 100  # Balanced debounce
        self._last_params = None
        self._last_processed = None
        self._display_cache = None  # Cache for display-sized image
        
        # History for undo (limited to save memory)
        self._history = []
        self._max_history = 5
        
        self._setup_styles()
        self._create_widgets()
        self._bind_shortcuts()
        self._start_worker_thread()

    def _setup_styles(self):
        """Configure ttk styles for modern look"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure scale (slider) style
        style.configure(
            "Modern.Horizontal.TScale",
            background=self.COLORS['bg_card'],
            troughcolor=self.COLORS['slider_bg'],
            sliderthickness=12,
            borderwidth=0
        )
        
        # Progress bar style
        style.configure(
            "Modern.Horizontal.TProgressbar",
            background=self.COLORS['primary'],
            troughcolor=self.COLORS['slider_bg'],
            borderwidth=0,
            thickness=4
        )

    def _create_widgets(self):
        """Create all UI widgets with modern styling"""
        # Main container
        main_container = tk.Frame(self.root, bg=self.COLORS['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- Left Panel (Controls) ---
        self._create_control_panel(main_container)
        
        # --- Right Panel (Image Display) ---
        self._create_image_panel(main_container)

    def _create_control_panel(self, parent):
        """Create the left control panel"""
        control_frame = tk.Frame(parent, width=280, bg=self.COLORS['bg_panel'])
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        control_frame.pack_propagate(False)
        
        # Header
        header = tk.Frame(control_frame, bg=self.COLORS['bg_panel'])
        header.pack(fill=tk.X, padx=15, pady=15)
        
        title = tk.Label(
            header,
            text="✨ Enhancer Pro",
            font=("Segoe UI", 18, "bold"),
            fg=self.COLORS['text'],
            bg=self.COLORS['bg_panel']
        )
        title.pack(anchor="w")
        
        subtitle = tk.Label(
            header,
            text="Professional Image Enhancement",
            font=("Segoe UI", 9),
            fg=self.COLORS['text_muted'],
            bg=self.COLORS['bg_panel']
        )
        subtitle.pack(anchor="w")
        
        # Separator
        sep = tk.Frame(control_frame, height=1, bg=self.COLORS['border'])
        sep.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        # Action Buttons Section
        btn_section = tk.Frame(control_frame, bg=self.COLORS['bg_panel'])
        btn_section.pack(fill=tk.X, padx=15, pady=5)
        
        self._create_button(btn_section, "📂 Open Image", self.open_image, self.COLORS['accent'], row=0)
        self._create_button(btn_section, "💾 Save Image", self.save_image, self.COLORS['accent'], row=1)
        
        # Auto-Enhance (Highlighted)
        self._create_button(
            btn_section, "🪄 Auto Enhance", self.auto_enhance,
            self.COLORS['primary'], row=2, highlight=True
        )
        
        # Separator
        sep2 = tk.Frame(control_frame, height=1, bg=self.COLORS['border'])
        sep2.pack(fill=tk.X, padx=15, pady=15)
        
        # Adjustment Sliders Section
        slider_label = tk.Label(
            control_frame,
            text="ADJUSTMENTS",
            font=("Segoe UI", 9, "bold"),
            fg=self.COLORS['text_muted'],
            bg=self.COLORS['bg_panel']
        )
        slider_label.pack(anchor="w", padx=15, pady=(0, 10))
        
        slider_frame = tk.Frame(control_frame, bg=self.COLORS['bg_panel'])
        slider_frame.pack(fill=tk.X, padx=15)
        
        self._create_slider(slider_frame, "☀️ Brightness", self.brightness_val)
        self._create_slider(slider_frame, "🔲 Contrast", self.contrast_val)
        self._create_slider(slider_frame, "🔍 Sharpness", self.sharpness_val)
        self._create_slider(slider_frame, "🎨 Saturation", self.color_val)
        
        # Separator
        sep3 = tk.Frame(control_frame, height=1, bg=self.COLORS['border'])
        sep3.pack(fill=tk.X, padx=15, pady=15)
        
        # Quick Actions
        quick_section = tk.Frame(control_frame, bg=self.COLORS['bg_panel'])
        quick_section.pack(fill=tk.X, padx=15, pady=5)
        
        quick_label = tk.Label(
            quick_section,
            text="QUICK ACTIONS",
            font=("Segoe UI", 9, "bold"),
            fg=self.COLORS['text_muted'],
            bg=self.COLORS['bg_panel']
        )
        quick_label.pack(anchor="w", pady=(0, 10))
        
        quick_btns = tk.Frame(quick_section, bg=self.COLORS['bg_panel'])
        quick_btns.pack(fill=tk.X)
        
        self._create_small_button(quick_btns, "↩️ Reset", self.reset_controls, 0, 0)
        self._create_small_button(quick_btns, "👁️ Compare", self.toggle_original, 0, 1)
        
        # Status indicator at bottom
        self.status_frame = tk.Frame(control_frame, bg=self.COLORS['bg_panel'])
        self.status_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=15)
        
        self.status_label = tk.Label(
            self.status_frame,
            text="Ready • Open an image to start",
            font=("Segoe UI", 9),
            fg=self.COLORS['text_muted'],
            bg=self.COLORS['bg_panel']
        )
        self.status_label.pack(anchor="w")
        
        # Progress bar (hidden by default)
        self.progress = ttk.Progressbar(
            self.status_frame,
            style="Modern.Horizontal.TProgressbar",
            mode='indeterminate',
            length=200
        )

    def _create_button(self, parent, text, command, color, row, highlight=False):
        """Create a styled button"""
        btn_frame = tk.Frame(parent, bg=self.COLORS['bg_panel'])
        btn_frame.pack(fill=tk.X, pady=4)
        
        btn = tk.Button(
            btn_frame,
            text=text,
            command=command,
            font=("Segoe UI", 10, "bold" if highlight else "normal"),
            fg=self.COLORS['text'],
            bg=color,
            activebackground=self.COLORS['primary'] if highlight else self.COLORS['secondary'],
            activeforeground=self.COLORS['text'],
            relief=tk.FLAT,
            cursor="hand2",
            padx=20,
            pady=10,
            borderwidth=0
        )
        btn.pack(fill=tk.X)
        
        # Hover effects
        def on_enter(e):
            btn.configure(bg=self.COLORS['primary'] if highlight else self.COLORS['secondary'])
        def on_leave(e):
            btn.configure(bg=color)
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

    def _create_small_button(self, parent, text, command, row, col):
        """Create a small quick action button"""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 9),
            fg=self.COLORS['text'],
            bg=self.COLORS['bg_card'],
            activebackground=self.COLORS['secondary'],
            activeforeground=self.COLORS['text'],
            relief=tk.FLAT,
            cursor="hand2",
            padx=15,
            pady=6,
            borderwidth=0
        )
        btn.grid(row=row, column=col, padx=3, pady=3, sticky="ew")
        parent.columnconfigure(col, weight=1)
        
        # Hover effect
        btn.bind("<Enter>", lambda e: btn.configure(bg=self.COLORS['accent']))
        btn.bind("<Leave>", lambda e: btn.configure(bg=self.COLORS['bg_card']))

    def _create_slider(self, parent, label_text, variable):
        """Create a modern styled slider"""
        frame = tk.Frame(parent, bg=self.COLORS['bg_panel'])
        frame.pack(fill=tk.X, pady=8)
        
        # Label row with value display
        label_row = tk.Frame(frame, bg=self.COLORS['bg_panel'])
        label_row.pack(fill=tk.X)
        
        lbl = tk.Label(
            label_row,
            text=label_text,
            font=("Segoe UI", 10),
            fg=self.COLORS['text'],
            bg=self.COLORS['bg_panel']
        )
        lbl.pack(side=tk.LEFT)
        
        value_lbl = tk.Label(
            label_row,
            text="1.0",
            font=("Segoe UI", 9),
            fg=self.COLORS['secondary'],
            bg=self.COLORS['bg_panel'],
            width=4
        )
        value_lbl.pack(side=tk.RIGHT)
        
        # Slider
        scale = tk.Scale(
            frame,
            variable=variable,
            from_=0.0,
            to=2.0,
            resolution=0.05,
            orient=tk.HORIZONTAL,
            length=200,
            showvalue=False,
            bg=self.COLORS['bg_card'],
            fg=self.COLORS['text'],
            troughcolor=self.COLORS['slider_bg'],
            activebackground=self.COLORS['slider_fg'],
            highlightthickness=0,
            borderwidth=0,
            sliderrelief=tk.FLAT,
            command=lambda x: self._on_slider_change(variable, value_lbl)
        )
        scale.pack(fill=tk.X, pady=(5, 0))

    def _on_slider_change(self, variable, label):
        """Handle slider change with debouncing"""
        label.config(text=f"{variable.get():.2f}")
        self._schedule_update()

    def _create_image_panel(self, parent):
        """Create the image display panel"""
        self.image_frame = tk.Frame(parent, bg=self.COLORS['bg_dark'])
        self.image_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Canvas with rounded appearance effect
        canvas_container = tk.Frame(
            self.image_frame,
            bg=self.COLORS['border'],
            padx=2,
            pady=2
        )
        canvas_container.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(
            canvas_container,
            bg=self.COLORS['bg_card'],
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Placeholder text
        self.canvas.create_text(
            400, 300,
            text="📷\n\nDrag & Drop an image\nor click 'Open Image'",
            font=("Segoe UI", 14),
            fill=self.COLORS['text_muted'],
            justify=tk.CENTER,
            tags="placeholder"
        )
        
        # Comparison indicator (hidden by default)
        self.comparison_label = tk.Label(
            self.canvas,
            text="ORIGINAL",
            font=("Segoe UI", 10, "bold"),
            fg=self.COLORS['text'],
            bg=self.COLORS['warning'],
            padx=10,
            pady=5
        )

    def _bind_shortcuts(self):
        """Bind keyboard shortcuts"""
        self.root.bind("<Control-o>", lambda e: self.open_image())
        self.root.bind("<Control-s>", lambda e: self.save_image())
        self.root.bind("<Control-r>", lambda e: self.reset_controls())
        self.root.bind("<Control-e>", lambda e: self.auto_enhance())
        self.root.bind("<space>", lambda e: self.toggle_original())
        self.root.bind("<Escape>", lambda e: self._release_original())
        self.root.bind("<Control-0>", lambda e: self.reset_zoom())
        
        # Zoom with Ctrl+scroll
        self.canvas.bind("<Control-MouseWheel>", self._on_zoom)
        # Alternative for Linux
        self.canvas.bind("<Control-Button-4>", lambda e: self._on_zoom_linux(e, 1))
        self.canvas.bind("<Control-Button-5>", lambda e: self._on_zoom_linux(e, -1))
        
        # Pan with mouse drag
        self.canvas.bind("<ButtonPress-1>", self._on_pan_start)
        self.canvas.bind("<B1-Motion>", self._on_pan_move)
        self.canvas.bind("<ButtonRelease-1>", self._on_pan_end)
        
        # Double-click to reset zoom
        self.canvas.bind("<Double-Button-1>", lambda e: self.reset_zoom())
        
        # Change cursor when hovering over canvas with image
        self.canvas.bind("<Enter>", self._on_canvas_enter)
        self.canvas.bind("<Leave>", self._on_canvas_leave)

    def _start_worker_thread(self):
        """Start background worker for image processing"""
        def worker():
            while True:
                try:
                    task = self.process_queue.get(timeout=0.5)
                    if task is None:
                        break
                    result = self._process_image_worker(task)
                    self.result_queue.put(result)
                    self.root.after_idle(self._check_result_queue)
                except queue.Empty:
                    continue
        
        self.worker_thread = threading.Thread(target=worker, daemon=True)
        self.worker_thread.start()

    def _check_result_queue(self):
        """Check for processed results from worker thread"""
        try:
            while True:
                result = self.result_queue.get_nowait()
                if result:
                    self._display_processed_image(result)
        except queue.Empty:
            pass

    def open_image(self):
        """Open an image file with optimized loading"""
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Image Files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.webp"),
                ("All Files", "*.*")
            ]
        )
        if file_path:
            self.filepath = file_path
            self._set_status("Loading image...")
            self._show_progress(True)
            
            try:
                # Load image in a memory-efficient way
                img = Image.open(file_path)
                
                # Convert to RGB for consistency
                if img.mode in ('RGBA', 'P', 'LA'):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    background.paste(img, mask=img.split()[-1] if 'A' in img.mode else None)
                    img = background
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Limit max size for performance (keep aspect ratio)
                max_dim = 4000
                if max(img.size) > max_dim:
                    ratio = max_dim / max(img.size)
                    new_size = (int(img.size[0] * ratio), int(img.size[1] * ratio))
                    img = img.resize(new_size, Image.Resampling.LANCZOS)
                
                self.original_image = img
                
                self.reset_controls(update=False)
                self._reset_cache()
                self.canvas.delete("placeholder")
                self._schedule_update()
                
                # Extract filename for status
                filename = file_path.split('/')[-1].split('\\')[-1]
                size_info = f"{img.size[0]}x{img.size[1]}"
                self._set_status(f"Loaded: {filename[:25]} ({size_info})")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open image:\n{e}")
                self._set_status("Error loading image")
            finally:
                self._show_progress(False)

    def save_image(self):
        """Save the enhanced image at full resolution"""
        if not self.original_image:
            messagebox.showwarning("Warning", "No image loaded to save.")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[
                ("JPEG", "*.jpg"),
                ("PNG", "*.png"),
                ("WebP", "*.webp")
            ]
        )
        if file_path:
            self._set_status("Saving image...")
            self._show_progress(True)
            
            try:
                # Process at full resolution for saving
                enhanced_img = self._process_image_sync(self.original_image)
                
                # Optimize based on format
                if file_path.lower().endswith('.jpg') or file_path.lower().endswith('.jpeg'):
                    enhanced_img.save(file_path, quality=95, optimize=True)
                elif file_path.lower().endswith('.webp'):
                    enhanced_img.save(file_path, quality=90, method=6)
                else:
                    enhanced_img.save(file_path, optimize=True)
                
                messagebox.showinfo("Success", "Image saved successfully!")
                self._set_status("Image saved!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image:\n{e}")
                self._set_status("Error saving image")
            finally:
                self._show_progress(False)

    def auto_enhance(self):
        """Automatically enhance the image using advanced algorithm"""
        if not self.original_image:
            messagebox.showwarning("Warning", "Please open an image first.")
            return
        
        self._set_status("Analyzing image...")
        self._show_progress(True)
        
        try:
            # Advanced image analysis
            brightness, contrast, sharpness, saturation = self._analyze_image_advanced()
            
            # Apply values with smooth animation effect
            self._animate_to_values(brightness, contrast, sharpness, saturation)
            
            self._set_status("Auto-enhance applied!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Auto-enhance failed:\n{e}")
            self._set_status("Error during auto-enhance")
        finally:
            self._show_progress(False)

    def _analyze_image_advanced(self):
        """
        Advanced image analysis algorithm for auto-enhancement.
        Uses histogram analysis, luminance calculation, and edge detection.
        """
        img = self.original_image
        
        # === 1. BRIGHTNESS ANALYSIS ===
        # Use luminance-weighted brightness (more accurate than simple mean)
        stat = ImageStat.Stat(img)
        r, g, b = stat.mean[:3]
        # ITU-R BT.709 luminance formula
        luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
        
        # Analyze histogram for better brightness understanding
        histogram = img.histogram()
        r_hist = histogram[0:256]
        g_hist = histogram[256:512]
        b_hist = histogram[512:768]
        
        # Calculate histogram percentiles
        total_pixels = sum(r_hist)
        
        def get_percentile(hist, percentile):
            target = total_pixels * percentile / 100
            cumsum = 0
            for i, count in enumerate(hist):
                cumsum += count
                if cumsum >= target:
                    return i
            return 255
        
        # Get shadow and highlight points
        shadow_point = (get_percentile(r_hist, 5) + get_percentile(g_hist, 5) + get_percentile(b_hist, 5)) / 3
        highlight_point = (get_percentile(r_hist, 95) + get_percentile(g_hist, 95) + get_percentile(b_hist, 95)) / 3
        
        # Calculate brightness adjustment
        # Target: shadows around 20, highlights around 235
        target_luminance = 128
        brightness_factor = 1.0
        
        if luminance < 80:  # Dark image
            brightness_factor = 1.0 + (80 - luminance) / 120
        elif luminance > 180:  # Bright image  
            brightness_factor = 1.0 - (luminance - 180) / 150
        else:
            # Fine adjustment toward target
            brightness_factor = 1.0 + (target_luminance - luminance) / 500
        
        brightness_factor = max(0.7, min(1.5, brightness_factor))
        
        # === 2. CONTRAST ANALYSIS ===
        # Use dynamic range and standard deviation
        dynamic_range = highlight_point - shadow_point
        stddev = (stat.stddev[0] + stat.stddev[1] + stat.stddev[2]) / 3
        
        # Ideal dynamic range is around 200-220
        # Ideal stddev is around 50-70
        contrast_factor = 1.0
        
        if dynamic_range < 150:
            # Low contrast - increase
            contrast_factor = 1.0 + (150 - dynamic_range) / 300
        elif dynamic_range > 230:
            # Very high contrast - slight reduction
            contrast_factor = 0.95
        
        # Also consider stddev
        if stddev < 35:
            contrast_factor += 0.1
        elif stddev > 80:
            contrast_factor -= 0.05
        
        contrast_factor = max(0.8, min(1.4, contrast_factor))
        
        # === 3. SHARPNESS ANALYSIS ===
        # Use Laplacian variance to detect blur
        gray = img.convert('L')
        
        # Simple edge detection variance
        edges = gray.filter(ImageFilter.FIND_EDGES)
        edge_stat = ImageStat.Stat(edges)
        edge_variance = edge_stat.var[0] if edge_stat.var else 0
        
        # Lower variance = more blurry
        sharpness_factor = 1.0
        if edge_variance < 500:
            # Blurry image - sharpen more
            sharpness_factor = 1.3
        elif edge_variance < 1500:
            # Slightly soft - mild sharpening
            sharpness_factor = 1.15
        elif edge_variance > 5000:
            # Already sharp - minimal adjustment
            sharpness_factor = 1.0
        else:
            sharpness_factor = 1.1
        
        sharpness_factor = max(0.8, min(1.5, sharpness_factor))
        
        # === 4. SATURATION ANALYSIS ===
        # Calculate current saturation level
        hsv = img.convert('HSV')
        hsv_stat = ImageStat.Stat(hsv)
        current_saturation = hsv_stat.mean[1]  # S channel mean (0-255)
        
        saturation_factor = 1.0
        if current_saturation < 60:
            # Desaturated - boost colors
            saturation_factor = 1.2
        elif current_saturation < 100:
            # Mild saturation - slight boost
            saturation_factor = 1.1
        elif current_saturation > 180:
            # Oversaturated - reduce
            saturation_factor = 0.9
        else:
            # Normal - subtle enhancement
            saturation_factor = 1.05
        
        saturation_factor = max(0.8, min(1.4, saturation_factor))
        
        return brightness_factor, contrast_factor, sharpness_factor, saturation_factor

    def _animate_to_values(self, brightness, contrast, sharpness, saturation):
        """Animate slider values for smooth transition"""
        steps = 10
        delay = 30  # ms between steps
        
        start_vals = (
            self.brightness_val.get(),
            self.contrast_val.get(),
            self.sharpness_val.get(),
            self.color_val.get()
        )
        end_vals = (brightness, contrast, sharpness, saturation)
        
        def step(i):
            if i > steps:
                return
            t = i / steps
            # Ease-out animation
            t = 1 - (1 - t) ** 2
            
            self.brightness_val.set(start_vals[0] + (end_vals[0] - start_vals[0]) * t)
            self.contrast_val.set(start_vals[1] + (end_vals[1] - start_vals[1]) * t)
            self.sharpness_val.set(start_vals[2] + (end_vals[2] - start_vals[2]) * t)
            self.color_val.set(start_vals[3] + (end_vals[3] - start_vals[3]) * t)
            
            self._schedule_update()
            self.root.after(delay, lambda: step(i + 1))
        
        step(0)

    def reset_controls(self, update=True):
        """Reset all controls to default values"""
        self.brightness_val.set(1.0)
        self.contrast_val.set(1.0)
        self.sharpness_val.set(1.0)
        self.color_val.set(1.0)
        self._reset_cache()
        if update and self.original_image:
            self._schedule_update()
        self._set_status("Controls reset")

    def toggle_original(self):
        """Toggle between original and enhanced view"""
        if not self.original_image:
            return
        
        self.show_original = not self.show_original
        
        if self.show_original:
            self._display_image(self.original_image)
            self.comparison_label.place(relx=0.5, y=10, anchor="n")
            self._set_status("Showing original")
        else:
            self._schedule_update()
            self.comparison_label.place_forget()
            self._set_status("Showing enhanced")

    def _release_original(self):
        """Release original view comparison"""
        if self.show_original:
            self.show_original = False
            self.comparison_label.place_forget()
            self._schedule_update()

    def _reset_cache(self):
        """Reset processing cache"""
        self._last_params = None
        self._last_processed = None

    def _schedule_update(self):
        """Schedule a debounced update"""
        if self._update_job:
            self.root.after_cancel(self._update_job)
        self._update_job = self.root.after(self._debounce_ms, self._request_update)

    def _request_update(self):
        """Request image update via worker thread"""
        self._update_job = None
        if not self.original_image or self.show_original:
            return
        
        params = self._get_current_params()
        
        # Skip if params haven't changed
        if self._last_params == params and self._last_processed:
            self._display_image(self._last_processed)
            return
        
        # Use full resolution for quality
        if self.original_image:
            self.process_queue.put({
                'image': self.original_image.copy(),
                'params': params,
                'is_preview': False
            })

    def _get_current_params(self):
        """Get current enhancement parameters"""
        return (
            round(self.brightness_val.get(), 2),
            round(self.contrast_val.get(), 2),
            round(self.sharpness_val.get(), 2),
            round(self.color_val.get(), 2),
        )

    def _process_image_worker(self, task):
        """Process image in worker thread (low priority)"""
        img = task['image']
        params = task['params']
        
        brightness, contrast, sharpness, color = params
        
        # Apply enhancements efficiently - skip if value is 1.0
        if brightness != 1.0:
            img = ImageEnhance.Brightness(img).enhance(brightness)
        if contrast != 1.0:
            img = ImageEnhance.Contrast(img).enhance(contrast)
        if sharpness != 1.0:
            img = ImageEnhance.Sharpness(img).enhance(sharpness)
        if color != 1.0:
            img = ImageEnhance.Color(img).enhance(color)
        
        return {
            'image': img,
            'params': params,
            'is_preview': task.get('is_preview', False)
        }

    def _process_image_sync(self, img):
        """Process image synchronously (for saving)"""
        params = self._get_current_params()
        brightness, contrast, sharpness, color = params
        
        if brightness != 1.0:
            img = ImageEnhance.Brightness(img).enhance(brightness)
        if contrast != 1.0:
            img = ImageEnhance.Contrast(img).enhance(contrast)
        if sharpness != 1.0:
            img = ImageEnhance.Sharpness(img).enhance(sharpness)
        if color != 1.0:
            img = ImageEnhance.Color(img).enhance(color)
        
        return img

    def _display_processed_image(self, result):
        """Display processed image result"""
        self._last_params = result['params']
        self._last_processed = result['image']
        self._display_image(result['image'])

    def _display_image(self, img):
        """Display image on canvas with HIGH QUALITY scaling and zoom/pan support"""
        if img is None:
            return
        
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        # Handle initial load
        if canvas_width < 10:
            canvas_width = 800
        if canvas_height < 10:
            canvas_height = 600
        
        # Calculate base fit size with padding
        padding = 40
        available_width = canvas_width - padding
        available_height = canvas_height - padding
        
        img_width, img_height = img.size
        base_ratio = min(available_width / img_width, available_height / img_height)
        
        # Apply zoom to the base ratio
        ratio = base_ratio * self.zoom_level
        
        new_width = max(1, int(img_width * ratio))
        new_height = max(1, int(img_height * ratio))
        
        # Use BILINEAR for large zoom levels (faster), LANCZOS for normal
        if self.zoom_level > 2.0:
            resampling = Image.Resampling.BILINEAR
        else:
            resampling = Image.Resampling.LANCZOS
        
        display_img = img.resize((new_width, new_height), resampling)
        
        self.tk_image = ImageTk.PhotoImage(display_img)
        
        self.canvas.delete("all")
        
        # Apply pan offset to center position
        x_center = (canvas_width / 2) + self.pan_x
        y_center = (canvas_height / 2) + self.pan_y
        
        self.canvas.create_image(x_center, y_center, image=self.tk_image, anchor=tk.CENTER)
        
        # Show zoom indicator if zoomed
        if self.zoom_level != 1.0:
            zoom_text = f"{int(self.zoom_level * 100)}%"
            self.canvas.create_text(
                canvas_width - 60, 30,
                text=zoom_text,
                font=("Segoe UI", 12, "bold"),
                fill=self.COLORS['secondary'],
                tags="zoom_indicator"
            )
    
    # ===== ZOOM AND PAN METHODS =====
    
    def _on_zoom(self, event):
        """Handle zoom with Ctrl+scroll"""
        if not self.original_image:
            return
        
        # Get scroll direction
        if event.delta > 0:
            zoom_factor = 1.15  # Zoom in
        else:
            zoom_factor = 0.85  # Zoom out
        
        # Calculate new zoom level
        new_zoom = self.zoom_level * zoom_factor
        
        # Clamp zoom level
        new_zoom = max(self.min_zoom, min(self.max_zoom, new_zoom))
        
        if new_zoom != self.zoom_level:
            self.zoom_level = new_zoom
            self._update_zoom_display()
    
    def _on_zoom_linux(self, event, direction):
        """Handle zoom for Linux (Button-4/5)"""
        if not self.original_image:
            return
        
        if direction > 0:
            zoom_factor = 1.15
        else:
            zoom_factor = 0.85
        
        new_zoom = self.zoom_level * zoom_factor
        new_zoom = max(self.min_zoom, min(self.max_zoom, new_zoom))
        
        if new_zoom != self.zoom_level:
            self.zoom_level = new_zoom
            self._update_zoom_display()
    
    def _on_pan_start(self, event):
        """Start panning"""
        if not self.original_image:
            return
        
        self._drag_start_x = event.x
        self._drag_start_y = event.y
        self._is_dragging = True
        self.canvas.config(cursor="fleur")  # Move cursor
    
    def _on_pan_move(self, event):
        """Handle panning motion"""
        if not self._is_dragging or not self.original_image:
            return
        
        # Calculate delta movement
        dx = event.x - self._drag_start_x
        dy = event.y - self._drag_start_y
        
        # Update pan offset
        self.pan_x += dx
        self.pan_y += dy
        
        # Update drag start for next movement
        self._drag_start_x = event.x
        self._drag_start_y = event.y
        
        # Refresh display without reprocessing
        if self._last_processed:
            self._display_image(self._last_processed)
        elif self.original_image:
            self._display_image(self.original_image)
    
    def _on_pan_end(self, event):
        """End panning"""
        self._is_dragging = False
        if self.original_image:
            self.canvas.config(cursor="hand2")
        else:
            self.canvas.config(cursor="")
    
    def _on_canvas_enter(self, event):
        """Change cursor when entering canvas"""
        if self.original_image:
            self.canvas.config(cursor="hand2")
    
    def _on_canvas_leave(self, event):
        """Reset cursor when leaving canvas"""
        self.canvas.config(cursor="")
    
    def reset_zoom(self):
        """Reset zoom and pan to default"""
        self.zoom_level = 1.0
        self.pan_x = 0
        self.pan_y = 0
        self._set_status("Zoom reset to 100%")
        self._update_zoom_display()
    
    def _update_zoom_display(self):
        """Update display after zoom change"""
        if self._last_processed:
            self._display_image(self._last_processed)
        elif self.original_image:
            self._display_image(self.original_image)
        
        # Update status with zoom level
        zoom_pct = int(self.zoom_level * 100)
        self._set_status(f"Zoom: {zoom_pct}%")

    def _set_status(self, message):
        """Update status label"""
        self.status_label.config(text=message)

    def _show_progress(self, show):
        """Show or hide progress bar"""
        if show:
            self.progress.pack(fill=tk.X, pady=(5, 0))
            self.progress.start(10)
        else:
            self.progress.stop()
            self.progress.pack_forget()

    def cleanup(self):
        """Cleanup resources on exit"""
        self.process_queue.put(None)  # Signal worker to stop


def main():
    root = tk.Tk()
    
    # Set window icon (optional)
    try:
        root.iconbitmap(default='')
    except:
        pass
    
    app = ImageEnhancerApp(root)
    
    # Handle window resize for image scaling
    def on_resize(event):
        if app.original_image and not app.show_original and event.widget == app.canvas:
            app._schedule_update()
    
    root.bind("<Configure>", on_resize)
    
    # Cleanup on exit
    def on_closing():
        app.cleanup()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
