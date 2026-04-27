import re
import json
from dataclasses import asdict
from datetime import datetime
from collections import Counter
from models import LogEntry

try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

class LogAnalyzer:
    def __init__(self):
        self.logs = []
        self.pattern = re.compile(
            r'^\[?(?P<timestamp>\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2})\]?\s*\[?(?P<level>INFO|WARNING|ERROR|DEBUG|CRITICAL)\]?[:\-]?\s*(?P<message>.*)', 
            re.IGNORECASE
        )

    def load_logs(self, filepath: str):
        self.logs = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    match = self.pattern.match(line)
                    if match:
                        ts_str = match.group('timestamp')
                        try:
                            timestamp = datetime.strptime(ts_str, '%Y-%m-%d %H:%M:%S')
                            malformed = False
                        except ValueError:
                            timestamp = None
                            malformed = True
                            
                        self.logs.append(LogEntry(
                            timestamp=timestamp,
                            level=match.group('level').upper(),
                            message=match.group('message').strip(),
                            raw=line,
                            malformed=malformed
                        ))
                    else:
                        self.logs.append(LogEntry(
                            timestamp=None,
                            level="UNKNOWN",
                            message="",
                            raw=line,
                            malformed=True
                        ))
            return True
        except FileNotFoundError:
            return False

    def get_stats(self):
        levels = Counter([log.level for log in self.logs if not log.malformed])
        return dict(levels)

    def export_json(self, output_path: str):
        export_data = []
        for log in self.logs:
            d = asdict(log)
            if d['timestamp']:
                d['timestamp'] = d['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
            export_data.append(d)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=4)

    def filter_logs(self, keyword=None, level=None, start_date=None, end_date=None):
        filtered = self.logs
        if level and level != "ALL":
            filtered = [log for log in filtered if log.level == level.upper()]
        if keyword:
            filtered = [log for log in filtered if keyword.lower() in log.message.lower() or keyword.lower() in log.raw.lower()]
        return filtered

    def generate_summary(self):
        valid_logs = [log for log in self.logs if not log.malformed and log.timestamp]
        total = len(self.logs)
        malformed = len([log for log in self.logs if log.malformed])
        
        if valid_logs:
            valid_logs.sort(key=lambda x: x.timestamp)
            first_log = valid_logs[0].timestamp.strftime('%Y-%m-%d %H:%M:%S')
            last_log = valid_logs[-1].timestamp.strftime('%Y-%m-%d %H:%M:%S')
        else:
            first_log = "N/A"
            last_log = "N/A"
            
        errors = [log.message for log in self.logs if log.level == "ERROR"]
        error_counts = Counter(errors).most_common(5)
        
        summary = {
            "total_entries": total,
            "malformed_entries": malformed,
            "first_log": first_log,
            "last_log": last_log,
            "level_counts": self.get_stats(),
            "frequent_errors": error_counts
        }
        return summary
        
    def plot_level_frequency(self):
        if not HAS_MATPLOTLIB:
            print("Matplotlib not installed. Cannot visualize.")
            return

        stats = self.get_stats()
        if not stats:
            print("No valid logs to plot.")
            return
            
        labels = list(stats.keys())
        values = list(stats.values())
        
        plt.figure(figsize=(8, 5))
        plt.bar(labels, values, color=['#4CAF50', '#FF9800', '#F44336', '#2196F3', '#9E9E9E'])
        plt.title('Log Level Frequency')
        plt.xlabel('Log Level')
        plt.ylabel('Count')
        plt.show()
