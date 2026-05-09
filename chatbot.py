import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import requests
import threading
import os
import time

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_PROMPT = """
You are an expert AI coding assistant.
You help users with: Websites, Python, Tkinter, Games, APIs, Debugging, etc.
Give complete working code in markdown blocks. Understand Urdu/Roman Urdu.
"""

class ModernCodeBot:
    def __init__(self, root):
        self.root = root
        self.root.title(" CodeBot ")
        self.root.geometry("1200x800")
        self.root.configure(bg="#0b0f14")

        # COLORS
        self.BG = "#0b0f14"
        self.SIDEBAR = "#11161d"
        self.CARD = "#161b22"
        self.INPUT = "#1d2430"
        self.GREEN = "#00d084"
        self.BLUE = "#5da9ff"
        self.TEXT = "#ecf2ff"
        self.GRAY = "#93a4b8"
        self.RED = "#ff6b6b"
        self.CODE = "#0d1117"

        self.api_key = "you API-key" 
        
        self.chat_history = []
        self.models = {
            "Llama 3.3 70B": "llama-3.3-70b-versatile",
            "Llama 3 70B": "llama3-70b-8192",
            "Mixtral 8x7B": "mixtral-8x7b-32768"
        }
        self.typing = False

        self.build_ui()
        self.welcome_message()

    def build_ui(self):
        
        sidebar = tk.Frame(self.root, bg=self.SIDEBAR, width=260)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text=" CodeBot Pro", font=("Segoe UI", 20, "bold"), bg=self.SIDEBAR, fg=self.GREEN).pack(pady=(25, 5))
        
        # API INFO (Now hidden or simplified since key is fixed)
        api_frame = tk.Frame(sidebar, bg=self.SIDEBAR)
        api_frame.pack(fill="x", padx=15, pady=20)

        tk.Label(api_frame, text="API Status: ACTIVE ", font=("Segoe UI", 10, "bold"), bg=self.SIDEBAR, fg=self.GREEN).pack(anchor="w", pady=(0, 5))

        # MODEL SELECTION
        tk.Label(api_frame, text="Select Model", font=("Segoe UI", 10, "bold"), bg=self.SIDEBAR, fg=self.TEXT).pack(anchor="w", pady=(15, 5))
        self.model_var = tk.StringVar(value=list(self.models.keys())[0])
        ttk.Combobox(api_frame, textvariable=self.model_var, values=list(self.models.keys()), state="readonly").pack(fill="x")

        tk.Button(api_frame, text="Clear Chat", bg="#232b36", fg=self.TEXT, command=self.clear_chat, relief="flat", cursor="hand2").pack(fill="x", pady=20)

        # MAIN CONTENT AREA
        self.main_container = tk.Frame(self.root, bg=self.BG)
        self.main_container.pack(side="right", fill="both", expand=True)

        # TOP HEADER
        topbar = tk.Frame(self.main_container, bg=self.CARD, height=60)
        topbar.pack(side="top", fill="x")
        tk.Label(topbar, text="AI Coding Assistant", font=("Segoe UI", 14, "bold"), bg=self.CARD, fg=self.TEXT).pack(side="left", padx=20, pady=15)

        # --- INPUT AREA (Fixed at bottom) ---
        input_frame = tk.Frame(self.main_container, bg=self.BG)
        input_frame.pack(side="bottom", fill="x", padx=20, pady=20)

        self.input_box = tk.Text(input_frame, height=3, font=("Segoe UI", 11), bg=self.INPUT, fg=self.TEXT, insertbackground=self.GREEN, relief="flat", padx=10, pady=10)
        self.input_box.pack(side="left", fill="x", expand=True)
        self.input_box.bind("<Return>", self.handle_enter)

        self.send_btn = tk.Button(input_frame, text="Send ➤", font=("Segoe UI", 12, "bold"), bg=self.GREEN, fg="black", command=self.send_message, relief="flat", cursor="hand2", padx=20)
        self.send_btn.pack(side="right", padx=(10, 0), fill="y")

        
        chat_frame = tk.Frame(self.main_container, bg=self.BG)
        chat_frame.pack(side="top", fill="both", expand=True, padx=20, pady=10)

        self.chat = scrolledtext.ScrolledText(chat_frame, font=("Consolas", 11), bg=self.CARD, fg=self.TEXT, relief="flat", padx=15, pady=15, state="disabled", wrap="word")
        self.chat.pack(fill="both", expand=True)

        # TAG CONFIGURE
        self.chat.tag_configure("user", foreground=self.GREEN, font=("Segoe UI", 11, "bold"))
        self.chat.tag_configure("bot", foreground=self.BLUE, font=("Segoe UI", 11, "bold"))
        self.chat.tag_configure("text", foreground=self.TEXT)
        self.chat.tag_configure("sys", foreground=self.GRAY, font=("Segoe UI", 9, "italic"))

    def welcome_message(self):
        self.add_text("⚡ CodeBot Pro Ready\n", "bot")
        self.add_text("API Key is pre-loaded. Just type your question!\n\n", "sys")

    def add_text(self, text, tag=None):
        self.chat.config(state="normal")
        self.chat.insert("end", text, tag)
        self.chat.config(state="disabled")
        self.chat.see("end")

    def handle_enter(self, event):
        if not event.state & 0x1:
            self.send_message()
            return "break"

    def clear_chat(self):
        self.chat_history = []
        self.chat.config(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.config(state="disabled")
        self.welcome_message()

    def send_message(self):
        query = self.input_box.get("1.0", "end-1c").strip()
        if not query: return

        self.input_box.delete("1.0", "end")
        self.add_text(f"👤 YOU\n", "user")
        self.add_text(f"{query}\n\n", "text")
        
        self.chat_history.append({"role": "user", "content": query})
        self.send_btn.config(state="disabled")
        
        self.add_text("🤖 BOT\n", "bot")
        self.typing = True
        threading.Thread(target=self.call_api, daemon=True).start()

    def call_api(self):
        try:
            model_id = self.models[self.model_var.get()]
            resp = requests.post(
                GROQ_API_URL,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": model_id,
                    "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + self.chat_history,
                    "temperature": 0.5
                },
                timeout=30
            )
            data = resp.json()
            reply = data["choices"][0]["message"]["content"]
            self.chat_history.append({"role": "assistant", "content": reply})
            self.root.after(0, lambda: self.show_reply(reply))
        except Exception as e:
            self.root.after(0, lambda: self.add_text(f"Error: {str(e)}\n", "sys"))
            self.root.after(0, lambda: self.send_btn.config(state="normal"))

    def show_reply(self, reply):
        self.typing = False
        self.add_text(f"{reply}\n\n", "text")
        self.send_btn.config(state="normal")

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernCodeBot(root)
    root.mainloop()