import tkinter as tk
from tkinter import font
from tkinter import filedialog

from PIL import Image, ImageTk

from collections import Counter
import colorsys

import loadconfig

config = loadconfig.Config()




def load_colors_from_image(image):
    '''
    Loads colors from image.
    '''
    # Downsize image
    image.thumbnail((150, 150))
    
    # Extract (r, g, b) pixel values
    colors = Counter(list(image.getdata()))

    # Convert to (h, s, l) and filter by saturation & lightness
    color_base, color_accent = ([], [])
    for r, g, b in colors:
        h, l, s = colorsys.rgb_to_hls(r/255, g/255, b/255)

        if s > 0.4 and 0.4 < l < 0.9:
            color_accent.append((r, g, b))
        elif s < 0.2 and l < 0.4:
            color_base.append((r, g, b))
        
    # Extract base colors
    color_base = Counter(color_base).most_common(1)[0][0]
    color_font_base = 'white' if colorsys.rgb_to_hls(color_base[0]/255, color_base[1]/255, color_base[2]/255)[1] < 0.5 else 'black'
    color_base = '#%02x%02x%02x' % color_base
    
    
    # Extract accent colors
    color_accent = Counter(color_accent).most_common(1)[0][0]
    color_font_accent = 'white' if colorsys.rgb_to_hls(color_accent[0]/255, color_accent[1]/255, color_accent[2]/255)[1] < 0.5 else 'black'
    color_accent = '#%02x%02x%02x' % color_accent
    

    return color_base, color_font_base, color_accent, color_font_accent




class Vault(tk.Tk):
    def __init__(self):
        '''
        Initalizes vault app.
        '''
        super().__init__()

        # Set root window title & icon
        self.title(config.WINDOW_TITLE)
        self.iconphoto(True, ImageTk.PhotoImage(Image.open(config.WINDOW_ICON).resize((32, 32))))

        # Set root window dimensions
        self.geometry(f'{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}')
        self.maxsize(self.winfo_screenwidth(), self.winfo_screenheight())

        # Load style
        self._load_style()

        # Build login frame
        self._build_login_frame()


    def _load_style(self):
        '''
        Loads style from config.
        '''
        # Fonts
        self.font_title = font.Font(family=config.FONT_TITLE_FAMILY, size=config.FONT_TITLE_SIZE)
        self.font_body = font.Font(family=config.FONT_BODY_FAMILY, size=config.FONT_BODY_SIZE)

        # Images
        image_bg = Image.open(config.WINDOW_BACKGROUND)
        self.bg = ImageTk.PhotoImage(image_bg.resize((self.winfo_screenwidth(), self.winfo_screenheight())))

        # Colors
        self.color_base, self.color_font_base, self.color_accent, self.color_font_accent = load_colors_from_image(image_bg)


    def _clear_root_window(self):
        '''
        Clears root window.
        '''
        for widget in self.winfo_children():
            widget.pack_forget()


    def _build_login_frame(self):
        '''
        Build login frame.
        '''
        self.frame_login = FFrame(self)
        self.frame_login.build_center_grid(rows=5, cols=4)
        self.frame_login.pack(fill='both', expand=True)

        self.label_bg = tk.Label(
            self.frame_login, 
            text='Login\n\n\n\n\n\n', 
            font=self.font_title, 
            fg='white',
            compound='center',
            image=self.bg
            ).place(x=0, y=0, relheight=1, relwidth=1)
        
        self.entr_password = PEntry(
            self.frame_login, 
            placeholder='password...',
            font=self.font_body,
            relief='flat',
            borderwidth=0,
            width=50
            )
        self.entr_password .grid(row=1, column=1, columnspan=2, padx=10, pady=5, sticky='NESW')
        
        self.entr_keyfile = PEntry(
            self.frame_login, 
            placeholder='keyfile...',
            font=self.font_body,
            relief='flat',
            borderwidth=0,
            width=42
            )
        self.entr_keyfile.grid(row=2, column=1, padx=(10, 5), pady=5, sticky='NESW')

        self.bttn_select = tk.Button(
            self.frame_login, 
            text='Select',
            font=self.font_body,
            fg=self.color_font_base,
            bg=self.color_base,
            relief='flat',
            borderwidth=0,
            width=8,
            command=self._select_keyfile
            ).grid(row=2, column=2, padx=(5, 10), pady=5, sticky='NESW')
        
        self.bttn_submit = tk.Button(
            self.frame_login, 
            text='Submit',
            font=self.font_body,
            fg=self.color_font_accent,
            bg=self.color_accent,
            relief='flat',
            borderwidth=0,
            width=50,
            command=self._submit_login
            ).grid(row=3, column=1, columnspan=2, padx=10, pady=(5, 10), sticky='NESW')


    def _select_keyfile(self):
        '''
        Opens directory viewer to select keyfile.
        '''
        path_keyfile = filedialog.askopenfilename(
            title="Select a file",
            filetypes=(("Key Files", "*.key"), ("All files", "*.*"))
            )
        if path_keyfile:
            self.entr_keyfile._clear_placeholder()
            self.entr_keyfile.insert(0, path_keyfile)


    def _submit_login(self):
        '''
        Submits login info.
        '''
        password = self.entr_password.get()
        keyfile = self.entr_keyfile.get()

        self._clear_root_window()
        self._build_home_frame()


    def _build_home_frame(self):
        '''
        Build home frame.
        '''
        self.frame_home = FFrame(self)
        self.frame_home.build_center_grid(rows=5, cols=4)
        self.frame_home.pack(fill='both', expand=True)
        
        self.label_bg = tk.Label(
        self.frame_home, 
        image=self.bg
        ).place(x=0, y=0, relheight=1, relwidth=1)




class PEntry(tk.Entry):
    def __init__(self, master:tk.Tk = None, placeholder:str = 'PLACEHOLDER', placeholder_color:str = 'grey', *args, **kwargs):
        '''
        Entry widget with placeholder text.
        '''
        super().__init__(master, *args, **kwargs)

        self.placeholder = placeholder
        self.default_fg_color = self["fg"]
        self.placeholder_fg_color = placeholder_color

        self.bind('<FocusOut>', self._add_placeholder)
        self.bind('<FocusIn>', self._clear_placeholder)

        self._add_placeholder()

    def _add_placeholder(self, event=None):
        '''
        Adds placeholder into entry.
        '''
        if not self.get():
            self.insert(0, self.placeholder)
            self['fg'] = self.placeholder_fg_color

    def _clear_placeholder(self, event=None):
        '''
        Clears placeholder from entry.
        '''
        if self.get() == self.placeholder and self['fg'] == self.placeholder_fg_color:
            self.delete(0, tk.END)
            self['fg'] = self.default_fg_color




class FFrame(tk.Frame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)

    def build_center_grid(self, rows:int, cols:int):
        '''
        Builds centered grid layout in frame.
            :rows: number of rows in grid.
            :cols: number of columns in grid.
        '''
        self.grid_rowconfigure(0, weight=1)
        for rdx in range(1, rows-1): self.grid_rowconfigure(rdx, weight=0)
        self.grid_rowconfigure(rows-1, weight=1)

        self.grid_columnconfigure(0, weight=1)
        for cdx in range(1, cols-1): self.grid_columnconfigure(cdx, weight=0)
        self.grid_columnconfigure(cols-1, weight=1)


if __name__ == '__main__':
    app = Vault()
    app.mainloop()