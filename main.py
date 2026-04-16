import pyttsx3
import PyPDF2
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import threading

class ModernButton(tk.Canvas):
    """Custom modern button with Apple-style design"""
    def __init__(self, parent, text, command, color="#0071e3", width=100, height=40, **kwargs):
        super().__init__(parent, width=width, height=height, bg=parent["bg"], 
                        highlightthickness=0, cursor="hand2")
        self.command = command
        self.color = color
        self.text = text
        self.normal_color = color
        self.hover_color = self.lighten_color(color)
        self.is_hovered = False
        
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
        self.draw()
    
    def lighten_color(self, color):
        """Lighten a hex color"""
        color = color.lstrip('#')
        r, g, b = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        r = min(int(r * 1.2), 255)
        g = min(int(g * 1.2), 255)
        b = min(int(b * 1.2), 255)
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def draw(self):
        self.delete("all")
        color = self.hover_color if self.is_hovered else self.normal_color
        self.create_oval(2, 2, self.winfo_width()-2, self.winfo_height()-2, 
                        fill=color, outline="", width=0)
        self.create_text(self.winfo_width()/2, self.winfo_height()/2, 
                        text=self.text, fill="white", font=("Helvetica", 11, "bold"))
    
    def on_enter(self, event):
        self.is_hovered = True
        self.draw()
    
    def on_leave(self, event):
        self.is_hovered = False
        self.draw()
    
    def on_click(self, event):
        if self.command:
            self.command()

class PDFAudiobookApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Audiobook Player")
        self.root.geometry("1000x750")
        self.root.minsize(900, 600)
        
        # Modern color scheme
        self.bg_color = "#FFFFFF"
        self.secondary_bg = "#F5F5F7"
        self.accent_color = "#0071e3"
        self.text_color = "#1D1D1F"
        self.secondary_text = "#86868B"
        
        self.root.config(bg=self.bg_color)
        
        self.book_path = None
        self.pdfreader = None
        self.pages = 0
        self.current_page = 0
        self.speaker = None
        self.is_playing = False
        self.is_paused = False
        self.pages_text = {}
        
        self.setup_ui()
        self.root.after(100, self.on_load)
    
    def setup_ui(self):
        # Main container with padding
        main_container = tk.Frame(self.root, bg=self.bg_color)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header section
        header = tk.Frame(main_container, bg=self.bg_color)
        header.pack(fill=tk.X, pady=(0, 20))
        
        title = tk.Label(header, text="Audiobook Player", font=("Helvetica", 28, "bold"), 
                        fg=self.text_color, bg=self.bg_color)
        title.pack(anchor=tk.W)
        
        subtitle = tk.Label(header, text="Convert your PDFs to audio with one click", 
                           font=("Helvetica", 13), fg=self.secondary_text, bg=self.bg_color)
        subtitle.pack(anchor=tk.W, pady=(5, 0))
        
        # File section
        file_section = tk.Frame(main_container, bg=self.secondary_bg, relief=tk.FLAT)
        file_section.pack(fill=tk.X, pady=(0, 20))
        self.create_rounded_frame(file_section, bg=self.secondary_bg)
        
        file_container = tk.Frame(file_section, bg=self.secondary_bg)
        file_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=12)
        
        file_top = tk.Frame(file_container, bg=self.secondary_bg)
        file_top.pack(fill=tk.X, pady=(0, 10))
        
        load_btn = ModernButton(file_top, "📁 Open PDF", self.load_pdf, width=120, height=36)
        load_btn.pack(side=tk.LEFT, padx=(0, 15))
        
        self.file_label = tk.Label(file_top, text="No PDF loaded", font=("Helvetica", 12), 
                                   fg=self.secondary_text, bg=self.secondary_bg)
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Controls section
        controls_section = tk.Frame(main_container, bg=self.secondary_bg)
        controls_section.pack(fill=tk.X, pady=(0, 20))
        self.create_rounded_frame(controls_section, bg=self.secondary_bg)
        
        controls_container = tk.Frame(controls_section, bg=self.secondary_bg)
        controls_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Playback controls
        playback_frame = tk.Frame(controls_container, bg=self.secondary_bg)
        playback_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.play_btn = ModernButton(playback_frame, "▶ Play", self.play, 
                                     color="#34C759", width=110, height=44)
        self.play_btn.pack(side=tk.LEFT, padx=5)
        
        self.pause_btn = ModernButton(playback_frame, "⏸ Pause", self.pause, 
                                      color="#FF9500", width=110, height=44)
        self.pause_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = ModernButton(playback_frame, "⏹ Stop", self.stop, 
                                     color="#FF3B30", width=110, height=44)
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Navigation and speed controls
        nav_frame = tk.Frame(controls_container, bg=self.secondary_bg)
        nav_frame.pack(fill=tk.X)
        
        # Start page
        nav_left = tk.Frame(nav_frame, bg=self.secondary_bg)
        nav_left.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 20))
        
        tk.Label(nav_left, text="Start Page", font=("Helvetica", 11, "bold"), 
                fg=self.text_color, bg=self.secondary_bg).pack(anchor=tk.W)
        
        self.start_page_spinbox = tk.Spinbox(nav_left, from_=1, to=1, width=8, 
                                            font=("Helvetica", 12), justify=tk.CENTER)
        self.start_page_spinbox.pack(anchor=tk.W, pady=(5, 0))
        
        # Current page display
        nav_center = tk.Frame(nav_frame, bg=self.secondary_bg)
        nav_center.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 20))
        
        tk.Label(nav_center, text="Current Page", font=("Helvetica", 11, "bold"), 
                fg=self.text_color, bg=self.secondary_bg).pack(anchor=tk.W)
        
        self.current_page_label = tk.Label(nav_center, text="0/0", font=("Helvetica", 14, "bold"), 
                                          fg=self.accent_color, bg=self.secondary_bg)
        self.current_page_label.pack(anchor=tk.W, pady=(5, 0))
        
        # Speed control
        speed_frame = tk.Frame(nav_frame, bg=self.secondary_bg)
        speed_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        tk.Label(speed_frame, text="Speech Speed", font=("Helvetica", 11, "bold"), 
                fg=self.text_color, bg=self.secondary_bg).pack(anchor=tk.W)
        
        speed_box = tk.Frame(speed_frame, bg=self.secondary_bg)
        speed_box.pack(anchor=tk.W, pady=(5, 0), fill=tk.X)
        
        self.speed_scale = tk.Scale(speed_box, from_=50, to=300, orient=tk.HORIZONTAL, 
                                   bg=self.secondary_bg, fg=self.text_color, 
                                   highlightthickness=0, troughcolor="#E5E5EA",
                                   command=self.update_speed_label, length=150)
        self.speed_scale.set(150)
        self.speed_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        self.speed_label = tk.Label(speed_box, text="150 wpm", font=("Helvetica", 11, "bold"), 
                                   fg=self.accent_color, bg=self.secondary_bg, width=10)
        self.speed_label.pack(side=tk.LEFT)
        
        # Text display
        text_section = tk.Frame(main_container, bg=self.secondary_bg)
        text_section.pack(fill=tk.BOTH, expand=True)
        self.create_rounded_frame(text_section, bg=self.secondary_bg)
        
        text_header = tk.Label(text_section, text="Page Content", font=("Helvetica", 12, "bold"), 
                              fg=self.text_color, bg=self.secondary_bg)
        text_header.pack(padx=15, pady=(15, 10), anchor=tk.W)
        
        self.text_widget = scrolledtext.ScrolledText(text_section, wrap=tk.WORD, 
                                                     font=("Menlo", 11), bg="#FFFFFF",
                                                     fg=self.text_color, relief=tk.FLAT,
                                                     highlightthickness=0, padx=10, pady=10)
        self.text_widget.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        self.text_widget.config(state=tk.DISABLED)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready to load a PDF")
        status_bar = tk.Label(self.root, textvariable=self.status_var, relief=tk.FLAT, 
                             anchor=tk.W, bg=self.secondary_bg, fg=self.secondary_text,
                             font=("Helvetica", 10), padx=20, pady=10)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
    
    def create_rounded_frame(self, frame, bg):
        """Add rounded appearance to frames"""
        frame.config(bg=bg, relief=tk.FLAT, bd=0)
        frame.config(highlightthickness=0)
    
    def on_load(self):
        """Initialize app with welcome message"""
        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.insert(tk.END, 
            "Welcome to Audiobook Player\n\n"
            "1. Click \"📁 Open PDF\" to select a PDF file\n"
            "2. Use \"Start Page\" to choose where to begin\n"
            "3. Adjust \"Speech Speed\" to your preference\n"
            "4. Click ▶ Play to start listening\n"
            "5. Use ⏸ Pause and ⏹ Stop as needed\n\n"
            "Your PDF text will appear here as you navigate through pages.")
        self.text_widget.config(state=tk.DISABLED)
    
    def load_pdf(self):
        file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")])
        if not file_path:
            return
        
        try:
            self.book_path = file_path
            self.pdfreader = PyPDF2.PdfReader(file_path)
            self.pages = len(self.pdfreader.pages)
            self.current_page = 0
            self.is_playing = False
            self.is_paused = False
            self.pages_text = {}
            
            # Update UI
            filename = file_path.split("/")[-1]
            self.file_label.config(text=filename, fg=self.text_color)
            self.start_page_spinbox.config(to=self.pages)
            self.start_page_spinbox.delete(0, tk.END)
            self.start_page_spinbox.insert(0, "1")
            self.current_page_label.config(text=f"1/{self.pages}")
            
            self.update_status(f"✓ PDF loaded: {self.pages} pages")
            self.display_page(0)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load PDF:\n{str(e)}")
            self.update_status(f"✗ Error loading PDF")
    
    def display_page(self, page_num):
        if not self.pdfreader or page_num >= self.pages:
            return
        
        try:
            if page_num not in self.pages_text:
                page = self.pdfreader.pages[page_num]
                self.pages_text[page_num] = page.extract_text()
            
            text = self.pages_text[page_num]
            
            self.text_widget.config(state=tk.NORMAL)
            self.text_widget.delete(1.0, tk.END)
            self.text_widget.insert(tk.END, text)
            self.text_widget.config(state=tk.DISABLED)
            self.text_widget.see(1.0)
            
            self.current_page = page_num
            self.current_page_label.config(text=f"{page_num + 1}/{self.pages}")
            
        except Exception as e:
            self.update_status(f"Error displaying page: {str(e)}")
    
    def update_speed_label(self, value):
        self.speed_label.config(text=f"{int(float(value))} wpm")
    
    def play(self):
        if not self.pdfreader:
            messagebox.showwarning("Warning", "Please load a PDF file first")
            return
        
        if self.is_playing and not self.is_paused:
            return
        
        if self.is_paused:
            self.is_paused = False
            self.update_status("Resuming playback...")
        
        try:
            start_page = int(self.start_page_spinbox.get()) - 1
            if start_page < 0:
                start_page = 0
            if start_page >= self.pages:
                start_page = self.pages - 1
        except:
            start_page = self.current_page
        
        threading.Thread(target=self._play_thread, args=(start_page,), daemon=True).start()
    
    def _play_thread(self, start_page):
        self.is_playing = True
        
        try:
            for page_num in range(start_page, self.pages):
                if not self.is_playing:
                    break
                
                if not self.is_paused:
                    self.display_page(page_num)
                    
                    self.speaker = pyttsx3.init()
                    speed = int(self.speed_scale.get())
                    self.speaker.setProperty('rate', speed)
                    
                    text = self.pages_text.get(page_num, "")
                    if text.strip():
                        self.update_status(f"▶ Playing page {page_num + 1}/{self.pages}")
                        self.speaker.say(text)
                        self.speaker.runAndWait()
                    
                    if not self.is_playing:
                        break
            
            if self.is_playing:
                self.update_status("✓ Playback finished!")
                self.is_playing = False
                
        except Exception as e:
            self.update_status(f"✗ Error during playback: {str(e)}")
            self.is_playing = False
    
    def pause(self):
        if self.is_playing:
            self.is_paused = True
            if self.speaker:
                self.speaker.stop()
            self.update_status("⏸ Paused")
    
    def stop(self):
        self.is_playing = False
        self.is_paused = False
        if self.speaker:
            self.speaker.stop()
        self.update_status("Stopped")
    
    def update_status(self, message):
        self.status_var.set(message)
        self.root.update_idletasks()

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFAudiobookApp(root)
    root.mainloop()