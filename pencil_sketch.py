import cv2
import numpy as np
from tkinter import Tk, filedialog, Label, Button, Scale, Frame, HORIZONTAL, StringVar, OptionMenu, Canvas, Scrollbar
from PIL import Image, ImageTk
import os


class SketchConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ Sketch Studio - Photo to Sketch Converter")
        self.root.geometry("1400x900")
        self.root.configure(bg="#1e1b4b")

        # Make window resizable
        self.root.minsize(1200, 700)

        # Variables
        self.image_path = None
        self.img_bgr = None
        self.img = None
        self.gray = None
        self.gray_inv = None
        self.current_sketch = None
        self.sketch_type = StringVar(value="Medium")

        # Camera variables
        self.camera = None
        self.camera_active = False
        self.camera_update_id = None

        # Create GUI
        self.create_header()
        self.create_controls()
        self.create_image_display()
        self.create_action_buttons()

    def create_header(self):
        """Create the header section"""
        header_frame = Frame(self.root, bg="#7c3aed", pady=20)
        header_frame.pack(fill="x", side="top")

        title = Label(
            header_frame,
            text="🎨 Sketch Studio",
            font=("Arial", 32, "bold"),
            bg="#7c3aed",
            fg="white"
        )
        title.pack()

        subtitle = Label(
            header_frame,
            text="Transform your photos into beautiful pencil sketches",
            font=("Arial", 14),
            bg="#7c3aed",
            fg="#e9d5ff"
        )
        subtitle.pack()

    def create_controls(self):
        """Create control panel"""
        control_frame = Frame(self.root, bg="#312e81", pady=20)
        control_frame.pack(fill="x", side="top", padx=20, pady=10)

        # Upload button
        upload_btn = Button(
            control_frame,
            text="📁 Upload Image",
            command=self.load_image,
            font=("Arial", 14, "bold"),
            bg="#8b5cf6",
            fg="white",
            activebackground="#7c3aed",
            activeforeground="white",
            padx=30,
            pady=10,
            relief="flat",
            cursor="hand2"
        )
        upload_btn.pack(side="left", padx=10)

        # Camera button
        self.camera_btn = Button(
            control_frame,
            text="📷 Start Camera",
            command=self.toggle_camera,
            font=("Arial", 14, "bold"),
            bg="#10b981",
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            padx=30,
            pady=10,
            relief="flat",
            cursor="hand2"
        )
        self.camera_btn.pack(side="left", padx=10)

        # Sketch type selector
        Label(
            control_frame,
            text="Sketch Style:",
            font=("Arial", 12, "bold"),
            bg="#312e81",
            fg="white"
        ).pack(side="left", padx=(30, 5))

        style_menu = OptionMenu(
            control_frame,
            self.sketch_type,
            "Soft (Blur=35)",
            "Medium (Blur=25)",
            "Hard (Blur=15)",
            "Sharpened",
            command=self.on_style_change
        )
        style_menu.config(
            font=("Arial", 11),
            bg="#8b5cf6",
            fg="white",
            activebackground="#7c3aed",
            activeforeground="white",
            width=18,
            relief="flat"
        )
        style_menu["menu"].config(bg="#8b5cf6", fg="white")
        style_menu.pack(side="left", padx=5)

        # Custom blur slider
        Label(
            control_frame,
            text="Custom Blur:",
            font=("Arial", 12, "bold"),
            bg="#312e81",
            fg="white"
        ).pack(side="left", padx=(30, 5))

        self.blur_slider = Scale(
            control_frame,
            from_=5,
            to=51,
            resolution=2,
            orient=HORIZONTAL,
            command=self.on_blur_change,
            font=("Arial", 10),
            bg="#312e81",
            fg="white",
            activebackground="#7c3aed",
            highlightthickness=0,
            troughcolor="#1e1b4b",
            length=200
        )
        self.blur_slider.set(25)
        self.blur_slider.pack(side="left", padx=5)

    def create_action_buttons(self):
        """Create action buttons at bottom - FIXED POSITION"""
        action_frame = Frame(self.root, bg="#312e81", pady=15)
        action_frame.pack(fill="x", side="bottom", padx=20, pady=10)

        # Save button
        self.save_btn = Button(
            action_frame,
            text="💾 Save Sketch",
            command=self.save_sketch,
            font=("Arial", 13, "bold"),
            bg="#10b981",
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            padx=25,
            pady=8,
            relief="flat",
            cursor="hand2",
            state="disabled"
        )
        self.save_btn.pack(side="left", padx=10)

        # Save all button
        self.save_all_btn = Button(
            action_frame,
            text="💾 Save All Variants",
            command=self.save_all_sketches,
            font=("Arial", 13, "bold"),
            bg="#3b82f6",
            fg="white",
            activebackground="#2563eb",
            activeforeground="white",
            padx=25,
            pady=8,
            relief="flat",
            cursor="hand2",
            state="disabled"
        )
        self.save_all_btn.pack(side="left", padx=10)

        # Capture button (for camera mode)
        self.capture_btn = Button(
            action_frame,
            text="📸 Capture Photo",
            command=self.capture_photo,
            font=("Arial", 13, "bold"),
            bg="#f59e0b",
            fg="white",
            activebackground="#d97706",
            activeforeground="white",
            padx=25,
            pady=8,
            relief="flat",
            cursor="hand2",
            state="disabled"
        )
        self.capture_btn.pack(side="left", padx=10)

        # Reset button
        reset_btn = Button(
            action_frame,
            text="🔄 Reset",
            command=self.reset,
            font=("Arial", 13, "bold"),
            bg="#ef4444",
            fg="white",
            activebackground="#dc2626",
            activeforeground="white",
            padx=25,
            pady=8,
            relief="flat",
            cursor="hand2"
        )
        reset_btn.pack(side="right", padx=10)

    def create_image_display(self):
        """Create image display area with scrolling"""
        # Container frame for images - fills remaining space
        container = Frame(self.root, bg="#1e1b4b")
        container.pack(fill="both", expand=True, padx=20, pady=10)

        # Create canvas with scrollbar
        canvas = Canvas(container, bg="#1e1b4b", highlightthickness=0)
        scrollbar = Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        canvas.configure(yscrollcommand=scrollbar.set)

        # Frame inside canvas
        self.scroll_frame = Frame(canvas, bg="#1e1b4b")
        canvas_window = canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")

        # Configure canvas scrolling
        def configure_scroll_region(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Center the frame if it's smaller than canvas
            canvas_width = event.width
            frame_width = self.scroll_frame.winfo_reqwidth()
            if frame_width < canvas_width:
                canvas.itemconfig(canvas_window, width=canvas_width)

        self.scroll_frame.bind("<Configure>", configure_scroll_region)
        canvas.bind("<Configure>", configure_scroll_region)

        # Mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", on_mousewheel)

        # Display frame inside scrollable area
        display_frame = Frame(self.scroll_frame, bg="#1e1b4b")
        display_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Original image
        left_frame = Frame(display_frame, bg="#312e81", relief="solid", borderwidth=2)
        left_frame.pack(side="left", fill="both", expand=True, padx=5)

        Label(
            left_frame,
            text="Original Photo",
            font=("Arial", 16, "bold"),
            bg="#312e81",
            fg="white",
            pady=10
        ).pack()

        self.original_label = Label(left_frame, bg="#1e1b4b")
        self.original_label.pack(fill="both", expand=True, padx=10, pady=10)

        # Sketch image
        right_frame = Frame(display_frame, bg="#312e81", relief="solid", borderwidth=2)
        right_frame.pack(side="right", fill="both", expand=True, padx=5)

        self.sketch_title = Label(
            right_frame,
            text="Sketch Result",
            font=("Arial", 16, "bold"),
            bg="#312e81",
            fg="white",
            pady=10
        )
        self.sketch_title.pack()

        self.sketch_label = Label(right_frame, bg="#1e1b4b")
        self.sketch_label.pack(fill="both", expand=True, padx=10, pady=10)

    def load_image(self):
        """Load image from file"""
        self.image_path = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp")]
        )

        if not self.image_path:
            return

        # Load and process image
        self.img_bgr = cv2.imread(self.image_path)
        self.img = cv2.cvtColor(self.img_bgr, cv2.COLOR_BGR2RGB)
        self.gray = cv2.cvtColor(self.img, cv2.COLOR_RGB2GRAY)
        self.gray_inv = 255 - self.gray

        # Display original image
        self.display_image(self.img, self.original_label)

        # Generate initial sketch
        self.update_sketch()

        # Enable buttons
        self.save_btn.config(state="normal")
        self.save_all_btn.config(state="normal")

    def create_sketch(self, blur_value):
        """Create pencil sketch with adjustable blur"""
        if blur_value % 2 == 0:
            blur_value += 1

        blur = cv2.GaussianBlur(self.gray_inv, (blur_value, blur_value), 0)
        sketch = cv2.divide(self.gray, 255 - blur, scale=256)
        return sketch

    def update_sketch(self):
        """Update sketch based on selected style"""
        if self.gray is None:
            return

        style = self.sketch_type.get()

        if "Soft" in style:
            self.current_sketch = self.create_sketch(35)
            title = "Soft Sketch (Blur=35)"
        elif "Medium" in style:
            self.current_sketch = self.create_sketch(25)
            title = "Medium Sketch (Blur=25)"
        elif "Hard" in style:
            self.current_sketch = self.create_sketch(15)
            title = "Hard Sketch (Blur=15)"
        elif "Sharpened" in style:
            medium_sketch = self.create_sketch(25)
            edges = cv2.Laplacian(self.gray, cv2.CV_8U, ksize=5)
            self.current_sketch = cv2.subtract(medium_sketch, edges)
            title = "Sharpened Sketch"
        else:  # Custom
            blur_val = self.blur_slider.get()
            self.current_sketch = self.create_sketch(blur_val)
            title = f"Custom Sketch (Blur={blur_val})"

        self.sketch_title.config(text=title)
        self.display_image(self.current_sketch, self.sketch_label, grayscale=True)

    def on_style_change(self, *args):
        """Handle style selection change"""
        self.update_sketch()

    def on_blur_change(self, value):
        """Handle blur slider change"""
        if self.gray is not None:
            blur_val = int(float(value))
            self.current_sketch = self.create_sketch(blur_val)
            self.sketch_title.config(text=f"Custom Sketch (Blur={blur_val})")
            self.display_image(self.current_sketch, self.sketch_label, grayscale=True)

    def display_image(self, img, label, grayscale=False):
        """Display image in label"""
        # Resize image to fit display - more conservative sizing
        max_width = 600
        max_height = 450

        if grayscale:
            h, w = img.shape
            img_rgb = cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
        else:
            h, w = img.shape[:2]
            img_rgb = img

        # Calculate resize ratio
        ratio = min(max_width / w, max_height / h)
        new_w = int(w * ratio)
        new_h = int(h * ratio)

        img_resized = cv2.resize(img_rgb, (new_w, new_h))
        img_pil = Image.fromarray(img_resized)
        img_tk = ImageTk.PhotoImage(img_pil)

        label.config(image=img_tk)
        label.image = img_tk

    def save_sketch(self):
        """Save current sketch"""
        if self.current_sketch is None:
            return

        save_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg")]
        )

        if save_path:
            cv2.imwrite(save_path, self.current_sketch)
            print(f"✔ Sketch saved: {save_path}")

    def save_all_sketches(self):
        """Save all sketch variants"""
        if self.gray is None:
            return

        # Get directory from user
        directory = filedialog.askdirectory(title="Select folder to save sketches")
        if not directory:
            return

        # Generate and save all variants
        soft_sketch = self.create_sketch(35)
        medium_sketch = self.create_sketch(25)
        hard_sketch = self.create_sketch(15)

        edges = cv2.Laplacian(self.gray, cv2.CV_8U, ksize=5)
        sharp_sketch = cv2.subtract(medium_sketch, edges)

        base_name = os.path.splitext(os.path.basename(self.image_path))[0]

        cv2.imwrite(os.path.join(directory, f"{base_name}_soft.png"), soft_sketch)
        cv2.imwrite(os.path.join(directory, f"{base_name}_medium.png"), medium_sketch)
        cv2.imwrite(os.path.join(directory, f"{base_name}_hard.png"), hard_sketch)
        cv2.imwrite(os.path.join(directory, f"{base_name}_sharpened.png"), sharp_sketch)

        print("✔ All sketches saved:")
        print(f"   - {base_name}_soft.png")
        print(f"   - {base_name}_medium.png")
        print(f"   - {base_name}_hard.png")
        print(f"   - {base_name}_sharpened.png")

    def reset(self):
        """Reset the application"""
        # Stop camera if active
        if self.camera_active:
            self.stop_camera()

        self.image_path = None
        self.img_bgr = None
        self.img = None
        self.gray = None
        self.gray_inv = None
        self.current_sketch = None

        self.original_label.config(image="")
        self.sketch_label.config(image="")
        self.sketch_title.config(text="Sketch Result")

        self.save_btn.config(state="disabled")
        self.save_all_btn.config(state="disabled")
        self.capture_btn.config(state="disabled")

    def toggle_camera(self):
        """Toggle camera on/off"""
        if self.camera_active:
            self.stop_camera()
        else:
            self.start_camera()

    def start_camera(self):
        """Start live camera feed"""
        self.camera = cv2.VideoCapture(0)

        if not self.camera.isOpened():
            print("❌ Error: Could not open camera")
            return

        self.camera_active = True
        self.camera_btn.config(text="⏹ Stop Camera", bg="#ef4444", activebackground="#dc2626")
        self.capture_btn.config(state="normal")

        # Disable upload while camera is active
        self.save_btn.config(state="disabled")
        self.save_all_btn.config(state="disabled")

        self.update_camera()

    def stop_camera(self):
        """Stop live camera feed"""
        if self.camera_update_id:
            self.root.after_cancel(self.camera_update_id)
            self.camera_update_id = None

        if self.camera:
            self.camera.release()
            self.camera = None

        self.camera_active = False
        self.camera_btn.config(text="📷 Start Camera", bg="#10b981", activebackground="#059669")
        self.capture_btn.config(state="disabled")

    def update_camera(self):
        """Update camera feed"""
        if not self.camera_active:
            return

        ret, frame = self.camera.read()

        if ret:
            # Convert BGR to RGB for display
            self.img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            self.img_bgr = frame

            # Create grayscale versions
            self.gray = cv2.cvtColor(self.img, cv2.COLOR_RGB2GRAY)
            self.gray_inv = 255 - self.gray

            # Display original
            self.display_image(self.img, self.original_label)

            # Create and display sketch in real-time
            style = self.sketch_type.get()

            if "Soft" in style:
                self.current_sketch = self.create_sketch(35)
            elif "Medium" in style:
                self.current_sketch = self.create_sketch(25)
            elif "Hard" in style:
                self.current_sketch = self.create_sketch(15)
            elif "Sharpened" in style:
                medium_sketch = self.create_sketch(25)
                edges = cv2.Laplacian(self.gray, cv2.CV_8U, ksize=5)
                self.current_sketch = cv2.subtract(medium_sketch, edges)
            else:  # Custom
                blur_val = self.blur_slider.get()
                self.current_sketch = self.create_sketch(blur_val)

            self.display_image(self.current_sketch, self.sketch_label, grayscale=True)

        # Schedule next update (30 FPS)
        self.camera_update_id = self.root.after(33, self.update_camera)

    def capture_photo(self):
        """Capture current camera frame"""
        if not self.camera_active or self.img is None:
            return

        # Stop camera
        self.stop_camera()

        # Enable save buttons
        self.save_btn.config(state="normal")
        self.save_all_btn.config(state="normal")

        # Update sketch one final time
        self.update_sketch()

        print("✔ Photo captured!")


# ==========================================
# MAIN APPLICATION
# ==========================================
if __name__ == "__main__":
    root = Tk()
    app = SketchConverterGUI(root)
    root.mainloop()