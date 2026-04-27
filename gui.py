import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from parser import LogAnalyzer

try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

class LogAnalyzerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Log File Analyzer")
        self.root.geometry("800x600")
        self.analyzer = LogAnalyzer()
        
        self.setup_ui()
        
    def setup_ui(self):
        top_frame = tk.Frame(self.root)
        top_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(top_frame, text="Load Log File", command=self.load_file).pack(side=tk.LEFT, padx=5)
        
        tk.Label(top_frame, text="Filter by Level:").pack(side=tk.LEFT, padx=5)
        self.level_var = tk.StringVar(value="ALL")
        levels = ["ALL", "INFO", "WARNING", "ERROR", "DEBUG", "UNKNOWN"]
        tk.OptionMenu(top_frame, self.level_var, *levels, command=self.apply_filter).pack(side=tk.LEFT, padx=5)
        
        tk.Label(top_frame, text="Keyword:").pack(side=tk.LEFT, padx=5)
        self.keyword_var = tk.StringVar()
        tk.Entry(top_frame, textvariable=self.keyword_var).pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="Search", command=self.apply_filter).pack(side=tk.LEFT, padx=5)
        
        tk.Button(top_frame, text="Show Stats Chart", command=self.show_chart).pack(side=tk.RIGHT, padx=5)
        
        center_frame = tk.Frame(self.root)
        center_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        cols = ("Timestamp", "Level", "Message")
        self.tree = ttk.Treeview(center_frame, columns=cols, show='headings')
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor=tk.W, width=150 if col != "Message" else 400)
            
        scrollbar = ttk.Scrollbar(center_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.summary_text = tk.Text(bottom_frame, height=5, state=tk.DISABLED)
        self.summary_text.pack(fill=tk.X)
        
    def load_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Log Files", "*.log"), ("All Files", "*.*")])
        if filepath:
            success = self.analyzer.load_logs(filepath)
            if success:
                self.update_summary()
                self.apply_filter()
            else:
                messagebox.showerror("Error", f"Failed to open {filepath}")
                
    def apply_filter(self, *args):
        level = self.level_var.get()
        keyword = self.keyword_var.get()
        filtered = self.analyzer.filter_logs(keyword=keyword, level=level)
        self.display_logs(filtered)
        
    def display_logs(self, logs):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        for log in logs:
            ts = log.timestamp.strftime('%Y-%m-%d %H:%M:%S') if log.timestamp else "N/A"
            self.tree.insert("", tk.END, values=(ts, log.level, log.message if not log.malformed else log.raw))
            
    def update_summary(self):
        summary = self.analyzer.generate_summary()
        self.summary_text.config(state=tk.NORMAL)
        self.summary_text.delete(1.0, tk.END)
        self.summary_text.insert(tk.END, f"Total Entries: {summary['total_entries']} | Malformed: {summary['malformed_entries']}\n")
        self.summary_text.insert(tk.END, f"Time Range: {summary['first_log']} to {summary['last_log']}\n")
        self.summary_text.insert(tk.END, f"Levels: {summary['level_counts']}\n")
        if summary['frequent_errors']:
            self.summary_text.insert(tk.END, f"Top Errors: {summary['frequent_errors']}\n")
        self.summary_text.config(state=tk.DISABLED)

    def show_chart(self):
        if not HAS_MATPLOTLIB:
            messagebox.showwarning("Missing Dependency", "Matplotlib is not installed.")
            return
            
        stats = self.analyzer.get_stats()
        if not stats:
            messagebox.showinfo("No Data", "No valid logs to plot.")
            return
            
        chart_window = tk.Toplevel(self.root)
        chart_window.title("Log Level Frequency")
        
        labels = list(stats.keys())
        values = list(stats.values())
        
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar(labels, values, color=['#4CAF50', '#FF9800', '#F44336', '#2196F3', '#9E9E9E'])
        ax.set_title('Log Level Frequency')
        ax.set_xlabel('Log Level')
        ax.set_ylabel('Count')
        
        canvas = FigureCanvasTkAgg(fig, master=chart_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
