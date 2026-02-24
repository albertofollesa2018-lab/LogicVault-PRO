import customtkinter as ctk
from tkinter import Menu, messagebox
import os
import string
import random
import shutil
import winsound
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.fernet import Fernet

# --- CONFIGURATION ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class LogicVaultPRO(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("LogicVault PRO")
        self.geometry("1200x800")

        self.data_folder = "Vault_Data"
        self.config_file = os.path.join(self.data_folder, "config.txt")
        self.icons_gallery = ["📁", "💼", "🎮", "📱", "🌐", "🔑", "📧", "👤", "🛡️", "💰", "🛒", "📸", "🎵", "🎬", "📍", "🏠", "☁️", "⚙️", "🔒", "🔥"]
        
        self.fernet = None 
        
        if not os.path.exists(self.data_folder):
            os.makedirs(self.data_folder)

        self.current_folder = None
        self.all_record_buttons = [] 

        if not os.path.exists(self.config_file):
            self.setup_new_password_screen()
        else:
            self.login_screen()

    # --- ENCRYPTION ENGINE ---
    def setup_encryption(self, master_password):
        password = master_password.encode()
        salt = b'logic_vault_pro_ultra_salt' 
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password))
        self.fernet = Fernet(key)

    def encrypt_data(self, data):
        return self.fernet.encrypt(data.encode()).decode()

    def decrypt_data(self, encrypted_data):
        try:
            return self.fernet.decrypt(encrypted_data.encode()).decode()
        except:
            return "ERROR|ERROR"

    def play_click(self):
        try: winsound.Beep(2000, 20)
        except: pass

    def clear_all(self):
        for widget in self.winfo_children(): widget.destroy()

    def check_strength(self, pwd):
        if not pwd: return 0, "Too Short", "#333"
        score = 0
        if len(pwd) >= 8: score += 1
        if len(pwd) >= 12: score += 1
        if any(c in string.digits for c in pwd): score += 1
        if any(c in string.punctuation for c in pwd): score += 1
        if any(c in string.ascii_uppercase for c in pwd): score += 1
        if len(pwd) < 6: return 0.1, "VERY WEAK", "#FF4C4C"
        if score <= 1: return 0.3, "WEAK", "#FF8C42"
        if score == 2: return 0.5, "MEDIUM", "#FFD700"
        if score == 3: return 0.7, "STRONG", "#90EE90"
        return 1.0, "VERY SECURE", "#2D8A2D"

    # --- AUTH ---
    def setup_new_password_screen(self):
        self.clear_all()
        f = ctk.CTkFrame(self); f.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(f, text="Initialize LogicVault PRO", font=("Segoe UI", 24, "bold")).pack(pady=20)
        self.new_p = ctk.CTkEntry(f, placeholder_text="Set Master Password", show="*", width=300)
        self.new_p.pack(padx=40, pady=10)
        ctk.CTkButton(f, text="Create Encrypted Vault", command=self.save_master).pack(pady=30)

    def save_master(self):
        self.play_click()
        pwd = self.new_p.get()
        if len(pwd) >= 4:
            self.setup_encryption(pwd)
            encrypted_verify = self.encrypt_data("vault_access_granted")
            with open(self.config_file, "w") as f: f.write(encrypted_verify)
            self.build_main_ui()

    def login_screen(self):
        self.clear_all()
        f = ctk.CTkFrame(self); f.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(f, text="LogicVault PRO", font=("Segoe UI", 28, "bold")).pack(pady=20)
        self.l_entry = ctk.CTkEntry(f, placeholder_text="Master Password", show="*", width=250)
        self.l_entry.pack(padx=40, pady=10)
        ctk.CTkButton(f, text="Decrypt & Unlock", command=self.attempt_login).pack(pady=30)

    def attempt_login(self):
        self.play_click()
        pwd_attempt = self.l_entry.get()
        try:
            with open(self.config_file, "r") as f: saved_enc = f.read().strip()
            self.setup_encryption(pwd_attempt)
            if self.decrypt_data(saved_enc) == "vault_access_granted":
                self.build_main_ui()
            else:
                messagebox.showerror("Auth Error", "Wrong Master Password!")
        except:
            messagebox.showerror("Auth Error", "Vault Access Failed!")

    # --- MAIN UI ---
    def build_main_ui(self):
        self.clear_all()
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=0) 
        self.grid_rowconfigure(0, weight=1)

        # Side (Left)
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        ctk.CTkLabel(self.sidebar, text="VAULT PRO", font=("Segoe UI", 20, "bold")).pack(pady=25)
        
        self.search_var = ctk.StringVar()
        ctk.CTkEntry(self.sidebar, placeholder_text="🔍 Search records...", textvariable=self.search_var).pack(padx=20, pady=10, fill="x")
        self.search_var.trace_add("write", self.filter_results)

        ctk.CTkButton(self.sidebar, text="+ New Category", fg_color="#333333", command=self.show_new_cat_panel).pack(padx=20, pady=10)
        self.folder_scroll = ctk.CTkScrollableFrame(self.sidebar, label_text="Categories")
        self.folder_scroll.pack(padx=10, pady=10, fill="both", expand=True)

        # Center View
        self.main_view = ctk.CTkFrame(self, fg_color="transparent")
        self.main_view.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        
        # RESTORED GENERATOR PANEL
        self.build_generator_ui()

        self.records_scroll = ctk.CTkScrollableFrame(self.main_view, label_text="Stored Records (Encrypted)")
        self.records_scroll.pack(padx=0, pady=10, fill="both", expand=True)

        self.inspector = ctk.CTkFrame(self, width=350, corner_radius=0, border_width=1, border_color="#333333")
        
        self.refresh_folders()

    def build_generator_ui(self):
        gen_f = ctk.CTkFrame(self.main_view)
        gen_f.pack(fill="x", pady=(0, 10))
        
        top = ctk.CTkFrame(gen_f, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(top, text="ADVANCED GENERATOR", font=("Segoe UI", 12, "bold")).pack(side="left")
        
        self.gen_len_label = ctk.CTkLabel(top, text="Length: 16")
        self.gen_len_label.pack(side="right")
        
        self.gen_slider = ctk.CTkSlider(gen_f, from_=8, to=40, command=lambda v: self.gen_len_label.configure(text=f"Length: {int(v)}"))
        self.gen_slider.set(16); self.gen_slider.pack(fill="x", padx=20, pady=5)
        
        opts = ctk.CTkFrame(gen_f, fg_color="transparent")
        opts.pack(fill="x", padx=20, pady=5)
        self.use_upper = ctk.CTkCheckBox(opts, text="ABC", width=60); self.use_upper.select(); self.use_upper.pack(side="left")
        self.use_digits = ctk.CTkCheckBox(opts, text="123", width=60); self.use_digits.select(); self.use_digits.pack(side="left")
        self.use_sym = ctk.CTkCheckBox(opts, text="#$!", width=60); self.use_sym.select(); self.use_sym.pack(side="left")
        
        ctk.CTkButton(gen_f, text="Generate & Copy to Clipboard", height=35, command=self.gen_pwd_pro).pack(pady=10, padx=20, fill="x")

    def gen_pwd_pro(self):
        self.play_click()
        pool = string.ascii_lowercase
        if self.use_upper.get(): pool += string.ascii_uppercase
        if self.use_digits.get(): pool += string.digits
        if self.use_sym.get(): pool += "!@#$%^&*"
        
        res = "".join(random.choice(pool) for _ in range(int(self.gen_slider.get())))
        self.clipboard_clear(); self.clipboard_append(res)

    def refresh_folders(self):
        for w in self.folder_scroll.winfo_children(): w.destroy()
        for f in sorted(os.listdir(self.data_folder)):
            if os.path.isdir(os.path.join(self.data_folder, f)):
                btn = ctk.CTkButton(self.folder_scroll, text=f, anchor="w", fg_color="transparent",command=lambda n=f: [self.play_click(), self.open_folder(n)])
                btn.pack(fill="x", pady=2)
                btn.bind("<Button-3>", lambda e, n=f: self.show_context_menu(e, n, "folder"))

    def open_folder(self, name):
        self.current_folder = name
        self.refresh_records()

    def refresh_records(self):
        for w in self.records_scroll.winfo_children(): w.destroy()
        self.all_record_buttons = []
        if not self.current_folder: return
        path = os.path.join(self.data_folder, self.current_folder)
        ctk.CTkButton(self.records_scroll, text="+ Add New Encrypted Record", fg_color="#2D8A2D", command=self.show_add_record_panel).pack(pady=10)
        for file in sorted(os.listdir(path)):
            if file.endswith(".txt"):
                btn = ctk.CTkButton(self.records_scroll, text=file.replace(".txt",""), anchor="w", 
                                    command=lambda f=file: [self.play_click(), self.show_inspector(f)])
                btn.pack(padx=10, pady=2, fill="x")
                self.all_record_buttons.append(btn)
                btn.bind("<Button-3>", lambda e, f=file: self.show_context_menu(e, f, "record"))

    def show_context_menu(self, event, name, mode):
        m = Menu(self, tearoff=0, bg="#333", fg="white", borderwidth=0)
        m.add_command(label="✏️ Edit / View", command=lambda: self.show_inspector(name) if mode=="record" else self.show_edit_folder_panel(name))
        m.add_separator()
        m.add_command(label="🗑️ Delete Permanently", command=lambda: self.delete_item(name, mode))
        m.post(event.x_root, event.y_root)

    def show_inspector(self, filename):
        self.inspector.grid(row=0, column=2, sticky="nsew")
        for w in self.inspector.winfo_children(): w.destroy()

        path = os.path.join(self.data_folder, self.current_folder, filename)
        with open(path, "r") as f: encrypted_content = f.read()
        
        data = self.decrypt_data(encrypted_content)
        u, p = data.split("|", 1) if "|" in data else (data, "")

        ctk.CTkLabel(self.inspector, text="ENCRYPTED DETAILS", font=("Segoe UI", 18, "bold")).pack(pady=20)
        
        ctk.CTkLabel(self.inspector, text="Icon:").pack()
        icon_var = ctk.StringVar(value=filename[0] if filename[0] in self.icons_gallery else "🔑")
        ctk.CTkOptionMenu(self.inspector, values=self.icons_gallery, variable=icon_var).pack(pady=5)

        ctk.CTkLabel(self.inspector, text="Service Name").pack(pady=(10,0))
        name_ent = ctk.CTkEntry(self.inspector, width=280)
        pure = filename.replace(".txt","")[2:] if " " in filename[:3] else filename.replace(".txt","")
        name_ent.insert(0, pure); name_ent.pack(pady=5)
        
        ctk.CTkLabel(self.inspector, text="User / Email").pack(pady=(10,0))
        u_ent = ctk.CTkEntry(self.inspector, width=280); u_ent.insert(0, u); u_ent.pack(pady=5)
        
        ctk.CTkLabel(self.inspector, text="Password").pack(pady=(10,0))
        p_ent = ctk.CTkEntry(self.inspector, width=280, show="*"); p_ent.insert(0, p); p_ent.pack(pady=5)

        strength_bar = ctk.CTkProgressBar(self.inspector, width=280, height=8)
        strength_bar.pack(pady=(10, 2))
        strength_label = ctk.CTkLabel(self.inspector, text="", font=("Segoe UI", 10, "bold"))
        strength_label.pack()

        def update_meter(*args):
            val, txt, color = self.check_strength(p_ent.get())
            strength_bar.set(val)
            strength_bar.configure(progress_color=color)
            strength_label.configure(text=txt, text_color=color)

        p_ent.bind("<KeyRelease>", update_meter); update_meter()
        ctk.CTkButton(self.inspector, text="👁 Show/Hide", fg_color="#444", height=25, command=lambda: p_ent.configure(show="" if p_ent.cget("show")=="*" else "*")).pack(pady=10)

        def save():
            self.play_click()
            new_fname = f"{icon_var.get()} {name_ent.get()}.txt"
            new_path = os.path.join(self.data_folder, self.current_folder, new_fname)
            if os.path.exists(path) and new_fname != filename: os.rename(path, new_path)
            
            raw_data = f"{u_ent.get()}|{p_ent.get()}"
            encrypted_data = self.encrypt_data(raw_data)
            with open(new_path, "w") as f: f.write(encrypted_data)
            self.refresh_records(); self.inspector.grid_forget()

        ctk.CTkButton(self.inspector, text="Update Vault", fg_color="#2D8A2D", command=save).pack(pady=20)
        ctk.CTkButton(self.inspector, text="Close Panel", fg_color="transparent", command=self.inspector.grid_forget).pack()

    def show_add_record_panel(self):
        self.inspector.grid(row=0, column=2, sticky="nsew")
        for w in self.inspector.winfo_children(): w.destroy()
        ctk.CTkLabel(self.inspector, text="NEW SECURE RECORD", font=("Segoe UI", 18, "bold")).pack(pady=20)
        s_ent = ctk.CTkEntry(self.inspector, placeholder_text="Service (es. Amazon)", width=280); s_ent.pack(pady=10)
        u_ent = ctk.CTkEntry(self.inspector, placeholder_text="User/Email", width=280); u_ent.pack(pady=10)
        p_ent = ctk.CTkEntry(self.inspector, placeholder_text="Password", width=280); p_ent.pack(pady=10)
        def create():
            if s_ent.get():
                fname = "🔑 " + s_ent.get() + ".txt"
                raw_data = f"{u_ent.get()}|{p_ent.get()}"
                encrypted_data = self.encrypt_data(raw_data)
                with open(os.path.join(self.data_folder, self.current_folder, fname), "w") as f:
                    f.write(encrypted_data)
                self.refresh_records(); self.inspector.grid_forget(); self.play_click()
        ctk.CTkButton(self.inspector, text="Encrypt & Save", fg_color="#2D8A2D", command=create).pack(pady=20)
        ctk.CTkButton(self.inspector, text="Cancel", command=self.inspector.grid_forget).pack()

    def show_edit_folder_panel(self, folder_name):
        self.inspector.grid(row=0, column=2, sticky="nsew")
        for w in self.inspector.winfo_children(): w.destroy()
        ctk.CTkLabel(self.inspector, text="EDIT CATEGORY", font=("Segoe UI", 18, "bold")).pack(pady=20)
        icon_var = ctk.StringVar(value=folder_name[0] if folder_name[0] in self.icons_gallery else "📁")
        ctk.CTkOptionMenu(self.inspector, values=self.icons_gallery, variable=icon_var).pack(pady=5)
        ent = ctk.CTkEntry(self.inspector, width=280)
        pure = folder_name[2:] if " " in folder_name[:3] else folder_name
        ent.insert(0, pure); ent.pack(pady=10)
        def save():
            self.play_click()
            os.rename(os.path.join(self.data_folder, folder_name), os.path.join(self.data_folder, f"{icon_var.get()} {ent.get()}"))
            self.refresh_folders(); self.inspector.grid_forget()
        ctk.CTkButton(self.inspector, text="Save Changes", fg_color="#2D8A2D", command=save).pack(pady=20)

    def show_new_cat_panel(self):
        self.inspector.grid(row=0, column=2, sticky="nsew")
        for w in self.inspector.winfo_children(): w.destroy()
        ctk.CTkLabel(self.inspector, text="NEW CATEGORY", font=("Segoe UI", 18, "bold")).pack(pady=20)
        ent = ctk.CTkEntry(self.inspector, placeholder_text="Category Name", width=280); ent.pack(pady=10)
        def save():
            if ent.get():
                os.makedirs(os.path.join(self.data_folder, "📁 " + ent.get()))
                self.refresh_folders(); self.inspector.grid_forget(); self.play_click()
        ctk.CTkButton(self.inspector, text="Create Category", fg_color="#2D8A2D", command=save).pack(pady=20)

    def delete_item(self, name, mode):
        self.play_click()
        path = os.path.join(self.data_folder, name if mode=="folder" else os.path.join(self.current_folder, name))
        if mode == "folder": shutil.rmtree(path); self.current_folder = None
        else: os.remove(path)
        self.refresh_folders(); self.refresh_records(); self.inspector.grid_forget()

    def filter_results(self, *args):
        q = self.search_var.get().lower()
        for b in self.all_record_buttons: b.pack(padx=10, pady=2, fill="x") if q in b.cget("text").lower() else b.pack_forget()

if __name__ == "__main__":
    app = LogicVaultPRO(); app.mainloop()
