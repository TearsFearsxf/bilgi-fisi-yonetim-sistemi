# Modern buton ve widget oluşturma fonksiyonları

def create_modern_button(parent, text, command, bg_color, width=15):
    """Modern buton oluştur"""
    import tkinter as tk
    
    btn = tk.Button(parent, text=text,
                   font=('Segoe UI', 10, 'bold'),
                   bg=bg_color, fg='white',
                   activebackground='#0097A7',
                   activeforeground='white',
                   relief=tk.FLAT, cursor='hand2',
                   padx=15, pady=8, width=width,
                   command=command)
    
    # Hover efekti
    def on_enter(e):
        btn['bg'] = '#0097A7'
    def on_leave(e):
        btn['bg'] = bg_color
    
    btn.bind('<Enter>', on_enter)
    btn.bind('<Leave>', on_leave)
    
    return btn
