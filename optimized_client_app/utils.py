# Utility Functions
import os
import json
import time
from typing import Dict, Any, Optional, List
from datetime import datetime
import hashlib

def ensure_directory(directory_path: str) -> bool:
    """Ensure directory exists, create if not"""
    try:
        os.makedirs(directory_path, exist_ok=True)
        return True
    except Exception as e:
        print(f"Failed to create directory {directory_path}: {e}")
        return False

def safe_json_load(file_path: str, default_value: Any = None) -> Any:
    """Safely load JSON file with fallback"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return default_value
    except json.JSONDecodeError as e:
        print(f"JSON decode error in {file_path}: {e}")
        return default_value
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return default_value

def safe_json_save(file_path: str, data: Any) -> bool:
    """Safely save data to JSON file"""
    try:
        # Ensure directory exists
        directory = os.path.dirname(file_path)
        if directory:
            ensure_directory(directory)
        
        # Write to temporary file first
        temp_path = file_path + '.tmp'
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        # Atomic move
        os.replace(temp_path, file_path)
        return True
    
    except Exception as e:
        print(f"Error saving {file_path}: {e}")
        # Clean up temp file
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except:
            pass
        return False

def append_jsonl(file_path: str, data: Dict[str, Any]) -> bool:
    """Append data to JSON Lines file"""
    try:
        # Ensure directory exists
        directory = os.path.dirname(file_path)
        if directory:
            ensure_directory(directory)
        
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(data, ensure_ascii=False) + '\n')
        return True
    
    except Exception as e:
        print(f"Error appending to {file_path}: {e}")
        return False

def read_jsonl(file_path: str, max_lines: Optional[int] = None) -> List[Dict[str, Any]]:
    """Read JSON Lines file"""
    try:
        results = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if max_lines and i >= max_lines:
                    break
                
                line = line.strip()
                if line:
                    try:
                        data = json.loads(line)
                        results.append(data)
                    except json.JSONDecodeError:
                        continue
        
        return results
    
    except FileNotFoundError:
        return []
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return []

def get_file_hash(file_path: str) -> Optional[str]:
    """Get SHA256 hash of file"""
    try:
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    except Exception as e:
        print(f"Error hashing {file_path}: {e}")
        return None

def format_timestamp(timestamp: Optional[float] = None) -> str:
    """Format timestamp to readable string"""
    if timestamp is None:
        timestamp = time.time()
    
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M:%S")

def parse_timestamp(timestamp_str: str) -> Optional[float]:
    """Parse timestamp string to float"""
    try:
        dt = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
        return dt.timestamp()
    except Exception as e:
        print(f"Error parsing timestamp {timestamp_str}: {e}")
        return None

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file operations"""
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Limit length
    if len(filename) > 255:
        filename = filename[:255]
    
    return filename.strip()

def get_file_size(file_path: str) -> Optional[int]:
    """Get file size in bytes"""
    try:
        return os.path.getsize(file_path)
    except Exception:
        return None

def is_file_older_than(file_path: str, seconds: int) -> bool:
    """Check if file is older than specified seconds"""
    try:
        file_time = os.path.getmtime(file_path)
        current_time = time.time()
        return (current_time - file_time) > seconds
    except Exception:
        return True  # Assume old if can't check

def backup_file(file_path: str, backup_dir: str = None) -> Optional[str]:
    """Create backup of file"""
    try:
        if not os.path.exists(file_path):
            return None
        
        if backup_dir is None:
            backup_dir = os.path.dirname(file_path)
        
        ensure_directory(backup_dir)
        
        # Create backup filename with timestamp
        base_name = os.path.basename(file_path)
        name, ext = os.path.splitext(base_name)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{name}_backup_{timestamp}{ext}"
        backup_path = os.path.join(backup_dir, backup_name)
        
        # Copy file
        import shutil
        shutil.copy2(file_path, backup_path)
        
        return backup_path
    
    except Exception as e:
        print(f"Error backing up {file_path}: {e}")
        return None

def cleanup_old_files(directory: str, pattern: str = "*", max_age_days: int = 30) -> int:
    """Clean up old files in directory"""
    try:
        import glob
        
        files_pattern = os.path.join(directory, pattern)
        files = glob.glob(files_pattern)
        
        max_age_seconds = max_age_days * 24 * 60 * 60
        current_time = time.time()
        
        removed_count = 0
        for file_path in files:
            try:
                if os.path.isfile(file_path):
                    file_age = current_time - os.path.getmtime(file_path)
                    if file_age > max_age_seconds:
                        os.remove(file_path)
                        removed_count += 1
            except Exception as e:
                print(f"Error removing {file_path}: {e}")
        
        return removed_count
    
    except Exception as e:
        print(f"Error cleaning up {directory}: {e}")
        return 0

def validate_json_structure(data: Any, required_keys: List[str]) -> bool:
    """Validate JSON data structure"""
    if not isinstance(data, dict):
        return False
    
    for key in required_keys:
        if key not in data:
            return False
    
    return True

def merge_dicts(dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
    """Recursively merge two dictionaries"""
    result = dict1.copy()
    
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
    
    return result

def get_system_info() -> Dict[str, Any]:
    """Get basic system information"""
    import platform
    import psutil
    
    try:
        return {
            'platform': platform.platform(),
            'python_version': platform.python_version(),
            'cpu_count': psutil.cpu_count(),
            'memory_total': psutil.virtual_memory().total,
            'memory_available': psutil.virtual_memory().available,
            'disk_usage': psutil.disk_usage('/').percent if os.name != 'nt' else psutil.disk_usage('C:').percent,
            'timestamp': time.time()
        }
    except Exception as e:
        print(f"Error getting system info: {e}")
        return {
            'platform': platform.platform(),
            'python_version': platform.python_version(),
            'timestamp': time.time()
        }

class PerformanceTimer:
    """Simple performance timer context manager"""
    
    def __init__(self, name: str = "Operation"):
        self.name = name
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = time.perf_counter()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.perf_counter()
        duration = self.end_time - self.start_time
        print(f"{self.name} took {duration:.4f} seconds")
    
    def elapsed(self) -> float:
        if self.start_time is None:
            return 0.0
        
        end_time = self.end_time or time.perf_counter()
        return end_time - self.start_time

# Example usage functions
def example_usage():
    """Example usage of utility functions"""
    
    # File operations
    test_data = {"test": "data", "timestamp": time.time()}
    safe_json_save("test.json", test_data)
    loaded_data = safe_json_load("test.json", {})
    print(f"Loaded data: {loaded_data}")
    
    # JSONL operations
    append_jsonl("test.jsonl", {"event": "test", "time": time.time()})
    jsonl_data = read_jsonl("test.jsonl")
    print(f"JSONL data: {jsonl_data}")
    
    # Performance timing
    with PerformanceTimer("Test operation"):
        time.sleep(0.1)  # Simulate work
    
    # System info
    sys_info = get_system_info()
    print(f"System info: {sys_info}")

if __name__ == "__main__":
    example_usage()