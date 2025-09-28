import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import sys
import subprocess
import threading
import queue
import time
from pygments import lex
from pygments.lexers import get_lexer_by_name, guess_lexer_for_filename
from pygments.token import Token
import json
import platform

# Set appearance mode and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class TropicCodeEditor:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Tropic Code Editor")
        self.root.geometry("1400x900")
        
        # Custom colors for unique theme
        self.colors = {
            'bg_primary': '#0a0f1b',
            'bg_secondary': '#141b2d',
            'bg_tertiary': '#1e2940',
            'accent': '#00d4ff',
            'accent_secondary': '#ff006e',
            'text_primary': '#e0e6ed',
            'text_secondary': '#a0a9b8',
            'success': '#00ff88',
            'warning': '#ffaa00',
            'error': '#ff3366',
            'border': '#2a3f5f'
        }
        
        self.current_file = None
        self.open_files = {}
        self.current_tab = None
        self.process = None
        self.output_queue = queue.Queue()
        self.current_terminal_tab = "terminal"  # terminal, output, or debug
        
        self.setup_ui()
        self.apply_custom_theme()
        self.setup_keyboard_shortcuts()
        
    def setup_ui(self):
        # Main container with gradient-like effect
        self.main_container = ctk.CTkFrame(self.root, fg_color=self.colors['bg_primary'])
        self.main_container.pack(fill="both", expand=True)
        
        # Top bar with unique design
        self.create_top_bar()
        
        # Main content area
        self.content_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=5, pady=(0, 5))
        
        # Left sidebar for file explorer
        self.create_sidebar()
        
        # Create main vertical splitter
        self.create_main_editor_area()
        
        # Bottom status bar
        self.create_status_bar()
        
    def create_top_bar(self):
        # Custom top bar with rounded corners and gradient effect
        self.top_bar = ctk.CTkFrame(
            self.main_container,
            height=50,
            fg_color=self.colors['bg_secondary'],
            corner_radius=0
        )
        self.top_bar.pack(fill="x", padx=0, pady=0)
        self.top_bar.pack_propagate(False)
        
        # Logo/Title area with custom font
        logo_frame = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        logo_frame.pack(side="left", padx=20, pady=10)
        
        # Animated-style title
        title = ctk.CTkLabel(
            logo_frame,
            text="◆ TROPIC",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=self.colors['accent']
        )
        title.pack(side="left", padx=(0, 5))
        
        subtitle = ctk.CTkLabel(
            logo_frame,
            text="Code Editor",
            font=ctk.CTkFont(size=14),
            text_color=self.colors['text_secondary']
        )
        subtitle.pack(side="left")
        
        # Menu buttons with hover effects
        menu_frame = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        menu_frame.pack(side="left", padx=50)
        
        menu_items = [
            ("File", self.show_file_menu),
            ("Edit", None),
            ("View", None),
            ("Run", self.run_current_file),
            ("Help", None)
        ]
        for item, command in menu_items:
            btn = ctk.CTkButton(
                menu_frame,
                text=item,
                width=60,
                height=30,
                fg_color="transparent",
                hover_color=self.colors['bg_tertiary'],
                text_color=self.colors['text_secondary'],
                font=ctk.CTkFont(size=13),
                command=command
            )
            btn.pack(side="left", padx=5)
            
        # Search bar with unique styling
        search_frame = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        search_frame.pack(side="right", padx=20)
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search...",
            width=200,
            height=32,
            fg_color=self.colors['bg_tertiary'],
            border_color=self.colors['accent'],
            border_width=1
        )
        self.search_entry.pack()
        
    def create_sidebar(self):
        # Sidebar with glass morphism effect
        self.sidebar = ctk.CTkFrame(
            self.content_frame,
            width=250,
            fg_color=self.colors['bg_secondary'],
            corner_radius=10
        )
        self.sidebar.pack(side="left", fill="y", padx=(5, 5))
        self.sidebar.pack_propagate(False)
        
        # Sidebar header
        sidebar_header = ctk.CTkFrame(
            self.sidebar,
            height=40,
            fg_color=self.colors['bg_tertiary'],
            corner_radius=10
        )
        sidebar_header.pack(fill="x", padx=10, pady=10)
        sidebar_header.pack_propagate(False)
        
        header_label = ctk.CTkLabel(
            sidebar_header,
            text="📁 Explorer",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.colors['text_primary']
        )
        header_label.pack(side="left", padx=10, pady=5)
        
        # File tree area
        self.file_tree_frame = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            corner_radius=10
        )
        self.file_tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Add some action buttons
        action_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent", height=40)
        action_frame.pack(fill="x", padx=10, pady=5)
        
        actions = [
            ("📂", self.open_folder, "Open Folder"),
            ("📄", self.new_file, "New File"),
            ("💾", self.save_file, "Save"),
            ("▶️", self.run_current_file, "Run")
        ]
        for icon, command, tooltip in actions:
            btn = ctk.CTkButton(
                action_frame,
                text=icon,
                width=40,
                height=30,
                fg_color=self.colors['bg_tertiary'],
                hover_color=self.colors['accent'],
                command=command,
                font=ctk.CTkFont(size=16)
            )
            btn.pack(side="left", padx=5)
            
    def create_main_editor_area(self):
        # Main area container (editor + terminal)
        self.main_area = ctk.CTkFrame(
            self.content_frame,
            fg_color="transparent"
        )
        self.main_area.pack(side="left", fill="both", expand=True)
        
        # Top area for editor
        self.editor_area = ctk.CTkFrame(
            self.main_area,
            fg_color="transparent"
        )
        self.editor_area.pack(fill="both", expand=True)
        
        # Create the editor
        self.create_editor_container()
        
        # Resizable divider
        self.create_resizable_divider()
        
        # Bottom terminal panel
        self.create_terminal_panel()
        
        # Initialize terminal size
        self.terminal_height = 250  # Default height
        self.update_terminal_size()
        
    def create_resizable_divider(self):
        """Create a draggable divider between editor and terminal"""
        self.divider = ctk.CTkFrame(
            self.main_area,
            height=5,
            fg_color=self.colors['border'],
            cursor="sb_v_double_arrow"
        )
        self.divider.pack(fill="x", pady=2)
        
        # Bind mouse events for resizing
        self.divider.bind('<Button-1>', self.start_resize)
        self.divider.bind('<B1-Motion>', self.do_resize)
        self.divider.bind('<ButtonRelease-1>', self.stop_resize)
        
        # Add hover effect
        self.divider.bind('<Enter>', lambda e: self.divider.configure(fg_color=self.colors['accent']))
        self.divider.bind('<Leave>', lambda e: self.divider.configure(fg_color=self.colors['border']))
        
    def start_resize(self, event):
        self.resize_start_y = event.y_root
        self.start_terminal_height = self.terminal_height
        
    def do_resize(self, event):
        delta = self.resize_start_y - event.y_root
        new_height = self.start_terminal_height + delta
        
        # Set minimum and maximum heights
        min_height = 100
        max_height = self.main_area.winfo_height() - 200
        
        if min_height <= new_height <= max_height:
            self.terminal_height = new_height
            self.update_terminal_size()
            
    def stop_resize(self, event):
        pass
        
    def update_terminal_size(self):
        """Update the terminal panel size"""
        if hasattr(self, 'terminal_panel'):
            self.terminal_panel.configure(height=self.terminal_height)
            
    def create_editor_container(self):
        # Main editor container with tabs
        self.editor_container = ctk.CTkFrame(
            self.editor_area,
            fg_color=self.colors['bg_secondary'],
            corner_radius=10
        )
        self.editor_container.pack(fill="both", expand=True, padx=5)
        
        # Custom tab bar
        self.tab_bar = ctk.CTkFrame(
            self.editor_container,
            height=40,
            fg_color=self.colors['bg_tertiary'],
            corner_radius=10
        )
        self.tab_bar.pack(fill="x", padx=10, pady=(10, 0))
        self.tab_bar.pack_propagate(False)
        
        self.tab_frame = ctk.CTkFrame(self.tab_bar, fg_color="transparent")
        self.tab_frame.pack(side="left", padx=5, pady=5)
        
        # Editor area with line numbers
        self.editor_frame = ctk.CTkFrame(
            self.editor_container,
            fg_color=self.colors['bg_primary'],
            corner_radius=10
        )
        self.editor_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Create text widget with custom styling
        self.create_text_editor()
        
    def create_text_editor(self):
        # Frame for line numbers and text editor
        editor_inner = ctk.CTkFrame(self.editor_frame, fg_color="transparent")
        editor_inner.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Line numbers
        self.line_numbers = tk.Text(
            editor_inner,
            width=4,
            padx=5,
            pady=5,
            bg=self.colors['bg_tertiary'],
            fg=self.colors['text_secondary'],
            font=("Consolas", 11),
            state="disabled",
            bd=0,
            highlightthickness=0
        )
        self.line_numbers.pack(side="left", fill="y")
        
        # Main text editor
        self.text_editor = tk.Text(
            editor_inner,
            bg=self.colors['bg_primary'],
            fg=self.colors['text_primary'],
            insertbackground=self.colors['accent'],
            selectbackground=self.colors['accent'],
            selectforeground=self.colors['bg_primary'],
            font=("Consolas", 11),
            padx=10,
            pady=5,
            bd=0,
            highlightthickness=0,
            wrap="none"
        )
        self.text_editor.pack(side="left", fill="both", expand=True)
        
        # Scrollbar
        scrollbar = ctk.CTkScrollbar(
            editor_inner,
            command=self.sync_scroll,
            fg_color=self.colors['bg_secondary'],
            button_color=self.colors['accent'],
            button_hover_color=self.colors['accent_secondary']
        )
        scrollbar.pack(side="right", fill="y")
        self.text_editor.config(yscrollcommand=scrollbar.set)
        
        # Bind events
        self.text_editor.bind('<KeyRelease>', self.on_key_release)
        self.text_editor.bind('<MouseWheel>', self.on_scroll)
        self.update_line_numbers()
        
    def create_terminal_panel(self):
        # Bottom terminal panel
        self.terminal_panel = ctk.CTkFrame(
            self.main_area,
            height=250,
            fg_color=self.colors['bg_secondary'],
            corner_radius=10
        )
        self.terminal_panel.pack(fill="x", padx=5, pady=(0, 5))
        self.terminal_panel.pack_propagate(False)
        
        # Panel header with tabs
        panel_header = ctk.CTkFrame(
            self.terminal_panel,
            height=40,
            fg_color=self.colors['bg_tertiary'],
            corner_radius=10
        )
        panel_header.pack(fill="x", padx=10, pady=(10, 5))
        panel_header.pack_propagate(False)
        
        # Tab buttons
        tab_frame = ctk.CTkFrame(panel_header, fg_color="transparent")
        tab_frame.pack(expand=True)
        
        self.terminal_tabs = {}
        tabs = ["Terminal", "Output", "Problems"]
        for tab_name in tabs:
            btn = ctk.CTkButton(
                tab_frame,
                text=tab_name,
                width=70,
                height=25,
                fg_color=self.colors['accent'] if tab_name == "Terminal" else "transparent",
                hover_color=self.colors['accent'],
                text_color=self.colors['bg_primary'] if tab_name == "Terminal" else self.colors['text_secondary'],
                font=ctk.CTkFont(size=12),
                command=lambda t=tab_name: self.switch_terminal_tab(t)
            )
            btn.pack(side="left", padx=2)
            self.terminal_tabs[tab_name] = btn
        
        # Terminal area with notebook for different views
        self.terminal_container = ctk.CTkFrame(
            self.terminal_panel,
            fg_color=self.colors['bg_primary'],
            corner_radius=10
        )
        self.terminal_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Create actual terminal widget
        self.create_terminal()
        
    def create_status_bar(self):
        # Status bar at bottom
        self.status_bar = ctk.CTkFrame(
            self.main_container,
            height=30,
            fg_color=self.colors['bg_tertiary'],
            corner_radius=0
        )
        self.status_bar.pack(fill="x", side="bottom")
        self.status_bar.pack_propagate(False)
        
        # Status items
        self.status_label = ctk.CTkLabel(
            self.status_bar,
            text="Ready",
            text_color=self.colors['text_secondary'],
            font=ctk.CTkFont(size=11)
        )
        self.status_label.pack(side="left", padx=20)
        
        # Right side status items
        right_status = ctk.CTkFrame(self.status_bar, fg_color="transparent")
        right_status.pack(side="right", padx=20)
        
        # Language indicator
        self.lang_label = ctk.CTkLabel(
            right_status,
            text="Python",
            text_color=self.colors['accent'],
            font=ctk.CTkFont(size=11, weight="bold")
        )
        self.lang_label.pack(side="left", padx=10)
        
        # Position indicator
        self.pos_label = ctk.CTkLabel(
            right_status,
            text="Ln 1, Col 1",
            text_color=self.colors['text_secondary'],
            font=ctk.CTkFont(size=11)
        )
        self.pos_label.pack(side="left", padx=10)
        
        # Encoding
        self.encoding_label = ctk.CTkLabel(
            right_status,
            text="UTF-8",
            text_color=self.colors['text_secondary'],
            font=ctk.CTkFont(size=11)
        )
        self.encoding_label.pack(side="left", padx=10)
        
    def apply_custom_theme(self):
        # Apply syntax highlighting colors
        self.syntax_tags = {
            'keyword': {'foreground': '#ff006e', 'font': ('Consolas', 11, 'bold')},
            'builtin': {'foreground': '#00d4ff'},
            'string': {'foreground': '#00ff88'},
            'comment': {'foreground': '#6c7a89', 'font': ('Consolas', 11, 'italic')},
            'function': {'foreground': '#ffaa00'},
            'class': {'foreground': '#ff6b9d', 'font': ('Consolas', 11, 'bold')},
            'number': {'foreground': '#c9f0ff'},
            'operator': {'foreground': '#ff9f1c'},
            'decorator': {'foreground': '#feca57'},
        }
        
        for tag, config in self.syntax_tags.items():
            self.text_editor.tag_config(tag, **config)
            
    def update_line_numbers(self):
        self.line_numbers.config(state="normal")
        self.line_numbers.delete("1.0", "end")
        
        line_count = self.text_editor.get("1.0", "end-1c").count('\n') + 1
        line_numbers_string = "\n".join(str(i) for i in range(1, line_count + 1))
        self.line_numbers.insert("1.0", line_numbers_string)
        self.line_numbers.config(state="disabled")
        
    def on_key_release(self, event=None):
        self.update_line_numbers()
        self.apply_syntax_highlighting()
        self.update_cursor_position()
        
    def on_scroll(self, event):
        self.line_numbers.yview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"
        
    def sync_scroll(self, *args):
        self.text_editor.yview(*args)
        self.line_numbers.yview(*args)
        
    def update_cursor_position(self):
        cursor_position = self.text_editor.index("insert")
        row, col = cursor_position.split('.')
        self.pos_label.configure(text=f"Ln {row}, Col {int(col)+1}")
        
    def apply_syntax_highlighting(self):
        content = self.text_editor.get("1.0", "end-1c")
        
        # Clear all tags
        for tag in self.syntax_tags.keys():
            self.text_editor.tag_remove(tag, "1.0", "end")
            
        if not content:
            return
            
        try:
            # Determine lexer based on file extension
            lexer_name = 'python'
            if self.current_file:
                ext = os.path.splitext(self.current_file)[1].lower()
                ext_map = {
                    '.py': 'python',
                    '.js': 'javascript',
                    '.html': 'html',
                    '.css': 'css',
                    '.java': 'java',
                    '.cpp': 'cpp',
                    '.c': 'c',
                    '.cs': 'csharp',
                    '.go': 'go',
                    '.rs': 'rust',
                    '.rb': 'ruby',
                    '.php': 'php',
                    '.swift': 'swift',
                    '.kt': 'kotlin',
                    '.ts': 'typescript',
                    '.jsx': 'javascript',
                    '.tsx': 'typescript',
                    '.sql': 'sql',
                    '.json': 'json',
                    '.xml': 'xml',
                    '.yaml': 'yaml',
                    '.yml': 'yaml',
                    '.md': 'markdown',
                    '.sh': 'bash',
                    '.bat': 'batch',
                }
                lexer_name = ext_map.get(ext, 'text')
                self.lang_label.configure(text=lexer_name.title())
                
            lexer = get_lexer_by_name(lexer_name)
            
            for token, text in lex(content, lexer):
                start_index = self.text_editor.search(text, "1.0", "end", count=tk.StringVar())
                if start_index:
                    end_index = f"{start_index}+{len(text)}c"
                    
                    if token in Token.Keyword:
                        self.text_editor.tag_add('keyword', start_index, end_index)
                    elif token in Token.Name.Builtin:
                        self.text_editor.tag_add('builtin', start_index, end_index)
                    elif token in Token.String:
                        self.text_editor.tag_add('string', start_index, end_index)
                    elif token in Token.Comment:
                        self.text_editor.tag_add('comment', start_index, end_index)
                    elif token in Token.Name.Function:
                        self.text_editor.tag_add('function', start_index, end_index)
                    elif token in Token.Name.Class:
                        self.text_editor.tag_add('class', start_index, end_index)
                    elif token in Token.Number:
                        self.text_editor.tag_add('number', start_index, end_index)
                    elif token in Token.Operator:
                        self.text_editor.tag_add('operator', start_index, end_index)
                    elif token in Token.Name.Decorator:
                        self.text_editor.tag_add('decorator', start_index, end_index)
        except:
            pass
            
    def open_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.load_directory_tree(folder_path)
            self.status_label.configure(text=f"Opened folder: {folder_path}")
            
    def load_directory_tree(self, path):
        # Clear existing tree
        for widget in self.file_tree_frame.winfo_children():
            widget.destroy()
            
        # Load directory structure
        self.display_directory(path, self.file_tree_frame, 0)
        
    def display_directory(self, path, parent, level):
        try:
            items = os.listdir(path)
            items.sort(key=lambda x: (not os.path.isdir(os.path.join(path, x)), x.lower()))
            
            for item in items:
                if item.startswith('.'):
                    continue
                    
                item_path = os.path.join(path, item)
                
                # Create frame for item
                item_frame = ctk.CTkFrame(parent, fg_color="transparent", height=30)
                item_frame.pack(fill="x", padx=(level*20, 0), pady=1)
                
                if os.path.isdir(item_path):
                    # Directory
                    btn = ctk.CTkButton(
                        item_frame,
                        text=f"📁 {item}",
                        fg_color="transparent",
                        hover_color=self.colors['bg_tertiary'],
                        text_color=self.colors['text_secondary'],
                        anchor="w",
                        font=ctk.CTkFont(size=12),
                        command=lambda p=item_path: self.toggle_directory(p, item_frame, level+1)
                    )
                    btn.pack(fill="x")
                else:
                    # File
                    icon = self.get_file_icon(item)
                    btn = ctk.CTkButton(
                        item_frame,
                        text=f"{icon} {item}",
                        fg_color="transparent",
                        hover_color=self.colors['bg_tertiary'],
                        text_color=self.colors['text_primary'],
                        anchor="w",
                        font=ctk.CTkFont(size=12),
                        command=lambda p=item_path: self.open_file(p)
                    )
                    btn.pack(fill="x")
        except PermissionError:
            pass
            
    def toggle_directory(self, path, parent_frame, level):
        # Simple directory expansion (can be improved with actual toggle logic)
        self.display_directory(path, parent_frame, level)
        
    def get_file_icon(self, filename):
        ext = os.path.splitext(filename)[1].lower()
        icons = {
            '.py': '🐍',
            '.js': '📜',
            '.html': '🌐',
            '.css': '🎨',
            '.json': '📋',
            '.txt': '📝',
            '.md': '📄',
            '.java': '☕',
            '.cpp': '⚙️',
            '.c': '⚙️',
            '.go': '🐹',
            '.rs': '🦀',
            '.rb': '💎',
        }
        return icons.get(ext, '📄')
        
    def new_file(self):
        self.current_file = None
        self.text_editor.delete("1.0", "end")
        self.add_tab("Untitled")
        self.status_label.configure(text="New file created")
        
    def open_file(self, filepath=None):
        if not filepath:
            filepath = filedialog.askopenfilename(
                filetypes=[("All Files", "*.*"),
                          ("Python Files", "*.py"),
                          ("JavaScript Files", "*.js"),
                          ("Text Files", "*.txt")]
            )
            
        if filepath:
            try:
                with open(filepath, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.text_editor.delete("1.0", "end")
                    self.text_editor.insert("1.0", content)
                    self.current_file = filepath
                    self.add_tab(os.path.basename(filepath))
                    self.status_label.configure(text=f"Opened: {filepath}")
                    self.apply_syntax_highlighting()
                    self.update_line_numbers()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to open file: {str(e)}")
                
    def save_file(self):
        if self.current_file:
            try:
                content = self.text_editor.get("1.0", "end-1c")
                with open(self.current_file, 'w', encoding='utf-8') as file:
                    file.write(content)
                self.status_label.configure(text=f"Saved: {self.current_file}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {str(e)}")
        else:
            self.save_as_file()
            
    def save_as_file(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("All Files", "*.*"),
                      ("Python Files", "*.py"),
                      ("JavaScript Files", "*.js"),
                      ("Text Files", "*.txt")]
        )
        if filepath:
            self.current_file = filepath
            self.save_file()
            self.update_tab_name(os.path.basename(filepath))
            
    def add_tab(self, name):
        # Create new tab button
        tab_btn = ctk.CTkButton(
            self.tab_frame,
            text=name,
            width=100,
            height=25,
            fg_color=self.colors['accent'],
            hover_color=self.colors['accent_secondary'],
            text_color=self.colors['bg_primary'],
            font=ctk.CTkFont(size=11, weight="bold"),
            corner_radius=5
        )
        tab_btn.pack(side="left", padx=2)
        self.current_tab = tab_btn
        
    def update_tab_name(self, name):
        if self.current_tab:
            self.current_tab.configure(text=name)
            
    def create_terminal(self):
        # Terminal header with controls
        terminal_header = ctk.CTkFrame(
            self.terminal_container,
            height=30,
            fg_color=self.colors['bg_tertiary']
        )
        terminal_header.pack(fill="x", padx=5, pady=(5, 0))
        terminal_header.pack_propagate(False)
        
        # Terminal controls
        control_frame = ctk.CTkFrame(terminal_header, fg_color="transparent")
        control_frame.pack(side="left", padx=10, pady=5)
        
        # Run button
        self.run_btn = ctk.CTkButton(
            control_frame,
            text="▶️ Run",
            width=60,
            height=20,
            fg_color=self.colors['success'],
            hover_color=self.colors['warning'],
            text_color=self.colors['bg_primary'],
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self.run_current_file
        )
        self.run_btn.pack(side="left", padx=2)
        
        # Stop button
        self.stop_btn = ctk.CTkButton(
            control_frame,
            text="⏹️ Stop",
            width=60,
            height=20,
            fg_color=self.colors['error'],
            hover_color=self.colors['accent_secondary'],
            text_color=self.colors['text_primary'],
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self.stop_terminal,
            state="disabled"
        )
        self.stop_btn.pack(side="left", padx=2)
        
        # Clear button
        clear_btn = ctk.CTkButton(
            control_frame,
            text="🗑️ Clear",
            width=60,
            height=20,
            fg_color=self.colors['bg_secondary'],
            hover_color=self.colors['bg_tertiary'],
            text_color=self.colors['text_secondary'],
            font=ctk.CTkFont(size=11),
            command=self.clear_terminal
        )
        clear_btn.pack(side="left", padx=2)
        
        # New Terminal button
        new_terminal_btn = ctk.CTkButton(
            control_frame,
            text="+ New",
            width=60,
            height=20,
            fg_color=self.colors['bg_secondary'],
            hover_color=self.colors['bg_tertiary'],
            text_color=self.colors['text_secondary'],
            font=ctk.CTkFont(size=11),
            command=self.start_terminal_session
        )
        new_terminal_btn.pack(side="left", padx=2)
        
        # Terminal output area with scrollbar
        terminal_frame = ctk.CTkFrame(self.terminal_container, fg_color="transparent")
        terminal_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.terminal_text = tk.Text(
            terminal_frame,
            bg=self.colors['bg_primary'],
            fg=self.colors['text_primary'],
            insertbackground=self.colors['accent'],
            selectbackground=self.colors['accent'],
            selectforeground=self.colors['bg_primary'],
            font=("Consolas", 10),
            padx=10,
            pady=5,
            bd=0,
            highlightthickness=0,
            wrap="word",
            state="normal"
        )
        self.terminal_text.pack(side="left", fill="both", expand=True)
        
        # Scrollbar for terminal
        terminal_scrollbar = ctk.CTkScrollbar(
            terminal_frame,
            command=self.terminal_text.yview,
            fg_color=self.colors['bg_secondary'],
            button_color=self.colors['accent'],
            button_hover_color=self.colors['accent_secondary']
        )
        terminal_scrollbar.pack(side="right", fill="y")
        self.terminal_text.config(yscrollcommand=terminal_scrollbar.set)
        
        # Configure terminal text tags
        self.terminal_text.tag_config('output', foreground=self.colors['text_primary'])
        self.terminal_text.tag_config('error', foreground=self.colors['error'])
        self.terminal_text.tag_config('success', foreground=self.colors['success'])
        self.terminal_text.tag_config('warning', foreground=self.colors['warning'])
        self.terminal_text.tag_config('info', foreground=self.colors['accent'])
        self.terminal_text.tag_config('input', foreground=self.colors['warning'])
        self.terminal_text.tag_config('prompt', foreground=self.colors['success'])
        
        # Bind key events for terminal input
        self.terminal_text.bind('<Key>', self.on_terminal_key)
        self.terminal_text.bind('<Return>', self.on_terminal_return)
        self.terminal_text.bind('<BackSpace>', self.on_terminal_backspace)
        
        # Initialize terminal state
        self.terminal_process = None
        self.python_process = None
        self.interactive_mode = False
        self.current_line = ""
        self.command_start = None
        self.terminal_running = False
        
        # Show initial prompt instead of starting shell
        self.terminal_write("Tropic Code Editor Terminal\n", 'success')
        self.terminal_write(f"Current directory: {os.getcwd()}\n", 'info')
        self.terminal_write("Type commands or press F5 to run current file\n\n", 'info')
        self.terminal_write("> ", 'prompt')
        
    def switch_terminal_tab(self, tab_name):
        # Update tab button colors
        for name, btn in self.terminal_tabs.items():
            if name == tab_name:
                btn.configure(
                    fg_color=self.colors['accent'],
                    text_color=self.colors['bg_primary']
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=self.colors['text_secondary']
                )
        self.current_terminal_tab = tab_name.lower()
        
    def run_current_file(self):
        if not self.current_file:
            self.terminal_write("No file to run. Please save the file first.\n", 'error')
            return
            
        # Save the file before running
        self.save_file()
        
        # Get the run command
        ext = os.path.splitext(self.current_file)[1].lower()
        
        # Build the command string
        if ext == '.py':
            command = f'python "{self.current_file}"'
        elif ext == '.js':
            command = f'node "{self.current_file}"'
        else:
            commands = self.get_run_command(self.current_file, ext)
            if not commands:
                self.terminal_write(f"Cannot run files with extension '{ext}'\n", 'error')
                return
            command = ' '.join(commands)
            
        # If we have a terminal session, use it
        if self.terminal_process and self.terminal_process.poll() is None:
            # Send command to terminal
            self.terminal_write(command, 'input')
            self.terminal_process.stdin.write(command + '\n')
            self.terminal_process.stdin.flush()
            self.terminal_text.insert('end', '\n')
        else:
            # No terminal session, execute directly
            self.terminal_write(f"Running: {os.path.basename(self.current_file)}\n", 'info')
            self.execute_command(command)
        
    def get_run_command(self, filepath, ext):
        """Get the appropriate run command for different file types"""
        # Map of file extensions to run commands
        ext_commands = {
            '.py': ['python', filepath],
            '.js': ['node', filepath],
            '.ts': ['ts-node', filepath],
            '.java': self.get_java_command(filepath),
            '.c': self.get_c_command(filepath),
            '.cpp': self.get_cpp_command(filepath),
            '.cs': ['dotnet', 'run', filepath],
            '.go': ['go', 'run', filepath],
            '.rs': ['cargo', 'run'],
            '.rb': ['ruby', filepath],
            '.php': ['php', filepath],
            '.swift': ['swift', filepath],
            '.kt': ['kotlin', filepath],
            '.r': ['Rscript', filepath],
            '.pl': ['perl', filepath],
            '.sh': ['bash', filepath] if platform.system() != 'Windows' else ['sh', filepath],
            '.bat': [filepath] if platform.system() == 'Windows' else None,
            '.ps1': ['powershell', '-File', filepath] if platform.system() == 'Windows' else None,
            '.lua': ['lua', filepath],
            '.dart': ['dart', 'run', filepath],
            '.scala': ['scala', filepath],
            '.jl': ['julia', filepath],
            '.ex': ['elixir', filepath],
            '.exs': ['elixir', filepath],
        }
        
        return ext_commands.get(ext)
        
    def get_java_command(self, filepath):
        """Compile and run Java file"""
        # For Java, we need to compile first
        class_name = os.path.splitext(os.path.basename(filepath))[0]
        dir_path = os.path.dirname(filepath)
        
        # Create a batch command to compile and run
        if platform.system() == 'Windows':
            return ['cmd', '/c', f'cd "{dir_path}" && javac "{os.path.basename(filepath)}" && java {class_name}']
        else:
            return ['sh', '-c', f'cd "{dir_path}" && javac "{os.path.basename(filepath)}" && java {class_name}']
            
    def get_c_command(self, filepath):
        """Compile and run C file"""
        exe_path = os.path.splitext(filepath)[0]
        if platform.system() == 'Windows':
            exe_path += '.exe'
            return ['cmd', '/c', f'gcc "{filepath}" -o "{exe_path}" && "{exe_path}"']
        else:
            return ['sh', '-c', f'gcc "{filepath}" -o "{exe_path}" && "{exe_path}"']
            
    def get_cpp_command(self, filepath):
        """Compile and run C++ file"""
        exe_path = os.path.splitext(filepath)[0]
        if platform.system() == 'Windows':
            exe_path += '.exe'
            return ['cmd', '/c', f'g++ "{filepath}" -o "{exe_path}" && "{exe_path}"']
        else:
            return ['sh', '-c', f'g++ "{filepath}" -o "{exe_path}" && "{exe_path}"']
            
    def run_process(self, command):
        """Run a process with full interactive I/O like VSCode"""
        def run():
            try:
                # Update button states
                self.run_btn.configure(state="disabled")
                self.stop_btn.configure(state="normal")
                
                # Set environment to use UTF-8 encoding
                env = os.environ.copy()
                env['PYTHONIOENCODING'] = 'utf-8'
                env['PYTHONUNBUFFERED'] = '1'  # Force unbuffered output
                
                # Use Windows-specific creation flags for better console handling
                if platform.system() == 'Windows':
                    import subprocess
                    CREATE_NO_WINDOW = 0x08000000
                    
                    self.process = subprocess.Popen(
                        command,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,  # Merge stderr with stdout
                        stdin=subprocess.PIPE,
                        text=True,
                        encoding='utf-8',
                        errors='replace',
                        bufsize=0,
                        env=env,
                        creationflags=CREATE_NO_WINDOW
                    )
                else:
                    self.process = subprocess.Popen(
                        command,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        stdin=subprocess.PIPE,
                        text=True,
                        encoding='utf-8',
                        errors='replace',
                        bufsize=0,
                        env=env
                    )
                
                # Enable input immediately
                self.waiting_for_input = True
                self.terminal_text.focus_set()
                
                # Read output with better handling for interactive programs
                def read_output():
                    import io
                    buffer = ""
                    
                    try:
                        # Set stdout to non-blocking mode if possible
                        import fcntl
                        import os as os_module
                        if hasattr(os_module, 'set_blocking'):
                            os_module.set_blocking(self.process.stdout.fileno(), False)
                    except:
                        pass  # Windows doesn't support this, but we'll handle it differently
                    
                    while self.process and self.process.poll() is None:
                        try:
                            # Try to read available data
                            if platform.system() == 'Windows':
                                # Windows-specific: read with timeout
                                import msvcrt
                                import time
                                
                                # Check if data is available
                                line = self.process.stdout.readline()
                                if line:
                                    self.terminal_write(line, 'output')
                                    # Check if this looks like an input prompt
                                    if line.rstrip().endswith('?') or 'name' in line.lower() or ':' in line:
                                        self.terminal_text.focus_set()
                                        self.root.update_idletasks()
                                else:
                                    time.sleep(0.01)  # Small delay to prevent CPU spinning
                            else:
                                # Unix-like systems
                                line = self.process.stdout.readline()
                                if line:
                                    self.terminal_write(line, 'output')
                                    
                        except IOError:
                            time.sleep(0.01)
                        except Exception as e:
                            break
                            
                    # Read any remaining output after process ends
                    try:
                        remaining = self.process.stdout.read()
                        if remaining:
                            self.terminal_write(remaining, 'output')
                    except:
                        pass
                
                # Start output reader thread
                output_thread = threading.Thread(target=read_output, daemon=True)
                output_thread.start()
                
                # Wait for process to complete
                return_code = self.process.wait()
                output_thread.join(timeout=1)
                
                # Show completion message
                self.terminal_write(f"\n{'-'*50}\n", 'info')
                if return_code == 0:
                    self.terminal_write(f"Process finished with exit code {return_code}\n", 'success')
                else:
                    self.terminal_write(f"Process terminated with exit code {return_code}\n", 'error')
                    
            except FileNotFoundError:
                self.terminal_write(f"\nError: Python interpreter not found. Make sure Python is installed and in PATH.\n", 'error')
            except Exception as e:
                self.terminal_write(f"\nError running process: {str(e)}\n", 'error')
            finally:
                # Reset state
                self.waiting_for_input = False
                self.process = None
                self.run_btn.configure(state="normal")
                self.stop_btn.configure(state="disabled")
                
        # Start the thread
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        
    def start_terminal_session(self):
        """Start an interactive terminal session like VSCode"""
        if self.terminal_process and self.terminal_process.poll() is None:
            return  # Terminal already running
            
        self.clear_terminal()
        
        # Determine the shell to use
        if platform.system() == 'Windows':
            # Try PowerShell first, then cmd
            shells = ['powershell.exe', 'cmd.exe']
        else:
            shells = ['/bin/bash', '/bin/sh']
            
        shell_cmd = shells[0]  # Use PowerShell on Windows by default
        
        try:
            # Start the shell process
            startupinfo = None
            if platform.system() == 'Windows':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
            
            self.terminal_process = subprocess.Popen(
                [shell_cmd],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='replace',
                bufsize=0,
                cwd=os.getcwd(),
                env=os.environ.copy(),
                startupinfo=startupinfo
            )
            
            self.terminal_running = True
            self.stop_btn.configure(state="normal")
            
            # Show welcome message
            self.terminal_write(f"Tropic Terminal - {shell_cmd}\n", 'success')
            self.terminal_write(f"Current directory: {os.getcwd()}\n\n", 'info')
            
            # Start reading output
            output_thread = threading.Thread(target=self.read_terminal_output, daemon=True)
            output_thread.start()
            
            # Show initial prompt
            self.show_prompt()
            
        except Exception as e:
            self.terminal_write(f"Failed to start terminal: {str(e)}\n", 'error')
            
    def read_terminal_output(self):
        """Read output from the terminal process"""
        while self.terminal_process and self.terminal_process.poll() is None:
            try:
                # Read one character at a time for real-time output
                char = self.terminal_process.stdout.read(1)
                if char:
                    self.terminal_write(char, 'output')
                    # Check if we're at a prompt
                    if char in ['>', '$', '#']:
                        self.root.after(10, self.show_prompt)
            except:
                break
                
        # Terminal has ended
        self.terminal_running = False
        self.stop_btn.configure(state="disabled")
        self.terminal_write("\nTerminal session ended\n", 'info')
        
    def show_prompt(self):
        """Show the terminal prompt"""
        if not self.terminal_running:
            return
            
        # Mark where command input starts
        self.command_start = self.terminal_text.index('end-1c')
        self.terminal_text.mark_set('input_start', self.command_start)
        self.terminal_text.see('end')
        
    def stop_terminal(self):
        """Stop the terminal or running process"""
        # Stop Python process if running
        if self.python_process:
            try:
                self.python_process.terminate()
                self.terminal_write("\nProcess terminated\n", 'warning')
            except:
                pass
            finally:
                self.python_process = None
                self.interactive_mode = False
                
        # Stop terminal process if running
        if self.terminal_process:
            try:
                self.terminal_process.terminate()
                self.terminal_write("\nTerminal terminated\n", 'warning')
            except:
                pass
            finally:
                self.terminal_process = None
                self.terminal_running = False
                
        self.stop_btn.configure(state="disabled")
                
    def stop_process(self):
        """Stop the currently running file process"""
        if self.process:
            try:
                self.process.terminate()
                self.terminal_write("\nProcess terminated by user\n", 'warning')
            except:
                pass
                
    def terminal_write(self, text, tag='output'):
        """Write text to terminal with specified tag"""
        self.terminal_text.insert('end', text, tag)
        self.terminal_text.see('end')
        self.root.update_idletasks()
        
    def on_terminal_key(self, event):
        """Handle keyboard input in terminal"""
        # Allow typing in terminal
        if event.char and event.char.isprintable():
            self.current_line += event.char
            return None  # Let the default handler insert the character
        elif event.keysym in ['Up', 'Down', 'Left', 'Right']:
            return None  # Allow arrow keys
        elif event.keysym == 'Tab':
            # Handle tab completion (basic)
            self.terminal_text.insert('end', '    ')
            self.current_line += '    '
            return "break"
        return None
    
    def on_terminal_backspace(self, event):
        """Handle backspace in terminal"""
        if self.current_line:
            # Check if we're not deleting past the prompt
            if self.command_start:
                current_pos = self.terminal_text.index('insert')
                if self.terminal_text.compare(current_pos, '>', self.command_start):
                    self.current_line = self.current_line[:-1]
                    return None  # Allow deletion
                else:
                    return "break"  # Prevent deletion before prompt
            else:
                self.current_line = self.current_line[:-1]
                return None
        return "break"
        
    def on_terminal_return(self, event):
        """Handle Return key in terminal"""
        # Check if we're in interactive Python mode
        if self.interactive_mode and self.python_process and self.python_process.poll() is None:
            # Send input to Python process
            try:
                user_input = self.current_line
                # Write to stdin in binary mode with proper encoding
                input_bytes = (user_input + '\n').encode('utf-8')
                self.python_process.stdin.write(input_bytes)
                self.python_process.stdin.flush()
                self.terminal_text.insert('end', '\n')
            except BrokenPipeError:
                self.terminal_write("\nProcess has ended\n", 'info')
                self.interactive_mode = False
            except Exception as e:
                self.terminal_write(f"\nError sending input: {str(e)}\n", 'error')
        else:
            # Normal command mode
            command = self.current_line.strip()
            self.terminal_text.insert('end', '\n')
            
            if command:
                # Execute the command
                self.execute_command(command)
            else:
                # Show new prompt after empty command
                self.terminal_write("> ", 'prompt')
            
        # Reset current line
        self.current_line = ""
        self.command_start = self.terminal_text.index('end-1c')
        
        return "break"
    
    def execute_command(self, command):
        """Execute a command in the terminal"""
        if not command:
            return
            
        # Don't show the command again, it's already visible
        
        # Check if this is a Python file to run interactively
        if command.startswith('python '):
            # Extract the Python file path
            parts = command.split(None, 1)  # Split on whitespace
            if len(parts) > 1:
                # Handle various path formats
                filepath = parts[1].strip().strip('"').strip("'")
                # Convert to proper path
                if os.path.exists(filepath):
                    # Run Python file with interactive support
                    self.run_python_interactive(filepath)
                    return
                else:
                    self.terminal_write(f"Error: File not found: {filepath}\n", 'error')
                    self.terminal_write("> ", 'prompt')
                    return
        
        # For non-interactive commands, run normally
        try:
            # Set up environment
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            
            # Create process for command execution
            process = subprocess.Popen(
                command,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.PIPE,
                text=True,
                encoding='utf-8',
                errors='replace',
                bufsize=0,
                env=env,
                cwd=os.getcwd()
            )
            
            # Store process reference
            self.command_process = process
            
            # Read output in a thread
            def read_output():
                while process.poll() is None:
                    line = process.stdout.readline()
                    if line:
                        self.terminal_write(line, 'output')
                        
                # Get any remaining output
                remaining = process.stdout.read()
                if remaining:
                    self.terminal_write(remaining, 'output')
                    
                # Show exit code
                if process.returncode != 0:
                    self.terminal_write(f"\nProcess exited with code {process.returncode}\n", 'error')
                    
            output_thread = threading.Thread(target=read_output, daemon=True)
            output_thread.start()
            
        except Exception as e:
            self.terminal_write(f"Error: {str(e)}\n", 'error')
    
    def run_python_interactive(self, filepath):
        """Run a Python file with full interactive support"""
        self.terminal_write(f"Running Python script: {filepath}\n", 'info')
        self.terminal_write("-" * 50 + "\n", 'info')
        
        try:
            # Clean up the filepath
            filepath = filepath.strip().strip('"').replace('/', '\\')
            
            # Set up environment for Python with proper encoding
            env = os.environ.copy()
            env['PYTHONUNBUFFERED'] = '1'
            env['PYTHONIOENCODING'] = 'utf-8:replace'
            env['PYTHONUTF8'] = '1'
            
            # Windows-specific: Use CREATE_NEW_CONSOLE to avoid encoding issues
            startupinfo = None
            creationflags = 0
            if platform.system() == 'Windows':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                # Don't use CREATE_NEW_CONSOLE, use default console
                creationflags = subprocess.CREATE_NO_WINDOW
            
            # Start Python process with proper configuration
            self.python_process = subprocess.Popen(
                [sys.executable, '-u', '-X', 'utf8', filepath],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdin=subprocess.PIPE,
                bufsize=0,
                universal_newlines=False,  # Use binary mode
                env=env,
                cwd=os.getcwd(),
                startupinfo=startupinfo,
                creationflags=creationflags
            )
            
            # Enable interactive mode
            self.interactive_mode = True
            self.stop_btn.configure(state="normal")
            
            # Create queues for output handling
            import queue
            self.output_queue = queue.Queue()
            
            # Read stdout in a separate thread
            def read_stdout():
                try:
                    while True:
                        byte = self.python_process.stdout.read(1)
                        if not byte:
                            break
                        try:
                            # Decode byte to string
                            char = byte.decode('utf-8', errors='replace')
                            self.output_queue.put(('stdout', char))
                        except:
                            pass
                except:
                    pass
                    
            # Read stderr in a separate thread
            def read_stderr():
                try:
                    while True:
                        byte = self.python_process.stderr.read(1)
                        if not byte:
                            break
                        try:
                            char = byte.decode('utf-8', errors='replace')
                            self.output_queue.put(('stderr', char))
                        except:
                            pass
                except:
                    pass
            
            # Start reader threads
            threading.Thread(target=read_stdout, daemon=True).start()
            threading.Thread(target=read_stderr, daemon=True).start()
            
            # Process output queue
            def process_output():
                buffer = ""
                while self.python_process and self.python_process.poll() is None:
                    try:
                        stream, char = self.output_queue.get(timeout=0.01)
                        if stream == 'stderr':
                            self.terminal_write(char, 'error')
                        else:
                            self.terminal_write(char, 'output')
                            buffer += char
                            
                            # Check if waiting for input
                            if buffer.endswith('? ') or buffer.endswith(': '):
                                self.terminal_text.focus_set()
                                buffer = ""
                    except queue.Empty:
                        continue
                    except:
                        break
                
                # Process any remaining output
                while not self.output_queue.empty():
                    try:
                        stream, char = self.output_queue.get_nowait()
                        if stream == 'stderr':
                            self.terminal_write(char, 'error')
                        else:
                            self.terminal_write(char, 'output')
                    except:
                        break
                
                # Process has ended
                if self.python_process:
                    return_code = self.python_process.poll()
                    self.terminal_write(f"\n{'-'*50}\n", 'info')
                    if return_code == 0:
                        self.terminal_write(f"Process finished successfully\n", 'success')
                    else:
                        self.terminal_write(f"Process exited with code {return_code}\n", 'error')
                
                self.interactive_mode = False
                self.python_process = None
                self.stop_btn.configure(state="disabled")
                
            # Start output processor thread
            threading.Thread(target=process_output, daemon=True).start()
            
        except Exception as e:
            self.terminal_write(f"Error running Python script: {str(e)}\n", 'error')
            self.interactive_mode = False
            self.python_process = None
        
    def clear_terminal(self):
        """Clear the terminal output"""
        self.terminal_text.delete('1.0', 'end')
        
            
    def setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts"""
        self.root.bind('<Control-n>', lambda e: self.new_file())
        self.root.bind('<Control-o>', lambda e: self.open_file())
        self.root.bind('<Control-s>', lambda e: self.save_file())
        self.root.bind('<Control-Shift-S>', lambda e: self.save_as_file())
        self.root.bind('<F5>', lambda e: self.run_current_file())
        self.root.bind('<Control-F5>', lambda e: self.stop_process())
        self.root.bind('<Control-l>', lambda e: self.clear_terminal())
        
    def show_file_menu(self):
        """Show file menu options (placeholder)"""
        pass
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = TropicCodeEditor()
    app.run()
