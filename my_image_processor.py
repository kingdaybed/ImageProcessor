from lib import *

class ModernImageProcessorApp:
    
    def __init__(self, root):
        self.root = root
        self.root.title("ImageFlow Pro - Professional Image Processing")
        self.root.geometry("1600x1000")
        self.root.configure(bg='#0a0a0f')
        
        self.colors = {
            'bg': '#050a05',
            'bg_gradient_1': '#0a1f0a',
            'bg_gradient_2': '#051405',
            'bg_gradient_3': '#0a2a0a',
            'card': '#0f1f0f',
            'card_light': '#1a2f1a',
            'card_glass': '#152515',
            'primary': '#00ff41',
            'primary_light': '#5cff7a',
            'primary_glow': '#00cc33',
            'secondary': '#008f11',
            'secondary_light': '#00b82a',
            'accent': '#39ff14',
            'accent_light': '#7aff5c',
            'accent_glow': '#2eb82e',
            'text': '#e8f5e8',
            'text_muted': '#6b8a6b',
            'border': '#1a3a1a',
            'border_light': '#2a5a2a',
            'border_glow': '#00ff41',
            'hover': '#1a2f1a',
            'hover_light': '#2a4a2a',
            'success': '#00ff88',
            'warning': '#aaff00',
            'error': '#ff4444',
            'canvas': '#020802',
            'canvas_grid': '#0a1a0a',
            'glass': '#0f1f0fcc',
            'glass_border': '#00ff4133',
            'glow': '#00ff66',
            'neon_green': '#00ff41',
            'neon_lime': '#aaff00',
            'neon_purple': '#bf00ff'
        }
        
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('TFrame', background=self.colors['bg'])
        self.style.configure('TLabel', background=self.colors['bg'], foreground=self.colors['text'], font=('Inter', 10))
        self.style.configure('Card.TFrame', background=self.colors['card'])
        self.style.configure('Card.TLabel', background=self.colors['card'], foreground=self.colors['text'])
        self.style.configure('Header.TLabel', font=('Inter', 13, 'bold'), foreground=self.colors['primary'])
        self.style.configure('Title.TLabel', font=('Inter', 22, 'bold'), foreground=self.colors['text'])
        self.style.configure('Tool.TButton', font=('Inter', 9), padding=8)
        self.style.configure('Action.TButton', font=('Inter', 10, 'bold'), padding=10)
        
        # Modern slider styling with purple theme
        self.style.configure('Horizontal.TScale', background=self.colors['card'], troughcolor=self.colors['hover'], 
                            slidercolor=self.colors['primary'])
        self.style.configure('TProgressbar', background=self.colors['primary'], troughcolor=self.colors['hover'])
        self.style.configure('TCombobox', fieldbackground=self.colors['card'], background=self.colors['card'], 
                            foreground=self.colors['text'], arrowcolor=self.colors['primary'])
        
        # Tooltip style
        self.style.configure('Tooltip.TLabel', background=self.colors['card_light'], 
                            foreground=self.colors['text'], font=('Inter', 9), padding=6)
        
        self.original_image = None
        self.filter_original_img = None
        self.last_filter_type = None
        self.active_filter_type = None
        self.current_image = None
        self.tk_photo = None
        self.processed_image = None
        self.display_cache = {}
        
        self.comparison_mode = False
        self.tk_photo_original = None
        
        self.selection_start = None
        self.selection_end = None
        self.selection_rect = None
        self.selection_active = False
        self.segmentation_original = None
        self._last_segmentation_info = {}
        self._segmentation_pending = False
        self.color_filter_original = None
        
        self.operation_queue = queue.Queue()
        self.is_processing = False
        
        self.color_filters = [
            "Red Filter", "Green Filter", "Blue Filter",
            "Cyan Filter", "Magenta Filter", "Yellow Filter",
            "Orange Filter", "Purple Filter", "Pink Filter",
            "Teal Filter", "Lime Filter", "Sepia Filter"
        ]
        
        self.create_ui()
        self.setup_keyboard_shortcuts()
        self.start_operation_thread()
        
    def create_ui(self):
        # Main container with digital rain background
        main_container = tk.Frame(self.root, bg=self.colors['bg'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Matrix digital rain background
        self.bg_canvas = tk.Canvas(main_container, bg=self.colors['bg'], highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Create matrix background effect
        self._create_matrix_background()
        
        # Content frame
        content_frame = tk.Frame(main_container, bg='', highlightthickness=0)
        content_frame.place(x=0, y=0, relwidth=1, relheight=1)
        
        # === MATRIX STYLE HEADER ===
        top_bar = tk.Frame(content_frame, bg=self.colors['card'], height=64)
        top_bar.pack(fill=tk.X, padx=8, pady=8)
        top_bar.pack_propagate(False)
        
        # Brand with matrix aesthetic
        brand = tk.Frame(top_bar, bg=self.colors['card'])
        brand.pack(side=tk.LEFT, padx=20)
        
        # Glowing accent bar
        tk.Frame(brand, bg=self.colors['primary'], width=4, height=32).pack(side=tk.LEFT, pady=16)
        
        tk.Label(brand, text="▮", font=('Courier', 20, 'bold'), 
                bg=self.colors['card'], fg=self.colors['primary']).pack(side=tk.LEFT, padx=(8, 4), pady=16)
        
        # === HORIZONTAL CATEGORY TABS ===
        tab_container = tk.Frame(top_bar, bg=self.colors['card'])
        tab_container.pack(side=tk.LEFT, fill=tk.Y, padx=(30, 0))
        
        self.current_category = tk.StringVar(value="basic")
        self.category_buttons = {}
        
        tab_buttons = [
            ("basic", "Basic", "Basic Tools"),
            ("threshold", "Threshold", "Threshold"),
            ("filters", "Filters", "Filters"),
            ("color", "Color", "Color Filters"),
            ("analysis", "Analysis", "Analysis"),
            ("geometry", "Geometry", "Geometry"),
            ("histograms", "Histograms", "Histograms"),
            ("convolution", "Convolve", "Convolve")
        ]
        
        for cat_id, label, tooltip in tab_buttons:
            btn = self._create_matrix_tab_btn(tab_container, label, cat_id, tooltip)
            btn.pack(side=tk.LEFT, padx=4)
            self.category_buttons[cat_id] = btn
        
        self._highlight_category("basic")
        
        # Quick actions
        quick_actions = tk.Frame(top_bar, bg=self.colors['card'])
        quick_actions.pack(side=tk.RIGHT, padx=20)
        
        self._create_matrix_btn(quick_actions, "LOAD", self.load_image, self.colors['primary']).pack(side=tk.LEFT, padx=4)
        self._create_matrix_btn(quick_actions, "SAVE", self.save_image, self.colors['success']).pack(side=tk.LEFT, padx=4)
        self._create_matrix_btn(quick_actions, "RESET", self.reset_image, self.colors['warning']).pack(side=tk.LEFT, padx=4)
        
        # === MAIN WORKSPACE ===
        workspace = tk.Frame(content_frame, bg=self.colors['bg'])
        workspace.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))
        
        # === CENTER: MAIN PREVIEW PANELS (Side by Side) ===
        center_panel = tk.Frame(workspace, bg=self.colors['bg'])
        center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=12, pady=12)
        
        # Original Preview (Left of center)
        orig_frame = tk.Frame(center_panel, bg=self.colors['card'], 
                             highlightbackground=self.colors['border'], highlightthickness=1)
        orig_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))
        
        orig_header = tk.Frame(orig_frame, bg=self.colors['card'])
        orig_header.pack(fill=tk.X, padx=12, pady=8)
        
        tk.Label(orig_header, text="◉", font=('Courier', 11, 'bold'), 
                bg=self.colors['card'], fg=self.colors['success']).pack(side=tk.LEFT)
        tk.Label(orig_header, text="ORIGINAL", font=('Courier', 11, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(side=tk.LEFT, padx=6)
        
        self.orig_preview_frame = tk.Frame(orig_frame, bg=self.colors['card_light'],
                                          highlightbackground=self.colors['border'], 
                                          highlightthickness=1)
        self.orig_preview_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))
        
        self.orig_preview_canvas = tk.Canvas(self.orig_preview_frame, bg=self.colors['card_light'],
                                            highlightthickness=0, bd=0)
        self.orig_preview_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Alias for compatibility with existing code
        self.image_canvas = self.orig_preview_canvas
        
        # Edited Preview (Right of center)
        edited_frame = tk.Frame(center_panel, bg=self.colors['card'],
                               highlightbackground=self.colors['border'], highlightthickness=1)
        edited_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(6, 0))
        
        edited_header = tk.Frame(edited_frame, bg=self.colors['card'])
        edited_header.pack(fill=tk.X, padx=12, pady=8)
        
        tk.Label(edited_header, text="◉", font=('Courier', 11, 'bold'), 
                bg=self.colors['card'], fg=self.colors['accent']).pack(side=tk.LEFT)
        tk.Label(edited_header, text="EDITED", font=('Courier', 11, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(side=tk.LEFT, padx=6)
        
        self.edited_preview_frame = tk.Frame(edited_frame, bg=self.colors['card_light'],
                                            highlightbackground=self.colors['border'], 
                                            highlightthickness=1)
        self.edited_preview_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))
        
        self.edited_preview_canvas = tk.Canvas(self.edited_preview_frame, bg=self.colors['card_light'],
                                                highlightthickness=0, bd=0)
        self.edited_preview_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Filter control panel (floating at bottom of center panel)
        self.filter_control_frame = tk.Frame(center_panel, bg=self.colors['card_light'],
                                            highlightbackground=self.colors['border_light'],
                                            highlightthickness=1)
        
        filter_content = tk.Frame(self.filter_control_frame, bg=self.colors['card_light'])
        filter_content.pack(padx=16, pady=12)
        
        filter_header = tk.Frame(filter_content, bg=self.colors['card_light'])
        filter_header.pack(fill=tk.X)
        
        self.filter_name_label = tk.Label(filter_header, text="No filter active",
                                          font=('Inter', 12, 'bold'), 
                                          bg=self.colors['card_light'],
                                          fg=self.colors['text_muted'])
        self.filter_name_label.pack(side=tk.LEFT)
        
        filter_close = tk.Label(filter_header, text="✕", font=('Inter', 12),
                               bg=self.colors['card_light'], fg=self.colors['text_muted'],
                               cursor='hand2')
        filter_close.pack(side=tk.RIGHT)
        filter_close.bind('<Button-1>', lambda e: self.hide_filter_control())
        
        # Intensity slider row
        slider_row = tk.Frame(filter_content, bg=self.colors['card_light'])
        slider_row.pack(fill=tk.X, pady=(8, 0))
        
        tk.Label(slider_row, text="Intensity", font=('Inter', 10),
                bg=self.colors['card_light'], fg=self.colors['text_muted']).pack(side=tk.LEFT)
        
        self.intensity_label = tk.Label(slider_row, text="100%", font=('Inter', 10, 'bold'),
                                        bg=self.colors['card_light'], fg=self.colors['primary'])
        self.intensity_label.pack(side=tk.RIGHT)
        
        self.intensity_var = tk.DoubleVar(value=100)
        self.intensity_slider = ttk.Scale(filter_content, from_=0, to=200,
                                          orient=tk.HORIZONTAL, variable=self.intensity_var,
                                          command=self.on_intensity_change, length=200)
        self.intensity_slider.pack(fill=tk.X, pady=(4, 0))
        
        # === RIGHT PROPERTIES PANEL ===
        self.props_panel = tk.Frame(workspace, bg=self.colors['card'], width=240)
        self.props_panel.pack(side=tk.RIGHT, fill=tk.Y)
        self.props_panel.pack_propagate(False)
        
        # Panel header
        props_header = tk.Frame(self.props_panel, bg=self.colors['card'])
        props_header.pack(fill=tk.X, padx=16, pady=(0, 12))
        
        tk.Label(props_header, text="◈", font=('Inter', 12), 
                bg=self.colors['card'], fg=self.colors['primary']).pack(side=tk.LEFT)
        tk.Label(props_header, text="Properties", font=('Inter', 12, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(side=tk.LEFT, padx=8)
        
        # Properties content area
        self.props_content = tk.Frame(self.props_panel, bg=self.colors['card'])
        self.props_content.pack(fill=tk.BOTH, expand=True, padx=16)
        
        # Default properties info
        self._show_default_properties()
        
        # Create a dummy tools_panel to prevent errors (tools now in properties panel)
        # This must be created AFTER _show_default_properties so it doesn't get destroyed
        self.tools_panel = tk.Frame(self.props_content, bg=self.colors['card'])
        self.tools_panel.pack(fill=tk.X)
        
        # === BOTTOM STATUS BAR ===
        status_bar = tk.Frame(main_container, bg=self.colors['card'], height=32)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        status_bar.pack_propagate(False)
        
        # Status with icon
        status_left = tk.Frame(status_bar, bg=self.colors['card'])
        status_left.pack(side=tk.LEFT, padx=16, pady=6)
        
        self.status_indicator = tk.Label(status_left, text="●", font=('Inter', 8),
                                         bg=self.colors['card'], fg=self.colors['success'])
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 6))
        
        self.status_var = tk.StringVar(value="Ready")
        tk.Label(status_left, textvariable=self.status_var, font=('Inter', 9),
                bg=self.colors['card'], fg=self.colors['text_muted']).pack(side=tk.LEFT)
        
        # Image info on right
        info_right = tk.Frame(status_bar, bg=self.colors['card'])
        info_right.pack(side=tk.RIGHT, padx=16, pady=6)
        
        self.info_var = tk.StringVar(value="No image")
        tk.Label(info_right, textvariable=self.info_var, font=('Inter', 9),
                bg=self.colors['card'], fg=self.colors['primary']).pack(side=tk.LEFT)
        
        # Progress bar (hidden by default)
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(status_bar, variable=self.progress_var,
                                           maximum=100, mode='determinate', length=100)
        
        # Initialize
        self.show_basic_tools()
        
    def _create_primary_btn(self, parent, text, command, color):
        btn = tk.Button(parent, text=text, font=('Inter', 10, 'bold'),
                       bg=color, fg='white', activebackground=self.colors['hover_light'],
                       activeforeground='white', relief=tk.FLAT, padx=20, pady=6,
                       cursor='hand2', command=command,
                       highlightthickness=0, bd=0)
        btn.pack(side=tk.LEFT, padx=4)
        
        # Add rounded corners using configure
        btn.configure(bg=color)
        
        # Hover effects
        def on_enter(e):
            btn.configure(bg=self.colors['hover_light'] if color != self.colors['secondary'] else '#7d8590')
        def on_leave(e):
            btn.configure(bg=color)
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        return btn
        
    def _create_secondary_btn(self, parent, text, command):
        btn = tk.Button(parent, text=text, font=('Inter', 9),
                       bg=self.colors['hover'], fg=self.colors['text'],
                       activebackground=self.colors['primary'],
                       activeforeground='white', relief=tk.FLAT, padx=16, pady=6,
                       cursor='hand2', command=command,
                       highlightthickness=0, bd=0)
        btn.pack(side=tk.LEFT, padx=4)
        
        # Hover effects
        def on_enter(e):
            btn.configure(bg=self.colors['hover_light'])
        def on_leave(e):
            btn.configure(bg=self.colors['hover'])
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        return btn
        
    def _create_nav_btn(self, parent, text, cat_id):
        def on_click():
            self._highlight_category(cat_id)
            commands = {
                'basic': self.show_basic_tools,
                'threshold': self.show_threshold_tools,
                'filters': self.show_filter_tools,
                'analysis': self.show_analysis_tools,
                'geometry': self.show_geometry_tools,
                'histograms': self.show_histogram_tools,
                'convolution': self.show_convolution_tools
            }
            commands[cat_id]()
        
        # Create frame for icon + text
        btn = tk.Button(parent, text=text, font=('Inter', 11),
                       bg=self.colors['card'], fg=self.colors['text_muted'],
                       activebackground=self.colors['hover'],
                       activeforeground=self.colors['text'],
                       relief=tk.FLAT, padx=12, pady=8, cursor='hand2',
                       command=on_click, anchor=tk.W,
                       highlightthickness=0, bd=0)
        
        # Hover effects with smooth transition
        def on_enter(e):
            if self.current_category.get() != cat_id:
                btn.configure(bg=self.colors['hover'], fg=self.colors['text'])
        def on_leave(e):
            if self.current_category.get() != cat_id:
                btn.configure(bg=self.colors['card'], fg=self.colors['text_muted'])
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        return btn
        
    def _highlight_category(self, cat_id):
        for bid, button in self.category_buttons.items():
            if bid == cat_id:
                button.configure(bg=self.colors['primary'], fg=self.colors['bg'],
                               font=('Courier', 10, 'bold'))
            else:
                button.configure(bg=self.colors['card'], fg=self.colors['text_muted'],
                               font=('Courier', 10))
        self.current_category.set(cat_id)
        
    def _create_icon_btn(self, parent, icon, command, color, tooltip=None):
        btn = tk.Button(parent, text=icon, font=('Inter', 14),
                       bg=self.colors['card'], fg=color,
                       activebackground=self.colors['hover_light'],
                       activeforeground=color, relief=tk.FLAT,
                       padx=10, pady=6, cursor='hand2', command=command,
                       highlightthickness=0, bd=0)
        
        # Glow hover effect
        def on_enter(e):
            btn.configure(bg=self.colors['hover_light'], fg=color,
                         highlightbackground=color, highlightthickness=2)
        def on_leave(e):
            btn.configure(bg=self.colors['card'], fg=color,
                         highlightthickness=0)
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        if tooltip:
            self._create_tooltip(btn, tooltip)
        
        return btn
        
    def _create_matrix_background(self):
        # Create matrix digital rain effect with vertical lines
        self.matrix_lines = []
        import random
        
        for i in range(30):
            x = random.randint(0, 1600)
            speed = random.randint(2, 8)
            length = random.randint(50, 200)
            opacity = random.choice(['#0a3a0a', '#0f4f0f', '#1a5a1a', '#0a2a0a'])
            
            line = self.bg_canvas.create_line(
                x, -length, x, 0,
                fill=opacity, width=2
            )
            self.matrix_lines.append({
                'id': line, 'x': x, 'y': -length,
                'speed': speed, 'length': length,
                'opacity': opacity
            })
        
        self._animate_matrix()
    
    def _animate_matrix(self):
        if hasattr(self, 'bg_canvas') and self.bg_canvas.winfo_exists():
            import random
            
            for line in self.matrix_lines:
                line['y'] += line['speed']
                
                if line['y'] > 1000:
                    line['y'] = -line['length']
                    line['x'] = random.randint(0, 1600)
                
                self.bg_canvas.coords(
                    line['id'],
                    line['x'], line['y'],
                    line['x'], line['y'] + line['length']
                )
            
            self.root.after(50, self._animate_matrix)
    
    def _create_matrix_tab_btn(self, parent, label, cat_id, tooltip):
        def on_click():
            self._highlight_category(cat_id)
            commands = {
                'basic': self.show_basic_tools,
                'threshold': self.show_threshold_tools,
                'filters': self.show_filter_tools,
                'color': self.show_color_filter_tools,
                'analysis': self.show_analysis_tools,
                'geometry': self.show_geometry_tools,
                'histograms': self.show_histogram_tools,
                'convolution': self.show_convolution_tools
            }
            commands[cat_id]()
            self._update_props_panel(cat_id)
        
        btn = tk.Button(parent, text=label, font=('Courier', 10),
                       bg=self.colors['card'], fg=self.colors['text_muted'],
                       activebackground=self.colors['hover_light'],
                       activeforeground=self.colors['primary'],
                       relief=tk.FLAT, padx=12, pady=6,
                       cursor='hand2', command=on_click,
                       highlightthickness=0, bd=0)
        
        # Matrix hover effect
        def on_enter(e):
            if self.current_category.get() != cat_id:
                btn.configure(bg=self.colors['hover'], fg=self.colors['primary'])
        def on_leave(e):
            if self.current_category.get() != cat_id:
                btn.configure(bg=self.colors['card'], fg=self.colors['text_muted'])
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        self._create_tooltip(btn, tooltip)
        
        return btn
    
    def _create_matrix_btn(self, parent, label, command, color):
        btn = tk.Button(parent, text=label, font=('Courier', 9, 'bold'),
                       bg=self.colors['card_light'], fg=color,
                       activebackground=color,
                       activeforeground=self.colors['bg'],
                       relief=tk.FLAT, padx=10, pady=4,
                       cursor='hand2', command=command,
                       highlightthickness=1,
                       highlightbackground=self.colors['border'])
        
        # Glow effect on hover
        def on_enter(e):
            btn.configure(highlightbackground=color, highlightthickness=2)
        def on_leave(e):
            btn.configure(highlightbackground=self.colors['border'], highlightthickness=1)
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        return btn
    
    def _create_icon_tool_btn(self, parent, icon, cat_id, tooltip):
        def on_click():
            self._highlight_icon_category(cat_id)
            commands = {
                'basic': self.show_basic_tools,
                'threshold': self.show_threshold_tools,
                'filters': self.show_filter_tools,
                'color': self.show_color_filter_tools,
                'analysis': self.show_analysis_tools,
                'geometry': self.show_geometry_tools,
                'histograms': self.show_histogram_tools,
                'convolution': self.show_convolution_tools
            }
            commands[cat_id]()
            self._update_props_panel(cat_id)
        
        btn = tk.Button(parent, text=icon, font=('Inter', 16),
                       bg=self.colors['card'], fg=self.colors['text_muted'],
                       activebackground=self.colors['hover_light'],
                       activeforeground=self.colors['primary'],
                       relief=tk.FLAT, width=3, height=1,
                       cursor='hand2', command=on_click,
                       highlightthickness=0, bd=0)
        
        # Glow hover effect
        def on_enter(e):
            if self.current_category.get() != cat_id:
                btn.configure(bg=self.colors['hover'], fg=self.colors['primary'],
                            highlightbackground=self.colors['primary_glow'],
                            highlightthickness=2)
        def on_leave(e):
            if self.current_category.get() != cat_id:
                btn.configure(bg=self.colors['card'], fg=self.colors['text_muted'],
                            highlightthickness=0)
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        # Tooltip
        self._create_tooltip(btn, tooltip)
        
        return btn
        
    def _create_tooltip(self, widget, text):
        def on_enter(e):
            x, y, _, _ = widget.bbox('insert')
            x += widget.winfo_rootx() + 25
            y += widget.winfo_rooty() + 25
            
            self.tooltip = tk.Toplevel(widget)
            self.tooltip.wm_overrideredirect(True)
            self.tooltip.wm_geometry(f'+{x}+{y}')
            
            label = tk.Label(self.tooltip, text=text,
                           bg=self.colors['card_light'], fg=self.colors['text'],
                           font=('Inter', 9), padx=8, pady=4,
                           highlightbackground=self.colors['border'],
                           highlightthickness=1)
            label.pack()
            
        def on_leave(e):
            if hasattr(self, 'tooltip'):
                self.tooltip.destroy()
                
        widget.bind('<Enter>', on_enter)
        widget.bind('<Leave>', on_leave)
        
    def _show_default_properties(self):
        for widget in self.props_content.winfo_children():
            widget.destroy()
            
        tk.Label(self.props_content, text="Load an image",
                font=('Inter', 11), bg=self.colors['card'],
                fg=self.colors['text_muted']).pack(pady=20)
                
        # Reset preview canvases
        if hasattr(self, 'orig_preview_canvas'):
            self.orig_preview_canvas.delete("all")
        if hasattr(self, 'edited_preview_canvas'):
            self.edited_preview_canvas.delete("all")
                
    def _update_props_panel(self, cat_id):
        for widget in self.props_content.winfo_children():
            widget.destroy()
            
        titles = {
            'basic': 'Basic Operations',
            'threshold': 'Threshold Options',
            'filters': 'Filter Settings',
            'color': 'Color Filters',
            'analysis': 'Analysis Tools',
            'geometry': 'Transform Options',
            'histograms': 'Histogram View',
            'convolution': 'Kernel Settings'
        }
        
        tk.Label(self.props_content, text=titles.get(cat_id, 'Properties'),
                font=('Inter', 12, 'bold'), bg=self.colors['card'],
                fg=self.colors['primary']).pack(anchor=tk.W, pady=(0, 12))
        
        # Dynamic content based on category
        if cat_id == 'basic':
            self._add_prop_button("Grayscale", self.to_grayscale)
            self._add_prop_button("Binary", self.to_binary)
        elif cat_id == 'threshold':
            self._add_prop_button("Single", self.single_threshold)
            self._add_prop_button("Dual", self.dual_threshold)
            self._add_prop_button("Adaptive", self.adaptive_threshold)
        elif cat_id == 'filters':
            self._add_prop_button("Crop Region", self.localized_segmentation)
            self._add_prop_button("Remove BG", self.background_removal)
        elif cat_id == 'analysis':
            self._add_prop_button("Analyze Areas", self.analyze_areas)
            self._add_prop_button("Centroids", self.analyze_centroids)
            self._add_prop_button("Bounding Box", self.draw_bounding_boxes)
        elif cat_id == 'geometry':
            self._add_prop_button("Rotate", self.rotate_image)
            self._add_prop_button("Mirror H", self.mirror_horizontal)
            self._add_prop_button("Mirror V", self.mirror_vertical)
            self._add_prop_button("Translate", self.translate_image)
        elif cat_id == 'histograms':
            self._add_prop_button("RGB Histogram", self.show_histogram)
            self._add_prop_button("Projection", self.binary_projection)
        elif cat_id == 'convolution':
            self._add_prop_button("Custom Kernel", self.apply_custom_filter)
        elif cat_id == 'color':
            self._add_prop_button("Red Filter", lambda: self.apply_specific_color_filter("Red Filter"))
            self._add_prop_button("Green Filter", lambda: self.apply_specific_color_filter("Green Filter"))
            self._add_prop_button("Blue Filter", lambda: self.apply_specific_color_filter("Blue Filter"))
            self._add_prop_button("Cyan Filter", lambda: self.apply_specific_color_filter("Cyan Filter"))
            self._add_prop_button("Magenta Filter", lambda: self.apply_specific_color_filter("Magenta Filter"))
            self._add_prop_button("Yellow Filter", lambda: self.apply_specific_color_filter("Yellow Filter"))
            self._add_prop_button("Orange Filter", lambda: self.apply_specific_color_filter("Orange Filter"))
            self._add_prop_button("Purple Filter", lambda: self.apply_specific_color_filter("Purple Filter"))
            self._add_prop_button("Pink Filter", lambda: self.apply_specific_color_filter("Pink Filter"))
            self._add_prop_button("Teal Filter", lambda: self.apply_specific_color_filter("Teal Filter"))
            self._add_prop_button("Lime Filter", lambda: self.apply_specific_color_filter("Lime Filter"))
            self._add_prop_button("Sepia Filter", lambda: self.apply_specific_color_filter("Sepia Filter"))
            
    def _add_prop_button(self, text, command):
        btn = tk.Button(self.props_content, text=text, font=('Inter', 10),
                       bg=self.colors['hover'], fg=self.colors['text'],
                       activebackground=self.colors['primary'],
                       activeforeground='white', relief=tk.FLAT,
                       padx=12, pady=8, cursor='hand2', command=command,
                       anchor=tk.W, highlightthickness=0, bd=0)
        btn.pack(fill=tk.X, pady=3)
        
        def on_enter(e):
            btn.configure(bg=self.colors['hover_light'])
        def on_leave(e):
            btn.configure(bg=self.colors['hover'])
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
    def create_action_button(self, parent, text, color, command):
        return self._create_primary_btn(parent, text, command, color)
        
    def create_tool_button(self, parent, text, command, color=None):
        bg_color = color or self.colors['secondary']
        btn = tk.Button(parent, text=text, font=('Inter', 9),
                       bg=bg_color, fg='white',
                       activebackground=self.colors['hover_light'],
                       activeforeground='white',
                       relief=tk.FLAT, padx=16, pady=6, cursor='hand2',
                       command=command,
                       highlightthickness=0, bd=0)
        
        # Hover effects
        def on_enter(e):
            btn.configure(bg=self.colors['hover_light'] if bg_color != self.colors['secondary'] else self.colors['secondary_light'])
        def on_leave(e):
            btn.configure(bg=bg_color)
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        return btn
        
    def clear_tools_panel(self):
        if hasattr(self, 'tools_panel') and self.tools_panel.winfo_exists():
            for widget in self.tools_panel.winfo_children():
                widget.destroy()
            
    def _create_tool_row(self):
        if not hasattr(self, 'tools_panel') or not self.tools_panel.winfo_exists():
            self.tools_panel = tk.Frame(self.props_content, bg=self.colors['card'])
            self.tools_panel.pack(fill=tk.X)
        container = tk.Frame(self.tools_panel, bg=self.colors['card_light'])
        container.pack(fill=tk.BOTH, expand=True)
        return container
            
    def show_basic_tools(self):
        self.clear_tools_panel()
        
        # Basic tools are accessible via keyboard shortcuts only
        # Ctrl+G: Grayscale, Ctrl+B: Binary/B&W
        
    def show_threshold_tools(self):
        self.clear_tools_panel()
        
        container = self._create_tool_row()
        
        self.create_tool_button(container, "Single Threshold", self.single_threshold,
                               self.colors['secondary']).pack(side=tk.LEFT, padx=6)
        self.create_tool_button(container, "Dual Threshold", self.dual_threshold,
                               self.colors['secondary']).pack(side=tk.LEFT, padx=6)
        self.create_tool_button(container, "Adaptive", self.adaptive_threshold,
                               self.colors['secondary']).pack(side=tk.LEFT, padx=6)
        
    def show_filter_tools(self):
        self.clear_tools_panel()
        
        container = self._create_tool_row()
        
        # Segmentation and Background Removal
        self.create_tool_button(container, "Crop Region", self.localized_segmentation,
                               self.colors['accent']).pack(side=tk.LEFT, padx=6)
        self.create_tool_button(container, "Remove Background", self.background_removal,
                               self.colors['accent']).pack(side=tk.LEFT, padx=6)
        
        # Color filter dropdown
        filter_frame = tk.Frame(self.tools_panel, bg=self.colors['bg'])
        filter_frame.pack(fill=tk.X, padx=8, pady=8)
        
        tk.Label(filter_frame, text="Color Filter:", font=('Inter', 10),
                bg=self.colors['bg'], fg=self.colors['text_muted']).pack(side=tk.LEFT, padx=(0, 8))
        
        self.filter_var = tk.StringVar(value=self.color_filters[0])
        self.filter_menu = ttk.Combobox(filter_frame, textvariable=self.filter_var,
                                        values=self.color_filters, state="readonly", width=18)
        self.filter_menu.pack(side=tk.LEFT)
        self.filter_menu.bind('<<ComboboxSelected>>', lambda e: self.apply_color_filter())
        
        self.color_filter_original = None
        
    def show_analysis_tools(self):
        self.clear_tools_panel()
        
        container = self._create_tool_row()
        
        self.create_tool_button(container, "Analyze Areas", self.analyze_areas,
                               self.colors['success']).pack(side=tk.LEFT, padx=6)
        self.create_tool_button(container, "Analyze Centroids", self.analyze_centroids,
                               self.colors['success']).pack(side=tk.LEFT, padx=6)
        self.create_tool_button(container, "Bounding Boxes", self.draw_bounding_boxes,
                               self.colors['success']).pack(side=tk.LEFT, padx=6)
        
    def show_geometry_tools(self):
        self.clear_tools_panel()
        
        container = self._create_tool_row()
        
        self.create_tool_button(container, "Rotate", self.rotate_image,
                               self.colors['secondary']).pack(side=tk.LEFT, padx=6)
        self.create_tool_button(container, "Mirror H", self.mirror_horizontal,
                               self.colors['secondary']).pack(side=tk.LEFT, padx=6)
        self.create_tool_button(container, "Mirror V", self.mirror_vertical,
                               self.colors['secondary']).pack(side=tk.LEFT, padx=6)
        self.create_tool_button(container, "Translate", self.translate_image,
                               self.colors['secondary']).pack(side=tk.LEFT, padx=6)
        
    def show_histogram_tools(self):
        self.clear_tools_panel()
        
        container = self._create_tool_row()
        
        self.create_tool_button(container, "RGB Histogram", self.show_histogram,
                               self.colors['secondary']).pack(side=tk.LEFT, padx=6)
        self.create_tool_button(container, "Binary Projection", self.binary_projection,
                               self.colors['secondary']).pack(side=tk.LEFT, padx=6)
        
    def show_convolution_tools(self):
        self.clear_tools_panel()
        
        container = self._create_tool_row()
        
        tk.Label(container, text="Convolution Filters:", font=('Inter', 11, 'bold'),
                bg=self.colors['bg'], fg=self.colors['text_muted']).pack(side=tk.LEFT, padx=(0, 15))
        
        self.create_tool_button(container, "Custom Kernel", self.apply_custom_filter,
                               self.colors['primary']).pack(side=tk.LEFT, padx=6)
        
    def show_color_filter_tools(self):
        self.clear_tools_panel()
        
        container = self._create_tool_row()
        
        # First row of filters
        row1 = tk.Frame(self.tools_panel, bg=self.colors['bg'])
        row1.pack(fill=tk.X, padx=8, pady=4)
        
        self.create_tool_button(row1, "Red", lambda: self.apply_specific_color_filter("Red Filter"),
                               '#ef4444').pack(side=tk.LEFT, padx=3)
        self.create_tool_button(row1, "Green", lambda: self.apply_specific_color_filter("Green Filter"),
                               '#22c55e').pack(side=tk.LEFT, padx=3)
        self.create_tool_button(row1, "Blue", lambda: self.apply_specific_color_filter("Blue Filter"),
                               '#3b82f6').pack(side=tk.LEFT, padx=3)
        self.create_tool_button(row1, "Cyan", lambda: self.apply_specific_color_filter("Cyan Filter"),
                               '#06b6d4').pack(side=tk.LEFT, padx=3)
        
        # Second row
        row2 = tk.Frame(self.tools_panel, bg=self.colors['bg'])
        row2.pack(fill=tk.X, padx=8, pady=4)
        
        self.create_tool_button(row2, "Magenta", lambda: self.apply_specific_color_filter("Magenta Filter"),
                               '#d946ef').pack(side=tk.LEFT, padx=3)
        self.create_tool_button(row2, "Yellow", lambda: self.apply_specific_color_filter("Yellow Filter"),
                               '#eab308').pack(side=tk.LEFT, padx=3)
        self.create_tool_button(row2, "Orange", lambda: self.apply_specific_color_filter("Orange Filter"),
                               '#f97316').pack(side=tk.LEFT, padx=3)
        self.create_tool_button(row2, "Purple", lambda: self.apply_specific_color_filter("Purple Filter"),
                               '#8b5cf6').pack(side=tk.LEFT, padx=3)
        
        # Third row
        row3 = tk.Frame(self.tools_panel, bg=self.colors['bg'])
        row3.pack(fill=tk.X, padx=8, pady=4)
        
        self.create_tool_button(row3, "Pink", lambda: self.apply_specific_color_filter("Pink Filter"),
                               '#ec4899').pack(side=tk.LEFT, padx=3)
        self.create_tool_button(row3, "Teal", lambda: self.apply_specific_color_filter("Teal Filter"),
                               '#14b8a6').pack(side=tk.LEFT, padx=3)
        self.create_tool_button(row3, "Lime", lambda: self.apply_specific_color_filter("Lime Filter"),
                               '#84cc16').pack(side=tk.LEFT, padx=3)
        self.create_tool_button(row3, "Sepia", lambda: self.apply_specific_color_filter("Sepia Filter"),
                               '#a16207').pack(side=tk.LEFT, padx=3)
        
    def on_intensity_change(self, val):
        self.intensity_label.config(text=f"{int(float(val))}%")
        if self.active_filter_type and self.filter_original_img is not None:
            self.update_filter_preview()
    
    def update_filter_preview(self):
        if self.active_filter_type is None or self.filter_original_img is None:
            return
        
        intensity = self.intensity_var.get()
        result = self.apply_filter_with_intensity(self.filter_original_img, self.active_filter_type, intensity)
        if result is not None:
            self.current_image = Image.fromarray(result)
            self.display_image()
    
    def reset_filter_intensity(self):
        self.intensity_var.set(0)
        self.intensity_label.config(text="0%")
        if self.filter_original_img is not None:
            self.current_image = self.filter_original_img.copy()
            self.display_image()
            self.update_status(f"Filter reset to 0% - original image restored")
    
    def hide_filter_control(self):
        self.filter_control_frame.pack_forget()
        self.active_filter_type = None
        if self.filter_original_img is not None:
            self.current_image = self.filter_original_img.copy()
            self.display_image()
            self.update_status("Filter reset - restored original image")
            self.filter_original_img = None
            self.last_filter_type = None
        if self.color_filter_original is not None:
            self.color_filter_original = None
    
    def apply_filter_with_intensity(self, img, filter_type, intensity):
        intensity_factor = intensity / 100.0
        
        if intensity_factor <= 0:
            return np.array(img)
        
        img_array = np.array(img)
        img_float = img_array.astype(np.float32)
        
        if filter_type == 'gaussian':
            ksize = int(3 + intensity_factor * 12)
            if ksize % 2 == 0:
                ksize += 1
            ksize = min(ksize, 51)
            sigma = intensity_factor * 3
            if len(img_float.shape) == 3:
                result = cv2.GaussianBlur(img_float, (ksize, ksize), sigma)
            else:
                result = cv2.GaussianBlur(img_float, (ksize, ksize), sigma)
                
        elif filter_type == 'smoothing':
            ksize = int(3 + intensity_factor * 20)
            if ksize % 2 == 0:
                ksize += 1
            ksize = min(ksize, 51)
            # Use box blur (normalized averaging) for proper brightness preservation
            if len(img_float.shape) == 3:
                result = cv2.blur(img_float, (ksize, ksize))
            else:
                result = cv2.blur(img_float, (ksize, ksize))
                
        elif filter_type == 'sharpen':
            ksize = int(3 + intensity_factor * 10)
            if ksize % 2 == 0:
                ksize += 1
            ksize = min(ksize, 31)
            
            blurred = cv2.GaussianBlur(img_float, (ksize, ksize), 0)
            
            high_pass = img_float - blurred
            result = img_float + high_pass * intensity_factor
            result = np.clip(result, 0, 255)
            
        elif filter_type == 'mean_removal':
            kernel_size = 3
            # Compute local mean (box blur)
            mean_kernel = np.ones((kernel_size, kernel_size), np.float32) / (kernel_size * kernel_size)
            
            if len(img_float.shape) == 3:
                result = np.zeros_like(img_float)
                for i in range(3):
                    mean = cv2.filter2D(img_float[:, :, i], -1, mean_kernel)
                    # High-pass = original - mean
                    high_pass = img_float[:, :, i] - mean
                    # Blend: original + intensity * high_pass
                    result[:, :, i] = img_float[:, :, i] + high_pass * intensity_factor
            else:
                mean = cv2.filter2D(img_float, -1, mean_kernel)
                high_pass = img_float - mean
                result = img_float + high_pass * intensity_factor
                
            result = np.clip(result, 0, 255)
            
        elif filter_type == 'emboss':
            emboss_kernel = np.array([[-4, -2, 0], [-2, 2, 2], [0, 2, 4]], np.float32)
            if len(img_float.shape) == 3:
                embossed = np.zeros_like(img_float)
                for i in range(3):
                    embossed[:, :, i] = cv2.filter2D(img_float[:, :, i], -1, emboss_kernel)
            else:
                embossed = cv2.filter2D(img_float, -1, emboss_kernel)
            embossed = embossed + 128
            result = img_float * (1 - intensity_factor) + embossed * intensity_factor
            
        else:
            result = img_float
        
        return np.clip(result, 0, 255).astype(np.uint8)
    
    def apply_smoothing_filter(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        self.filter_original_img = self.current_image.copy()
        self.active_filter_type = 'smoothing'
        self.filter_name_label.config(text="Smoothing Filter", fg=self.colors['accent'])
        self.filter_control_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=16, pady=(0, 16))
        self.intensity_var.set(100)
        self.intensity_label.config(text="100%")
        self.update_filter_preview()
        self.update_status("Smoothing filter applied - adjust intensity or close to apply")
    
    def apply_gaussian_filter(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        self.filter_original_img = self.current_image.copy()
        self.active_filter_type = 'gaussian'
        self.filter_name_label.config(text="Gaussian Blur", fg=self.colors['accent'])
        self.filter_control_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=16, pady=(0, 16))
        self.intensity_var.set(100)
        self.intensity_label.config(text="100%")
        self.update_filter_preview()
        self.update_status("Gaussian blur applied - adjust intensity or close to apply")
    
    def apply_sharpen_filter(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        self.filter_original_img = self.current_image.copy()
        self.active_filter_type = 'sharpen'
        self.filter_name_label.config(text="Sharpening Filter", fg=self.colors['accent'])
        self.filter_control_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=16, pady=(0, 16))
        self.intensity_var.set(100)
        self.intensity_label.config(text="100%")
        self.update_filter_preview()
        self.update_status("Sharpening filter applied - adjust intensity or close to apply")
    
    def apply_mean_removal_filter(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        self.filter_original_img = self.current_image.copy()
        self.active_filter_type = 'mean_removal'
        self.filter_name_label.config(text="Mean Removal", fg=self.colors['accent'])
        self.filter_control_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=16, pady=(0, 16))
        self.intensity_var.set(100)
        self.intensity_label.config(text="100%")
        self.update_filter_preview()
        self.update_status("Mean removal filter applied - adjust intensity or close to apply")
    
    def apply_emboss_filter(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        self.show_emboss_dialog()
    
    def show_emboss_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Emboss Filter")
        dialog.geometry("400x450")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.colors['card'])
        
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        main_frame = tk.Frame(dialog, bg=self.colors['card'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="Select Emboss Type", font=('Segoe UI', 14, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(0, 20))
        
        emboss_types = [
            ("Standard Emboss", "standard", [[-4, -2, 0], [-2, 2, 2], [0, 2, 4]]),
            ("Emboss Laplacian", "laplacian", [[0, -2, 0], [-2, 8, -2], [0, -2, 0]]),
            ("Emboss North", "north", [[-2, -2, -2], [-2, 2, 2], [-2, 2, 2]]),
            ("Emboss East", "east", [[-2, -2, 2], [-2, 2, 2], [-2, -2, 2]]),
            ("Emboss South", "south", [[2, 2, 2], [-2, 2, -2], [-2, -2, -2]]),
            ("Emboss West", "west", [[2, -2, -2], [2, 2, -2], [2, -2, -2]]),
            ("Emboss NE", "ne", [[-2, -2, -2], [2, 2, -2], [2, 2, -2]]),
            ("Emboss NW", "nw", [[-2, 2, 2], [-2, 2, 2], [-2, -2, -2]]),
        ]
        
        selected_type = tk.StringVar(value="standard")
        
        scroll_frame = tk.Frame(main_frame, bg=self.colors['card'])
        scroll_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        for text, value, kernel in emboss_types:
            rb = tk.Radiobutton(scroll_frame, text=text, variable=selected_type, value=value,
                               font=('Segoe UI', 11), bg=self.colors['card'], fg=self.colors['text'],
                               selectcolor=self.colors['primary'], activebackground=self.colors['card'])
            rb.pack(anchor=tk.W, padx=10, pady=4)
        
        def apply():
            emboss_kernels = {
                "standard": np.array([[-4, -2, 0], [-2, 2, 2], [0, 2, 4]], np.float32),
                "laplacian": np.array([[0, -2, 0], [-2, 8, -2], [0, -2, 0]], np.float32),
                "north": np.array([[-2, -2, -2], [-2, 2, 2], [-2, 2, 2]], np.float32),
                "east": np.array([[-2, -2, 2], [-2, 2, 2], [-2, -2, 2]], np.float32),
                "south": np.array([[2, 2, 2], [-2, 2, -2], [-2, -2, -2]], np.float32),
                "west": np.array([[2, -2, -2], [2, 2, -2], [2, -2, -2]], np.float32),
                "ne": np.array([[-2, -2, -2], [2, 2, -2], [2, 2, -2]], np.float32),
                "nw": np.array([[-2, 2, 2], [-2, 2, 2], [-2, -2, -2]], np.float32),
            }
            
            self.filter_original_img = self.current_image.copy()
            kernel = emboss_kernels[selected_type.get()]
            
            img_array = np.array(self.filter_original_img).astype(np.float32)
            
            if len(img_array.shape) == 3:
                embossed = np.zeros_like(img_array)
                for i in range(3):
                    embossed[:, :, i] = cv2.filter2D(img_array[:, :, i], -1, kernel)
            else:
                embossed = cv2.filter2D(img_array, -1, kernel)
            
            embossed = embossed + 128
            embossed = np.clip(embossed, 0, 255).astype(np.uint8)
            
            self.current_image = Image.fromarray(embossed)
            self.display_image()
            self.update_status(f"Emboss ({selected_type.get().title()}) applied")
            dialog.destroy()
        
        tk.Button(main_frame, text="Apply Emboss", command=apply, font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['primary'], fg='white', relief=tk.FLAT, padx=30, pady=10).pack(pady=10)
    
    def apply_custom_filter(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        self.show_custom_filter_dialog()
    
    def show_custom_filter_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Custom Convolution Filter")
        dialog.geometry("550x600")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.colors['card'])
        
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        main_frame = tk.Frame(dialog, bg=self.colors['card'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="Custom Kernel Input", font=('Segoe UI', 14, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(0, 10))
        
        tk.Label(main_frame, text="Enter 3x3 kernel values:", font=('Segoe UI', 11),
                bg=self.colors['card'], fg=self.colors['text_muted']).pack(pady=(0, 15))
        
        # Preset kernels
        presets_frame = tk.Frame(main_frame, bg=self.colors['card'])
        presets_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(presets_frame, text="Presets:", font=('Inter', 10, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(side=tk.LEFT, padx=(0, 10))
        
        presets = {
            "Gaussian 3x3": [[4, 8, 4], [8, 16, 8], [4, 8, 4]],
            "Smoothing": [[4, 4, 4], [4, 4, 4], [4, 4, 4]],
            "Sharpen": [[0, -2, 0], [-2, 9, -2], [0, -2, 0]],
            "Mean Removal": [[-2, -2, -2], [-2, 17, -2], [-2, -2, -2]],
            "Emboss": [[-4, -2, 0], [-2, 2, 2], [0, 2, 4]],
            "Emboss Laplacian": [[0, -2, 0], [-2, 8, -2], [0, -2, 0]],
        }
        
        # Presets that need special handling: (normalize, offset)
        preset_options = {
            "Gaussian 3x3": (True, 0),
            "Smoothing": (True, 0),
            "Sharpen": (False, 0),
            "Mean Removal": (False, 0),
            "Emboss": (False, 128),
            "Emboss Laplacian": (False, 128),
        }
        
        preset_var = tk.StringVar(value="Smoothing")
        preset_menu = ttk.Combobox(presets_frame, textvariable=preset_var,
                                  values=list(presets.keys()), state="readonly", width=15)
        preset_menu.pack(side=tk.LEFT)
        
        # Kernel input grid
        kernel_frame = tk.Frame(main_frame, bg=self.colors['card'])
        kernel_frame.pack(pady=15)
        
        kernel_entries = []
        for i in range(3):
            row_entries = []
            for j in range(3):
                entry = tk.Entry(kernel_frame, width=8, font=('Segoe UI', 12, 'bold'),
                                justify=tk.CENTER, bg=self.colors['bg'], fg=self.colors['text'],
                                insertbackground=self.colors['text'], relief=tk.FLAT)
                entry.grid(row=i, column=j, padx=5, pady=5, ipady=8)
                entry.insert(0, str(presets["Smoothing"][i][j]))
                row_entries.append(entry)
            kernel_entries.append(row_entries)
        
        def load_preset(*args):
            preset = preset_var.get()
            if preset in presets:
                kernel = presets[preset]
                for i in range(3):
                    for j in range(3):
                        kernel_entries[i][j].delete(0, tk.END)
                        kernel_entries[i][j].insert(0, str(kernel[i][j]))
                # Apply preset-specific options
                if preset in preset_options:
                    norm, off = preset_options[preset]
                    normalize_var.set(norm)
                    offset_var.set(off)
        
        preset_menu.bind('<<ComboboxSelected>>', load_preset)
        
        # Options frame
        options_frame = tk.Frame(main_frame, bg=self.colors['card'])
        options_frame.pack(fill=tk.X, pady=15)
        
        # Normalize option
        normalize_var = tk.BooleanVar(value=False)
        tk.Checkbutton(options_frame, text="Normalize kernel (divide by sum)",
                      variable=normalize_var, font=('Segoe UI', 11),
                      bg=self.colors['card'], fg=self.colors['text'],
                      selectcolor=self.colors['primary'], activebackground=self.colors['card']).pack(anchor=tk.W, pady=5)
        
        # Add offset option
        offset_var = tk.IntVar(value=0)
        tk.Label(options_frame, text="Output offset:", font=('Segoe UI', 11),
                bg=self.colors['card'], fg=self.colors['text']).pack(anchor=tk.W, pady=(10, 5))
        tk.Spinbox(options_frame, from_=-255, to=255, textvariable=offset_var,
                  width=10, font=('Segoe UI', 11)).pack(anchor=tk.W)
        
        def apply():
            error_msg = None
            try:
                # Check if image is loaded
                if self.current_image is None:
                    error_msg = "No image loaded. Please load an image first."
                    print(f"[DEBUG] Apply failed: {error_msg}")
                    dialog.destroy()
                    messagebox.showerror("Error", error_msg)
                    return

                kernel = []
                for i in range(3):
                    row = []
                    for j in range(3):
                        val_str = kernel_entries[i][j].get().strip()
                        if not val_str:
                            val_str = "0"
                        val = float(val_str)
                        row.append(val)
                    kernel.append(row)

                kernel_array = np.array(kernel, np.float32)

                # Normalize if requested
                if normalize_var.get() and np.sum(kernel_array) != 0:
                    kernel_array = kernel_array / np.sum(kernel_array)

                offset = offset_var.get()

                img_array = np.array(self.current_image).astype(np.float32)

                # Apply filter 3 times for stronger smoothing/blur effect
                iterations = 3 if preset_var.get() in ["Gaussian 3x3", "Smoothing"] else 1
                
                result = img_array.copy()
                for _ in range(iterations):
                    if len(result.shape) == 3:
                        temp = np.zeros_like(result)
                        for i in range(3):
                            temp[:, :, i] = cv2.filter2D(result[:, :, i], -1, kernel_array)
                        result = temp
                    else:
                        result = cv2.filter2D(result, -1, kernel_array)

                result = result + offset
                result = np.clip(result, 0, 255).astype(np.uint8)

                self.current_image = Image.fromarray(result)
                self.display_image()
                self.update_status("Custom filter applied")

            except ValueError as e:
                error_msg = f"Invalid kernel values: {str(e)}"
            except Exception as e:
                error_msg = f"Failed to apply filter: {str(e)}"

            # Always close dialog first, then show error if needed
            print(f"[DEBUG] Closing dialog, error_msg={error_msg}")
            try:
                dialog.destroy()
                print("[DEBUG] Dialog destroyed successfully")
            except Exception as e:
                print(f"[DEBUG] Error destroying dialog: {e}")
                pass

            if error_msg:
                messagebox.showerror("Error", error_msg)
        
        def preview():
            try:
                kernel = []
                for i in range(3):
                    row = []
                    for j in range(3):
                        val_str = kernel_entries[i][j].get().strip()
                        if not val_str:
                            val_str = "0"
                        val = float(val_str)
                        row.append(val)
                    kernel.append(row)

                kernel_array = np.array(kernel, np.float32)

                if normalize_var.get() and np.sum(kernel_array) != 0:
                    kernel_array = kernel_array / np.sum(kernel_array)

                offset = offset_var.get()

                img_array = np.array(self.current_image).astype(np.float32)

                # Apply filter 3 times for stronger smoothing/blur effect
                iterations = 3 if preset_var.get() in ["Gaussian 3x3", "Smoothing"] else 1
                
                result = img_array.copy()
                for _ in range(iterations):
                    if len(result.shape) == 3:
                        temp = np.zeros_like(result)
                        for i in range(3):
                            temp[:, :, i] = cv2.filter2D(result[:, :, i], -1, kernel_array)
                        result = temp
                    else:
                        result = cv2.filter2D(result, -1, kernel_array)

                result = result + offset
                result = np.clip(result, 0, 255).astype(np.uint8)

                preview_img = Image.fromarray(result)

                # Show preview in a new window
                preview_window = tk.Toplevel(dialog)
                preview_window.title("Preview")
                preview_window.geometry("400x400")
                preview_window.configure(bg=self.colors['card'])

                # Resize for preview
                preview_array = np.array(preview_img)
                h, w = preview_array.shape[:2]
                scale = min(350 / w, 350 / h, 1.0)
                new_w, new_h = int(w * scale), int(h * scale)
                resized = cv2.resize(preview_array, (new_w, new_h))

                preview_pil = Image.fromarray(resized)
                preview_tk = ImageTk.PhotoImage(preview_pil)

                label = tk.Label(preview_window, image=preview_tk, bg=self.colors['card'])
                label.image = preview_tk
                label.pack(expand=True)

            except ValueError as e:
                messagebox.showerror("Error", f"Invalid kernel values: {str(e)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to preview filter: {str(e)}")
        
        btn_frame = tk.Frame(main_frame, bg=self.colors['card'])
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame, text="Preview", command=preview, font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['secondary'], fg='white', relief=tk.FLAT, padx=20, pady=8).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Apply", command=apply, font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['primary'], fg='white', relief=tk.FLAT, padx=30, pady=10).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Cancel", command=dialog.destroy, font=('Segoe UI', 11),
                 bg=self.colors['hover'], fg=self.colors['text'], relief=tk.FLAT, padx=20, pady=8).pack(side=tk.LEFT, padx=5)
        
    def setup_keyboard_shortcuts(self):
        self.root.bind('<Control-o>', lambda e: self.load_image())
        self.root.bind('<Control-s>', lambda e: self.save_image())
        self.root.bind('<r>', lambda e: self.reset_image())
        self.root.bind('<Control-z>', lambda e: self.undo_last())
        self.root.bind('<Control-g>', lambda e: self.to_grayscale())
        self.root.bind('<Control-b>', lambda e: self.to_binary())
        self.root.bind('<Control-h>', lambda e: self.show_histogram())
        self.root.bind('<F5>', lambda e: self.background_removal())
        self.root.bind('<Escape>', lambda e: self.cancel_operation())
        self.root.bind('<c>', lambda e: self.toggle_comparison())
        
    def start_operation_thread(self):
        self.operation_thread = threading.Thread(target=self._process_operations, daemon=True)
        self.operation_thread.start()
        
    def _process_operations(self):
        while True:
            try:
                operation = self.operation_queue.get(timeout=1)
                if operation is None:
                    break
                func, args, kwargs, callback = operation
                try:
                    result = func(*args, **kwargs)
                    if callback:
                        self.root.after(0, callback, result)
                except Exception as e:
                    error_msg = str(e)
                    self.root.after(0, messagebox.showerror, "Error", error_msg)
                finally:
                    self.root.after(0, self.hide_progress)
                    self.is_processing = False
            except queue.Empty:
                continue
            
    def queue_operation(self, func, args=(), kwargs=None, callback=None):
        if self.is_processing:
            messagebox.showwarning("Busy", "Another operation is in progress. Please wait.")
            return
        self.is_processing = True
        self.show_progress()
        self.operation_queue.put((func, args, kwargs or {}, callback))
        
    def show_progress(self, value=0):
        self.progress_bar.pack(fill=tk.X, pady=(10, 0))
        self.progress_var.set(value)
        self.root.update_idletasks()
        
    def hide_progress(self):
        self.progress_bar.pack_forget()
        self.progress_var.set(0)
        self.root.update_idletasks()
        
    def update_progress(self, value):
        self.progress_var.set(value)
        self.root.update_idletasks()
        
    def cancel_operation(self):
        if self.is_processing:
            self.is_processing = False
            self.hide_progress()
            self.update_status("Operation cancelled")
        elif self.selection_active:
            self.cancel_selection()
            
    def undo_last(self):
        self.reset_image()
        
    def load_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.gif"), ("All files", "*.*")]
        )
        if not file_path:
            return
        try:
            loaded_image = Image.open(file_path)
            self.original_image = loaded_image.convert('RGB')
            self.current_image = self.original_image.copy()
            self.processed_image = None
            self.display_image()
            filename = os.path.basename(file_path)
            self.update_status(f"Loaded: {filename}")
            self.update_info()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image: {str(e)}")
                
    def save_image(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image to save")
            return
            
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All files", "*.*")]
        )
        if not file_path:
            return
        try:
            self.current_image.save(file_path)
            filename = os.path.basename(file_path)
            self.update_status(f"Saved to: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save image: {str(e)}")
            
    def reset_image(self):
        if self.original_image:
            self.current_image = self.original_image.copy().convert('RGB')
            self.processed_image = None
            self.display_cache.clear()
            self.display_image()
            self.update_status("Image reset to original")
            self.update_info()
            
    def toggle_comparison(self):
        if self.original_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        
        self.comparison_mode = not self.comparison_mode
        if self.comparison_mode:
            self.comparison_btn.config(text="Compare: ON", bg=self.colors['success'], fg='white')
            self.update_status("Comparison mode enabled - showing original vs edited")
        else:
            self.comparison_btn.config(text="Compare: OFF", bg=self.colors['card'], fg=self.colors['text'])
            self.update_status("Comparison mode disabled")
        
        self.display_image()
        
    def display_image(self, cache_key=None):
        if self.current_image is None:
            return
            
        if cache_key and cache_key in self.display_cache and not self.comparison_mode:
            self.tk_photo = self.display_cache[cache_key]
        else:
            canvas_width = self.image_canvas.winfo_width()
            canvas_height = self.image_canvas.winfo_height()
            
            if canvas_width <= 1:
                canvas_width = 800
            if canvas_height <= 1:
                canvas_height = 600
            
            self.image_canvas.delete("all")
            
            if self.comparison_mode and self.original_image is not None:
                half_width = (canvas_width - 20) // 2
                
                orig_width, orig_height = self.original_image.size
                scale_orig = min(half_width / orig_width, canvas_height / orig_height, 1.0)
                new_orig_width = int(orig_width * scale_orig)
                new_orig_height = int(orig_height * scale_orig)
                resized_orig = self.original_image.resize((new_orig_width, new_orig_height), Image.Resampling.LANCZOS)
                self.tk_photo_original = ImageTk.PhotoImage(resized_orig)
                
                curr_width, curr_height = self.current_image.size
                scale_curr = min(half_width / curr_width, canvas_height / curr_height, 1.0)
                new_curr_width = int(curr_width * scale_curr)
                new_curr_height = int(curr_height * scale_curr)
                resized_curr = self.current_image.resize((new_curr_width, new_curr_height), Image.Resampling.LANCZOS)
                self.tk_photo = ImageTk.PhotoImage(resized_curr)
                
                left_x = half_width // 2
                right_x = half_width + 20 + (half_width // 2)
                center_y = canvas_height // 2
                
                self.image_canvas.create_image(left_x, center_y, image=self.tk_photo_original, anchor=tk.CENTER)
                
                self.image_canvas.create_image(right_x, center_y, image=self.tk_photo, anchor=tk.CENTER)
                
                label_y = center_y - new_orig_height // 2 - 20
                self.image_canvas.create_text(left_x, label_y, text="Original Image", 
                                             fill=self.colors['primary'], font=('Segoe UI', 14, 'bold'))
                self.image_canvas.create_text(right_x, label_y, text="Edited Image", 
                                             fill=self.colors['secondary'], font=('Segoe UI', 14, 'bold'))
                
                sep_x = half_width + 10
                self.image_canvas.create_line(sep_x, 20, sep_x, canvas_height - 20, 
                                             fill=self.colors['border'], width=2, dash=(5, 5))
                
            else:
                img_width, img_height = self.current_image.size
                scale = min(canvas_width / img_width, canvas_height / img_height, 1.0)
                
                new_width = int(img_width * scale)
                new_height = int(img_height * scale)
                
                resized = self.current_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                self.tk_photo = ImageTk.PhotoImage(resized)
                
                if cache_key:
                    self.display_cache[cache_key] = self.tk_photo
                
                x = canvas_width // 2
                y = canvas_height // 2
                self.image_canvas.create_image(x, y, image=self.tk_photo, anchor=tk.CENTER)
        
        # Update preview thumbnails
        self._update_original_preview()
        self._update_edited_preview()
        
    def _update_original_preview(self):
        if self.original_image is None:
            return
            
        # Clear previous preview
        self.orig_preview_canvas.delete("all")
        
        # Get preview frame dimensions
        frame_width = self.orig_preview_frame.winfo_width()
        frame_height = self.orig_preview_frame.winfo_height()
        
        if frame_width <= 1:
            frame_width = 400
        if frame_height <= 1:
            frame_height = 165
            
        # Calculate scale to fit in preview frame
        img_width, img_height = self.original_image.size
        scale = min((frame_width - 24) / img_width, (frame_height - 20) / img_height, 1.0)
        
        new_width = int(img_width * scale)
        new_height = int(img_height * scale)
        
        # Resize and display
        resized = self.original_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        self.tk_orig_preview = ImageTk.PhotoImage(resized)
        
        x = frame_width // 2
        y = frame_height // 2
        self.orig_preview_canvas.create_image(x, y, image=self.tk_orig_preview, anchor=tk.CENTER)
        
    def _update_edited_preview(self):
        if self.current_image is None:
            return
            
        # Clear previous preview
        self.edited_preview_canvas.delete("all")
        
        # Get preview frame dimensions
        frame_width = self.edited_preview_frame.winfo_width()
        frame_height = self.edited_preview_frame.winfo_height()
        
        if frame_width <= 1:
            frame_width = 400
        if frame_height <= 1:
            frame_height = 165
            
        # Calculate scale to fit in preview frame
        img_width, img_height = self.current_image.size
        scale = min((frame_width - 24) / img_width, (frame_height - 20) / img_height, 1.0)
        
        new_width = int(img_width * scale)
        new_height = int(img_height * scale)
        
        # Resize and display
        resized = self.current_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        self.tk_edited_preview = ImageTk.PhotoImage(resized)
        
        x = frame_width // 2
        y = frame_height // 2
        self.edited_preview_canvas.create_image(x, y, image=self.tk_edited_preview, anchor=tk.CENTER)
        
    def update_status(self, message):
        self.status_var.set(message)
        self.root.update_idletasks()
        
    def update_info(self):
        if self.current_image:
            w, h = self.current_image.size
            mode = self.current_image.mode
            self.info_var.set(f"{w}x{h} | {mode}")
        else:
            self.info_var.set("No image loaded")
            
    def to_grayscale(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
            
        dialog = tk.Toplevel(self.root)
        dialog.title("Grayscale Conversion")
        dialog.geometry("350x400")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.colors['card'])
        
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        main_frame = tk.Frame(dialog, bg=self.colors['card'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="Select Grayscale Method:", font=('Segoe UI', 14, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(0, 20))
        
        method_var = tk.StringVar(value="luminosity")
        
        def apply_method():
            method = method_var.get()
            img_array = np.array(self.original_image if self.original_image else self.current_image)
            
            if method == "luminosity":
                gray = np.dot(img_array[...,:3], [0.299, 0.587, 0.114]).astype(np.uint8)
            elif method == "average":
                gray = np.mean(img_array, axis=2).astype(np.uint8)
            elif method == "lightness":
                gray = ((np.max(img_array, axis=2) + np.min(img_array, axis=2)) / 2).astype(np.uint8)
            elif method == "red":
                gray = img_array[:,:,0]
            elif method == "green":
                gray = img_array[:,:,1]
            elif method == "blue":
                gray = img_array[:,:,2]
            
            self.current_image = Image.fromarray(gray).convert('RGB')
            self.display_image()
            self.update_status(f"Converted to Grayscale ({method.title()})")
            self.update_info()
        
        methods = [
            ("Luminosity (Recommended)", "luminosity"),
            ("Average", "average"),
            ("Lightness", "lightness"),
            ("Red Channel Only", "red"),
            ("Green Channel Only", "green"),
            ("Blue Channel Only", "blue")
        ]
        
        for text, value in methods:
            rb = tk.Radiobutton(main_frame, text=text, variable=method_var, value=value,
                               command=apply_method, font=('Segoe UI', 11),
                               bg=self.colors['card'], fg=self.colors['text'],
                               selectcolor=self.colors['primary'], activebackground=self.colors['card'])
            rb.pack(anchor=tk.W, padx=10, pady=8)
        
        apply_method()
        
        tk.Button(main_frame, text="Close", command=dialog.destroy, font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['primary'], fg='white', relief=tk.FLAT, padx=30, pady=10).pack(pady=20)
        
    def to_binary(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
            
        gray = self.current_image.convert('L')
        binary = gray.point(lambda x: 0 if x < 128 else 255, '1')
        self.current_image = binary.convert('RGB')
        self.display_image()
        self.update_status("Converted to Binary (B&W)")
        self.update_info()
        
    def single_threshold(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
            
        dialog = tk.Toplevel(self.root)
        dialog.title("Single Threshold")
        dialog.geometry("350x250")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.colors['card'])
        
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        main_frame = tk.Frame(dialog, bg=self.colors['card'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="Single Threshold Settings", font=('Segoe UI', 14, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(0, 20))
        
        tk.Label(main_frame, text="Threshold value (0-255):", font=('Segoe UI', 11),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(10, 5))
        threshold_var = tk.IntVar(value=128)
        tk.Spinbox(main_frame, from_=0, to=255, textvariable=threshold_var, width=15,
                  font=('Segoe UI', 11)).pack(pady=(0, 20))
        
        def apply():
            threshold = threshold_var.get()
            gray = self.current_image.convert('L')
            binary = gray.point(lambda x: 0 if x < threshold else 255, '1')
            self.current_image = binary.convert('RGB')
            self.display_image()
            self.update_status(f"Applied single threshold: T={threshold}")
            dialog.destroy()
            
        tk.Button(main_frame, text="Apply Threshold", command=apply, font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['primary'], fg='white', relief=tk.FLAT, padx=25, pady=10).pack(pady=10)
            
    def dual_threshold(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
            
        dialog = tk.Toplevel(self.root)
        dialog.title("Dual Threshold")
        dialog.geometry("400x350")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.colors['card'])
        
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        main_frame = tk.Frame(dialog, bg=self.colors['card'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="Dual Threshold Settings", font=('Segoe UI', 14, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(0, 20))
        
        tk.Label(main_frame, text="T1 (Lower bound):", font=('Segoe UI', 11),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(10, 5))
        t1_var = tk.IntVar(value=50)
        tk.Spinbox(main_frame, from_=0, to=255, textvariable=t1_var, width=15,
                  font=('Segoe UI', 11)).pack(pady=(0, 15))
        
        tk.Label(main_frame, text="T2 (Upper bound):", font=('Segoe UI', 11),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(5, 5))
        t2_var = tk.IntVar(value=200)
        tk.Spinbox(main_frame, from_=0, to=255, textvariable=t2_var, width=15,
                  font=('Segoe UI', 11)).pack(pady=(0, 20))
        
        def apply():
            t1 = t1_var.get()
            t2 = t2_var.get()
            if t1 >= t2:
                messagebox.showwarning("Warning", "T1 must be less than T2")
                return
                
            gray = np.array(self.current_image.convert('L'))
            result = np.zeros_like(gray)
            result[(gray >= t1) & (gray <= t2)] = 255
            
            self.current_image = Image.fromarray(result).convert('RGB')
            self.display_image()
            self.update_status(f"Applied dual threshold: T1={t1}, T2={t2}")
            dialog.destroy()
            
        tk.Button(main_frame, text="Apply Threshold", command=apply, font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['primary'], fg='white', relief=tk.FLAT, padx=25, pady=10).pack(pady=10)
        
    def adaptive_threshold(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
            
        gray = np.array(self.current_image.convert('L'))
        adaptive = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                          cv2.THRESH_BINARY, 11, 2)
        self.current_image = Image.fromarray(adaptive).convert('RGB')
        self.display_image()
        self.update_status("Applied adaptive thresholding")

    def apply_color_filter(self):
        if self.current_image is None or self.original_image is None:
            return
        
        filter_name = self.filter_var.get()
        img_array = np.array(self.original_image.convert('RGB'))
        
        filters = {
            "Red Filter": (255, 0, 0),
            "Green Filter": (0, 255, 0),
            "Blue Filter": (0, 0, 255),
            "Cyan Filter": (0, 255, 255),
            "Magenta Filter": (255, 0, 255),
            "Yellow Filter": (255, 255, 0),
            "Orange Filter": (255, 165, 0),
            "Purple Filter": (128, 0, 128),
            "Pink Filter": (255, 192, 203),
            "Teal Filter": (0, 128, 128),
            "Lime Filter": (50, 205, 50),
            "Brown Filter": (165, 42, 42),
            "Gold Filter": (255, 215, 0),
            "Silver Filter": (192, 192, 192),
            "Sepia Filter": 'sepia'
        }
        
        if filter_name in filters:
            filter_val = filters[filter_name]
            
            if filter_val == 'sepia':
                # Sepia filter implementation
                img_array = np.array(self.original_image.convert('RGB')).astype(np.float32)
                sepia_matrix = np.array([
                    [0.393, 0.769, 0.189],
                    [0.349, 0.686, 0.168],
                    [0.272, 0.534, 0.131]
                ])
                sepia_img = img_array @ sepia_matrix.T
                sepia_img = np.clip(sepia_img, 0, 255).astype(np.uint8)
                self.current_image = Image.fromarray(sepia_img)
            else:
                r, g, b = filter_val
                
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                
                colored = np.zeros_like(img_array)
                colored[:, :, 0] = (gray.astype(np.float32) * r / 255).astype(np.uint8)
                colored[:, :, 1] = (gray.astype(np.float32) * g / 255).astype(np.uint8)
                colored[:, :, 2] = (gray.astype(np.float32) * b / 255).astype(np.uint8)
                
                self.current_image = Image.fromarray(colored)
            
            self.display_image()
            self.update_status(f"Applied {filter_name}")
            
    def apply_specific_color_filter(self, filter_name):
        if self.current_image is None or self.original_image is None:
            return
            
        filters = {
            "Red Filter": (255, 0, 0),
            "Green Filter": (0, 255, 0),
            "Blue Filter": (0, 0, 255),
            "Cyan Filter": (0, 255, 255),
            "Magenta Filter": (255, 0, 255),
            "Yellow Filter": (255, 255, 0),
            "Orange Filter": (255, 165, 0),
            "Purple Filter": (128, 0, 128),
            "Pink Filter": (255, 192, 203),
            "Teal Filter": (0, 128, 128),
            "Lime Filter": (50, 205, 50),
            "Sepia Filter": 'sepia'
        }
        
        if filter_name in filters:
            filter_val = filters[filter_name]
            img_array = np.array(self.original_image.convert('RGB'))
            
            if filter_val == 'sepia':
                img_array = img_array.astype(np.float32)
                sepia_matrix = np.array([
                    [0.393, 0.769, 0.189],
                    [0.349, 0.686, 0.168],
                    [0.272, 0.534, 0.131]
                ])
                sepia_img = img_array @ sepia_matrix.T
                sepia_img = np.clip(sepia_img, 0, 255).astype(np.uint8)
                self.current_image = Image.fromarray(sepia_img)
            else:
                r, g, b = filter_val
                
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                
                colored = np.zeros_like(img_array)
                colored[:, :, 0] = (gray.astype(np.float32) * r / 255).astype(np.uint8)
                colored[:, :, 1] = (gray.astype(np.float32) * g / 255).astype(np.uint8)
                colored[:, :, 2] = (gray.astype(np.float32) * b / 255).astype(np.uint8)
                
                self.current_image = Image.fromarray(colored)
            
            self.display_image()
            self.update_status(f"Applied {filter_name}")
            
    def localized_segmentation(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        
        self.hide_filter_control()
        
        self.selection_active = True
        self.selection_start = None
        self.selection_end = None
        self.selection_rect = None
        
        if self.comparison_mode and self.original_image is not None:
            self.segmentation_original = self.original_image.copy()
            self.update_status("Draw a box on the ORIGINAL image (left) to crop. ESC to cancel.")
        else:
            self.segmentation_original = self.current_image.copy()
            self.update_status("Draw a box on the image to segment. Click and drag to select region. ESC to cancel.")
        
        self.image_canvas.bind("<ButtonPress-1>", self.on_selection_start)
        self.image_canvas.bind("<B1-Motion>", self.on_selection_drag)
        self.image_canvas.bind("<ButtonRelease-1>", self.on_selection_end)
        self.root.bind("<Escape>", lambda e: self.cancel_selection())
        
    def cancel_selection(self):
        if self.selection_active:
            self.cleanup_selection()
            self.update_status("Selection cancelled")
    
    def on_selection_start(self, event):
        if not self.selection_active:
            return
        self.selection_start = (event.x, event.y)
        if self.selection_rect:
            self.image_canvas.delete(self.selection_rect)
            self.selection_rect = None
    
    def on_selection_drag(self, event):
        if not self.selection_active or self.selection_start is None:
            return
        
        if self.selection_rect:
            self.image_canvas.delete(self.selection_rect)
        
        self.selection_rect = self.image_canvas.create_rectangle(
            self.selection_start[0], self.selection_start[1],
            event.x, event.y,
            outline=self.colors['accent'], width=2, dash=(5, 5)
        )
    
    def on_selection_end(self, event):
        if not self.selection_active or self.selection_start is None:
            return
        
        self.selection_end = (event.x, event.y)
        
        cx1 = min(self.selection_start[0], self.selection_end[0])
        cy1 = min(self.selection_start[1], self.selection_end[1])
        cx2 = max(self.selection_start[0], self.selection_end[0])
        cy2 = max(self.selection_start[1], self.selection_end[1])
        
        if abs(cx2 - cx1) < 10 or abs(cy2 - cy1) < 10:
            self.update_status("Selection too small. Please draw a larger box.")
            if self.selection_rect:
                self.image_canvas.delete(self.selection_rect)
                self.selection_rect = None
            self.selection_start = None
            self.selection_end = None
            return
        
        img_coords = self.get_image_coordinates_on_canvas()
        if img_coords is None:
            self.update_status("Error: Could not determine image position")
            self.cleanup_selection()
            return
        
        img_x, img_y, img_w, img_h, scale = img_coords
        
        ix1 = max(0, int((cx1 - img_x) / scale))
        iy1 = max(0, int((cy1 - img_y) / scale))
        ix2 = min(self.segmentation_original.size[0], int((cx2 - img_x) / scale) + 1)
        iy2 = min(self.segmentation_original.size[1], int((cy2 - img_y) / scale) + 1)
        
        if ix2 <= ix1 or iy2 <= iy1:
            self.update_status("Invalid selection region. Please try again.")
            self.cleanup_selection()
            return
        
        self.cleanup_selection()
        
        self.apply_localized_segmentation_threaded(ix1, iy1, ix2, iy2)
    
    def get_image_coordinates_on_canvas(self):
        if self.segmentation_original is None:
            return None
            
        canvas_width = self.image_canvas.winfo_width()
        canvas_height = self.image_canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            return None
        
        img_width, img_height = self.segmentation_original.size
        
        if self.comparison_mode:
            half_width = (canvas_width - 20) // 2
            scale = min(half_width / img_width, canvas_height / img_height, 1.0)
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
            img_x = (half_width - new_width) // 2
            img_y = (canvas_height - new_height) // 2
        else:
            scale = min(canvas_width / img_width, canvas_height / img_height, 1.0)
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
            img_x = (canvas_width - new_width) // 2
            img_y = (canvas_height - new_height) // 2
        
        return (img_x, img_y, new_width, new_height, scale)
    
    def cleanup_selection(self):
        self.selection_active = False
        self.selection_start = None
        self.selection_end = None
        
        if self.selection_rect:
            self.image_canvas.delete(self.selection_rect)
            self.selection_rect = None
        
        self.image_canvas.unbind("<ButtonPress-1>")
        self.image_canvas.unbind("<B1-Motion>")
        self.image_canvas.unbind("<ButtonRelease-1>")
    
    def apply_localized_segmentation_threaded(self, x1, y1, x2, y2):
        def do_segmentation(img_array):
            return self._perform_accurate_segmentation(img_array, x1, y1, x2, y2)
        
        def on_complete(result):
            self.current_image = result
            self.display_image()
            self.update_status("Localized segmentation applied - background removed from selected region")
        
        img_array = np.array(self.segmentation_original)
        self.queue_operation(do_segmentation, (img_array,), callback=on_complete)
    
    def _perform_accurate_segmentation(self, original_img, x1, y1, x2, y2):

        # Convert numpy array directly WITHOUT color conversion
        if isinstance(original_img, np.ndarray):
            img = Image.fromarray(original_img)
        else:
            img = original_img

        # Keep original colors
        original_rgba = img.convert("RGBA")
        original_array = np.array(original_rgba)

        # Segmentation only for object detection
        segmented = remove(original_rgba)
        segmented_array = np.array(segmented)

        alpha = segmented_array[:, :, 3]

        # Detect objects
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
            (alpha > 0).astype(np.uint8),
            connectivity=8
        )

        remove_mask = np.zeros(alpha.shape, dtype=np.uint8)
        keep_mask = np.zeros(alpha.shape, dtype=np.uint8)

        for label in range(1, num_labels):

            x = stats[label, cv2.CC_STAT_LEFT]
            y = stats[label, cv2.CC_STAT_TOP]
            w = stats[label, cv2.CC_STAT_WIDTH]
            h = stats[label, cv2.CC_STAT_HEIGHT]

            intersects = (
                x < x2 and
                x + w > x1 and
                y < y2 and
                y + h > y1
            )

            object_mask = labels == label

            if intersects:
                keep_mask[object_mask] = 255
            else:
                remove_mask[object_mask] = 255

        # Use ORIGINAL RGB directly
        rgb_image = original_array[:, :, :3].copy()

        # Remove unwanted objects
        result_rgb = cv2.inpaint(
            rgb_image,
            remove_mask,
            5,
            cv2.INPAINT_TELEA
        )

        # Restore exact original selected object colors
        result_rgb[keep_mask == 255] = rgb_image[keep_mask == 255]

        # Rebuild RGBA
        final_result = np.dstack((
            result_rgb,
            np.full(alpha.shape, 255, dtype=np.uint8)
        ))

        return Image.fromarray(final_result)
        
    def background_removal(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        
        def do_removal(img):
            from rembg import remove
            return remove(img)
        
        def on_complete(result):
            self.current_image = result
            self.display_image()
            self.update_status("Background removed using Rembg (u2net)")
        
        self.queue_operation(do_removal, (self.current_image,), callback=on_complete)
            
    def analyze_areas(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        
        self.hide_filter_control()
        
        def do_analysis(img_array):
            return self._perform_area_analysis(img_array)
        
        def on_complete(result):
            self.current_image = result['image']
            self.display_image()
            info = result['info']
            self.update_status(
                f"Area Analysis: {info['num_objects']} objects, "
                f"Total Area: {info['total_object_area']:,}px, "
                f"Coverage: {info['coverage_percent']:.1f}%"
            )
        
        img_array = np.array(self.current_image)
        self.queue_operation(do_analysis, (img_array,), callback=on_complete)
    
    def analyze_centroids(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        
        self.hide_filter_control()
        
        def do_analysis(img_array):
            return self._perform_centroid_analysis(img_array)
        
        def on_complete(result):
            self.current_image = result['image']
            self.display_image()
            info = result['info']
            self.update_status(
                f"Centroid Analysis: {info['num_objects']} objects detected"
            )
        
        img_array = np.array(self.current_image)
        self.queue_operation(do_analysis, (img_array,), callback=on_complete)
    
    def _perform_area_analysis(self, img_array):
        import cv2
        import numpy as np
        
        h, w = img_array.shape[:2]
        total_area = h * w
        
        if len(img_array.shape) == 2:
            img_array = cv2.cvtColor(img_array, cv2.COLOR_GRAY2RGB)
        elif img_array.shape[2] == 4:
            img_array = cv2.cvtColor(img_array, cv2.COLOR_RGBA2RGB)
        
        # Improved preprocessing for better accuracy
        blurred = cv2.GaussianBlur(img_array, (7, 7), 0)
        gray = cv2.cvtColor(blurred, cv2.COLOR_RGB2GRAY)
        
        # Use Otsu thresholding for better object separation
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Clean up noise
        kernel = np.ones((3, 3), np.uint8)
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Find contours for accurate area measurement
        contours, hierarchy = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        min_area = 50
        object_data = []
        
        for i, cnt in enumerate(contours):
            area = cv2.contourArea(cnt)
            if area >= min_area:
                x, y, bw, bh = cv2.boundingRect(cnt)
                M = cv2.moments(cnt)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                else:
                    cx, cy = x + bw // 2, y + bh // 2
                
                object_data.append({
                    'id': i + 1,
                    'area': int(area),
                    'bbox': (x, y, bw, bh),
                    'centroid': (cx, cy)
                })
        
        # Create colored overlay
        display_img = self._draw_area_annotations(img_array.copy(), object_data, total_area)
        
        total_object_area = sum(obj['area'] for obj in object_data)
        num_objects = len(object_data)
        coverage_percent = (total_object_area / total_area) * 100 if total_area > 0 else 0
        
        return {
            'image': Image.fromarray(display_img),
            'info': {
                'num_objects': num_objects,
                'total_object_area': total_object_area,
                'total_image_area': total_area,
                'coverage_percent': coverage_percent,
                'objects': object_data
            }
        }
    
    def _perform_centroid_analysis(self, img_array):

        # Copy original image
        result = img_array.copy()

        # Convert to grayscale
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)

        # Threshold
        _, thresh = cv2.threshold(
            gray,
            0,
            255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )

        # Invert if needed
        white_pixels = np.sum(thresh == 255)
        black_pixels = np.sum(thresh == 0)

        if white_pixels > black_pixels:
            thresh = cv2.bitwise_not(thresh)

        # Connected components
        num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(
            thresh,
            connectivity=8
        )

        # =========================
        # IMAGE CENTER
        # =========================

        image_h, image_w = gray.shape

        image_center_x = image_w // 2
        image_center_y = image_h // 2

        # Draw image center (RED)
        cv2.circle(
            result,
            (image_center_x, image_center_y),
            10,
            (255, 0, 0),
            -1
        )

        cv2.putText(
            result,
            "IMAGE CENTER",
            (image_center_x + 15, image_center_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 0, 0),
            2
        )

        # =========================
        # OBJECT CENTERS
        # =========================

        object_count = 0

        for label in range(1, num_labels):

            # Ignore tiny objects/noise
            area = stats[label, cv2.CC_STAT_AREA]

            if area < 100:
                continue

            object_count += 1

            center_x = int(centroids[label][0])
            center_y = int(centroids[label][1])

            # Draw centroid (GREEN)
            cv2.circle(
                result,
                (center_x, center_y),
                8,
                (0, 255, 0),
                -1
            )

            # Draw label
            cv2.putText(
                result,
                f"OBJ {object_count}",
                (center_x + 10, center_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            print(
                f"Object {object_count} center: "
                f"({center_x}, {center_y})"
            )

        print(
            f"Image center: "
            f"({image_center_x}, {image_center_y})"
        )

        # Return result
        return {
            'image': Image.fromarray(result),
            'info': {
                'num_objects': object_count,
                'image_center': (
                    image_center_x,
                    image_center_y
                )
            }
        }
    
    def _draw_area_annotations(self, img, object_data, total_area):
        # Create new image with extra space at top for status panel
        panel_height = 36
        h, w = img.shape[:2]
        
        # New image with black bar at top
        display_img = np.zeros((h + panel_height, w, 3), dtype=np.uint8)
        display_img[panel_height:, :] = img
        
        total_object_area = sum(obj['area'] for obj in object_data)
        coverage = (total_object_area / total_area) * 100 if total_area > 0 else 0
        
        # Status text on black bar - no overlay on image
        status_text = f"Objects: {len(object_data)} | Area: {total_object_area:,}px ({coverage:.1f}%)"
        cv2.putText(display_img, status_text, (10, 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Sort by area for consistent coloring
        sorted_objects = sorted(object_data, key=lambda x: x['area'], reverse=True)
        
        # Distinct colors for areas
        colors = [
            (0, 150, 0), (200, 0, 0), (0, 0, 200), (180, 100, 0),
            (100, 0, 150), (0, 150, 150), (150, 50, 0), (50, 150, 50)
        ]
        
        # Draw bounding boxes, area labels, and center crosses (adjusted y position for new image)
        for i, obj in enumerate(sorted_objects):
            x, y, w, h = obj['bbox']
            cx, cy = obj['centroid']
            color = colors[i % len(colors)]
            
            # Adjust y to account for panel
            y_adj = y + panel_height
            cy_adj = cy + panel_height
            
            # Thin bounding box
            cv2.rectangle(display_img, (x, y_adj), (x + w, y_adj + h), color, 1)
            
            # Area label at top-left of box
            area_text = f"{obj['area']:,}"
            text_size = cv2.getTextSize(area_text, cv2.FONT_HERSHEY_SIMPLEX, 0.3, 1)[0]
            
            # Label background
            label_bg_y1 = max(y_adj - 12, panel_height + 2)
            label_bg_y2 = max(y_adj - 2, panel_height + 12)
            cv2.rectangle(display_img, (x, label_bg_y1), (x + text_size[0] + 4, label_bg_y2), color, -1)
            cv2.putText(display_img, area_text, (x + 2, label_bg_y2 - 2),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 255, 255), 1)
            
            # Cross marker (plus) at center
            size = 5
            cv2.line(display_img, (cx - size, cy_adj), (cx + size, cy_adj), (0, 0, 0), 2)
            cv2.line(display_img, (cx, cy_adj - size), (cx, cy_adj + size), (0, 0, 0), 2)
            cv2.line(display_img, (cx - size, cy_adj), (cx + size, cy_adj), color, 1)
            cv2.line(display_img, (cx, cy_adj - size), (cx, cy_adj + size), color, 1)
        
        return display_img
        
    def _draw_centroid_annotations(self, img, object_data, contours=None):
        # Draw directly on original image (no panel added)
        display_img = img.copy()
        h, w = img.shape[:2]
        
        # Subtle gray border around entire image
        cv2.rectangle(display_img, (0, 0), (w - 1, h - 1), (100, 100, 100), 2)
        
        # Bright, highly visible colors for centroid highlighting
        colors = [
            (0, 0, 255),    # Red
            (0, 255, 0),    # Green
            (255, 0, 0),    # Blue
            (0, 255, 255),  # Yellow
            (255, 0, 255),  # Magenta
            (255, 255, 0),  # Cyan
            (0, 128, 255),  # Orange
            (255, 0, 128),  # Pink
        ]
        
        # Draw thin contours only, no fill - keep images visible
        if contours:
            for i, cnt in enumerate(contours):
                area = cv2.contourArea(cnt)
                if area >= 50:  # min_area threshold
                    color = colors[i % len(colors)]
                    # Thin contour outline only
                    cv2.drawContours(display_img, [cnt], -1, color, 1)
        
        # Draw subtle centroid markers on original image coordinates
        for obj in object_data:
            cx, cy = obj['centroid']
            obj_id = obj['id']
            color = colors[(obj_id - 1) % len(colors)]
            
            # Visible plus marker at centroid with object color
            size = 10
            thickness = 2
            # Draw horizontal line with object color
            cv2.line(display_img, (cx - size, cy), (cx + size, cy), color, thickness)
            # Draw vertical line with object color
            cv2.line(display_img, (cx, cy - size), (cx, cy + size), color, thickness)
            
            # Black outline for visibility
            cv2.line(display_img, (cx - size, cy), (cx + size, cy), (0, 0, 0), 1)
            cv2.line(display_img, (cx, cy - size), (cx, cy + size), (0, 0, 0), 1)
            
            # Bright center dot
            cv2.circle(display_img, (cx, cy), 3, color, -1)
            cv2.circle(display_img, (cx, cy), 3, (0, 0, 0), 1)
            
            # ID label with subtle background
            label = str(obj_id)
            text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.35, 1)[0]
            label_x = cx - text_size[0] // 2
            label_y = cy - 12
            
            # Semi-transparent label background
            overlay = display_img.copy()
            cv2.rectangle(overlay, (label_x - 2, label_y - 8), 
                         (label_x + text_size[0] + 2, label_y + 2), (40, 40, 40), -1)
            cv2.addWeighted(overlay, 0.6, display_img, 0.4, 0, display_img)
            cv2.putText(display_img, label, (label_x, label_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, (220, 220, 220), 1)
        
        return display_img
        
    def draw_bounding_boxes(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        
        self.hide_filter_control()
        
        img_array = np.array(self.current_image)
        ih, iw = img_array.shape[:2]
        
        # Convert to grayscale for processing
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array.copy()
        
        # Apply Gaussian blur and adaptive thresholding
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Morphological operations to clean up noise
        kernel = np.ones((3, 3), np.uint8)
        binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Create new image with extra space at top for status panel
        panel_height = 40
        total_area = iw * ih
        
        # New image with black bar at top
        display_img = np.zeros((ih + panel_height, iw, 3), dtype=np.uint8)
        display_img[panel_height:, :] = img_array
        
        # Status text on black bar - no overlay on image
        status_text = f"Objects: {len([c for c in contours if cv2.contourArea(c) >= 100])} | Image: {total_area:,}px"
        cv2.putText(display_img, status_text, (10, 28),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1)
        
        # Draw yellow border around the entire image (adjusted for panel)
        cv2.rectangle(display_img, (0, panel_height), (iw - 1, ih + panel_height - 1), (255, 255, 0), 3)
        
        # Filter small contours and draw bounding boxes (adjusted y position)
        min_area = 100
        drawn_count = 0
        colors = [(0, 150, 0), (200, 0, 0), (0, 0, 200), (180, 100, 0), (150, 0, 150)]
        
        for i, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            if area < min_area:
                continue
            
            # Get bounding box
            x, y, w, h = cv2.boundingRect(contour)
            color = colors[drawn_count % len(colors)]
            
            # Adjust y for panel
            y_adj = y + panel_height
            
            # Draw bounding box
            cv2.rectangle(display_img, (x, y_adj), (x + w, y_adj + h), color, 2)
            
            # Add label with background
            label = f"#{drawn_count + 1}: {int(area)}"
            text_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.35, 1)[0]
            label_bg_y1 = max(y_adj - 14, panel_height + 2)
            label_bg_y2 = max(y_adj - 2, panel_height + 14)
            cv2.rectangle(display_img, (x, label_bg_y1), (x + text_size[0] + 4, label_bg_y2), color, -1)
            cv2.putText(display_img, label, (x + 2, label_bg_y2 - 3),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1)
            
            drawn_count += 1
        
        self.current_image = Image.fromarray(display_img)
        self.display_image()
        self.update_status(f"Bounding boxes drawn for {drawn_count} detected objects")
        
        
    def rotate_image(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
            
        dialog = tk.Toplevel(self.root)
        dialog.title("Rotate Image")
        dialog.geometry("350x250")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.colors['card'])
        
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        main_frame = tk.Frame(dialog, bg=self.colors['card'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="Rotation Settings", font=('Segoe UI', 14, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(0, 20))
        
        tk.Label(main_frame, text="Rotation angle (degrees):", font=('Segoe UI', 11),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(10, 5))
        angle_var = tk.DoubleVar(value=45)
        tk.Spinbox(main_frame, from_=-360, to=360, textvariable=angle_var, width=15,
                  font=('Segoe UI', 11)).pack(pady=(0, 20))
        
        def apply():
            angle = angle_var.get()
            rotated = self.current_image.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
            self.current_image = rotated
            self.display_image()
            self.update_status(f"Rotated by {angle} degrees")
            self.update_info()
            dialog.destroy()
            
        tk.Button(main_frame, text="Apply Rotation", command=apply, font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['primary'], fg='white', relief=tk.FLAT, padx=25, pady=10).pack(pady=10)
            
    def mirror_horizontal(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
            
        mirrored = ImageOps.mirror(self.current_image)
        self.current_image = mirrored
        self.display_image()
        self.update_status("Mirrored horizontally")
        
    def mirror_vertical(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
            
        mirrored = ImageOps.flip(self.current_image)
        self.current_image = mirrored
        self.display_image()
        self.update_status("Mirrored vertically")
        
    def translate_image(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
            
        dialog = tk.Toplevel(self.root)
        dialog.title("Translate Image")
        dialog.geometry("350x350")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.colors['card'])
        
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        main_frame = tk.Frame(dialog, bg=self.colors['card'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="Translation Settings", font=('Segoe UI', 14, 'bold'),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(0, 20))
        
        tk.Label(main_frame, text="X offset (pixels):", font=('Segoe UI', 11),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(10, 5))
        x_var = tk.IntVar(value=50)
        tk.Spinbox(main_frame, from_=-500, to=500, textvariable=x_var, width=15,
                  font=('Segoe UI', 11)).pack(pady=(0, 15))
        
        tk.Label(main_frame, text="Y offset (pixels):", font=('Segoe UI', 11),
                bg=self.colors['card'], fg=self.colors['text']).pack(pady=(5, 5))
        y_var = tk.IntVar(value=50)
        tk.Spinbox(main_frame, from_=-500, to=500, textvariable=y_var, width=15,
                  font=('Segoe UI', 11)).pack(pady=(0, 20))
        
        def apply():
            x = x_var.get()
            y = y_var.get()
            
            img_array = np.array(self.current_image)
            h, w = img_array.shape[:2]
            
            M = np.float32([[1, 0, x], [0, 1, y]])
            translated = cv2.warpAffine(img_array, M, (w, h), borderMode=cv2.BORDER_CONSTANT, 
                                       borderValue=(128, 128, 128))
            
            self.current_image = Image.fromarray(translated)
            self.display_image()
            self.update_status(f"Translated by ({x}, {y})")
            dialog.destroy()
            
        tk.Button(main_frame, text="Apply Translation", command=apply, font=('Segoe UI', 11, 'bold'),
                 bg=self.colors['primary'], fg='white', relief=tk.FLAT, padx=25, pady=10).pack(pady=10)
        
    def clear_cache(self):
        self.display_cache.clear()
        self.update_status("Display cache cleared")
        
    def cleanup_memory(self):
        import gc
        self.display_cache.clear()
        gc.collect()
        self.update_status("Memory cleaned up")
        
    def show_histogram(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        
        self.hide_filter_control()
        
        img_array = np.array(self.current_image)
        
        fig, axes = plt.subplots(2, 2, figsize=(12, 10), dpi=100, 
                                 gridspec_kw={'hspace': 0.3, 'wspace': 0.3})
        fig.patch.set_facecolor('#1a1a2e')
        
        # Flatten axes for easier iteration
        axes = axes.flatten()
        
        colors = [
            ('#ef4444', 'Red Channel'),
            ('#22c55e', 'Green Channel'),
            ('#3b82f6', 'Blue Channel'),
            ('#ffffff', 'Combined RGB')
        ]
        
        for i, (col, name) in enumerate(colors):
            ax = axes[i]
            ax.set_facecolor('#0f0f1a')
            
            if i < 3:
                # Individual channel histogram
                histr = cv2.calcHist([img_array], [i], None, [256], [0, 256])
                ax.plot(histr, color=col, linewidth=2.5)
                ax.fill_between(range(256), histr.flatten(), alpha=0.4, color=col)
                ax.set_title(f'{name} Histogram', fontsize=14, fontweight='bold', pad=10, color='white')
            else:
                # Combined RGB histogram
                rgb_colors = ('#ef4444', '#22c55e', '#3b82f6')
                rgb_names = ('R', 'G', 'B')
                for j, (rgb_col, rgb_name) in enumerate(zip(rgb_colors, rgb_names)):
                    histr = cv2.calcHist([img_array], [j], None, [256], [0, 256])
                    ax.plot(histr, color=rgb_col, label=f'{rgb_name}', linewidth=2)
                    ax.fill_between(range(256), histr.flatten(), alpha=0.15, color=rgb_col)
                ax.legend(loc='upper right', fontsize=10, framealpha=0.9, facecolor='#1a1a2e', labelcolor='white')
                ax.set_title('Combined RGB Histogram', fontsize=14, fontweight='bold', pad=10, color='white')
            
            ax.set_xlim([0, 255])
            ax.set_xlabel('Pixel Value', fontsize=11, fontweight='bold', color='white')
            ax.set_ylabel('Frequency', fontsize=11, fontweight='bold', color='white')
            ax.grid(True, alpha=0.2, linestyle='--', linewidth=0.5, color='gray')
            ax.tick_params(colors='white')
            ax.spines['bottom'].set_color('white')
            ax.spines['top'].set_color('white')
            ax.spines['right'].set_color('white')
            ax.spines['left'].set_color('white')
        
        plt.tight_layout(pad=2.0)
        
        hist_window = tk.Toplevel(self.root)
        hist_window.title("RGB Histogram Analysis - Separate Channels")
        hist_window.geometry("1100x850")
        hist_window.configure(bg='#0f0f1a')
        
        canvas = FigureCanvasTkAgg(fig, master=hist_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        plt.close(fig)
        
        self.update_status("RGB Histogram (separate channels) displayed")
        
    def binary_projection(self):
        if self.current_image is None:
            messagebox.showwarning("Warning", "No image loaded")
            return
        
        self.hide_filter_control()
        
        # Convert to grayscale
        gray = np.array(self.current_image.convert('L'))
        
        # Apply Gaussian blur to reduce noise before thresholding
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Use Otsu's thresholding for optimal binary separation
        _, binary = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        h, w = binary.shape
        
        # Calculate projections with full precision (no downsampling)
        # Sum white pixels (255) and normalize to get pixel counts
        vertical_proj = np.sum(binary == 255, axis=0).astype(np.float32)
        horizontal_proj = np.sum(binary == 255, axis=1).astype(np.float32)
        
        # Create window
        proj_window = tk.Toplevel(self.root)
        proj_window.title("Binary Projection Analysis - Full Resolution")
        proj_window.geometry("1200x900")
        proj_window.configure(bg='#0f0f1a')
        
        # Create figure with 3 subplots
        fig = plt.figure(figsize=(14, 12), dpi=100)
        fig.patch.set_facecolor('#1a1a2e')
        
        # Create grid: binary image on left, projections on right
        gs = fig.add_gridspec(2, 2, height_ratios=[1, 1], width_ratios=[1, 1],
                              hspace=0.3, wspace=0.3)
        
        ax_binary = fig.add_subplot(gs[:, 0])  # Left side - full height
        ax_horiz = fig.add_subplot(gs[0, 1])   # Top right
        ax_vert = fig.add_subplot(gs[1, 1])    # Bottom right
        
        # Binary image (resize only for display if too large, keep original for calculations)
        display_h, display_w = h, w
        if h > 800 or w > 600:
            scale = min(800 / h, 600 / w)
            display_h, display_w = int(h * scale), int(w * scale)
            display_binary = cv2.resize(binary, (display_w, display_h), interpolation=cv2.INTER_AREA)
        else:
            display_binary = binary
            
        ax_binary.imshow(display_binary, cmap='gray', aspect='equal', interpolation='nearest')
        ax_binary.set_title(f'Binary Image ({w}x{h})', fontsize=14, fontweight='bold', pad=10, color='white')
        ax_binary.axis('off')
        ax_binary.set_facecolor('#0f0f1a')
        
        # Horizontal projection (full resolution) - displayed as horizontal bars
        ax_horiz.fill_betweenx(range(len(horizontal_proj)), 0, horizontal_proj, alpha=0.7, color='#6366f1')
        ax_horiz.plot(horizontal_proj, range(len(horizontal_proj)), color='#a78bfa', linewidth=1.5)
        ax_horiz.set_ylabel('Row (pixels)', fontsize=11, fontweight='bold', color='white')
        ax_horiz.set_xlabel('White Pixel Count', fontsize=11, fontweight='bold', color='white')
        ax_horiz.set_title(f'Horizontal Projection ({len(horizontal_proj)} points)', fontsize=13, fontweight='bold', pad=10, color='white')
        ax_horiz.invert_yaxis()
        ax_horiz.grid(True, alpha=0.2, linestyle='--', linewidth=0.5, color='gray')
        ax_horiz.set_facecolor('#0f0f1a')
        ax_horiz.tick_params(colors='white')
        for spine in ax_horiz.spines.values():
            spine.set_color('white')
        
        # Vertical projection (full resolution)
        ax_vert.fill_between(range(len(vertical_proj)), vertical_proj, alpha=0.7, color='#ec4899')
        ax_vert.plot(vertical_proj, color='#f9a8d4', linewidth=1.5)
        ax_vert.set_xlabel('Column (pixels)', fontsize=11, fontweight='bold', color='white')
        ax_vert.set_ylabel('White Pixel Count', fontsize=11, fontweight='bold', color='white')
        ax_vert.set_title(f'Vertical Projection ({len(vertical_proj)} points)', fontsize=13, fontweight='bold', pad=10, color='white')
        ax_vert.grid(True, alpha=0.2, linestyle='--', linewidth=0.5, color='gray')
        ax_vert.set_facecolor('#0f0f1a')
        ax_vert.tick_params(colors='white')
        for spine in ax_vert.spines.values():
            spine.set_color('white')
        
        plt.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, master=proj_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        plt.close(fig)
        
        # Show statistics
        total_white = np.sum(binary == 255)
        total_black = np.sum(binary == 0)
        self.update_status(f"Binary Projection: {w}x{h} | White: {total_white:,} | Black: {total_black:,} | Full resolution, no downsampling")
        
def main():
    root = tk.Tk()
    root.title("PixelCraft - Image Processing Studio")
    
    root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}+0+0")
    root.state('zoomed')
    
    app = ModernImageProcessorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
