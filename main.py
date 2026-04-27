import argparse
import tkinter as tk
from parser import LogAnalyzer
from gui import LogAnalyzerGUI

def main():
    parser = argparse.ArgumentParser(description="Log File Analyzer (CLI & GUI)")
    parser.add_argument('file', nargs='?', help="Path to log file to analyze (if omitted, launches GUI)")
    parser.add_argument('--export', dest='export_json', help="Export stats and logs to JSON file")
    parser.add_argument('--plot', action='store_true', help="Show matplotlib chart of logs")
    parser.add_argument('--gui', action='store_true', help="Force GUI mode even if file is specified")
    
    args = parser.parse_args()
    
    if args.gui or not args.file:
        root = tk.Tk()
        app = LogAnalyzerGUI(root)
        if args.file:
             if app.analyzer.load_logs(args.file):
                 app.update_summary()
                 app.apply_filter()
        root.mainloop()
    else:
        analyzer = LogAnalyzer()
        if not analyzer.load_logs(args.file):
            print(f"Error: Could not load {args.file}")
            return
            
        print("=== Log Analysis Summary ===")
        summary = analyzer.generate_summary()
        for k, v in summary.items():
            print(f"{k.replace('_', ' ').capitalize()}: {v}")
            
        if args.export_json:
            analyzer.export_json(args.export_json)
            print(f"\nData exported to {args.export_json}")
            
        if args.plot:
            analyzer.plot_level_frequency()

if __name__ == "__main__":
    main()
