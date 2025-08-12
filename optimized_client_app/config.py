# Optimized Configuration Management
import os
import json
import yaml
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

class Environment(Enum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"

@dataclass
class NetworkConfig:
    server_ip: str = "192.168.1.107"
    server_port: int = 12345
    client_timeout: int = 10
    max_retries: int = 3
    reconnect_delay: int = 5
    connection_pool_size: int = 5
    heartbeat_interval: int = 30

@dataclass
class SecurityConfig:
    password_hash_algorithm: str = "pbkdf2_hmac"
    password_iterations: int = 100000
    session_timeout: int = 3600
    max_login_attempts: int = 5
    rate_limit_window: int = 300
    encryption_enabled: bool = True

@dataclass
class UIConfig:
    theme: str = "modern"
    window_width: int = 1200
    window_height: int = 800
    fullscreen: bool = False
    refresh_rate_ms: int = 500  # Faster refresh for better responsiveness
    animation_enabled: bool = True
    font_family: str = "Segoe UI"
    font_size: int = 10
    # Performance optimizations
    lazy_loading: bool = True
    virtual_scrolling: bool = True
    batch_updates: bool = True

@dataclass
class FileConfig:
    data_directory: str = "C:\\CaySiparis"
    prices_file: str = "prices.json"
    user_config_file: str = "user_config.json"
    order_log_file: str = "siparisler_client.jsonl"
    frequent_orders_file: str = "frequent_orders.json"

@dataclass
class ApplicationConfig:
    environment: Environment = Environment.DEVELOPMENT
    debug: bool = False
    version: str = "2.0.0"
    
    network: NetworkConfig = field(default_factory=NetworkConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    files: FileConfig = field(default_factory=FileConfig)
    
    custom: Dict[str, Any] = field(default_factory=dict)

class ConfigManager:
    def __init__(self, config_dir: str = "./config"):
        self.config_dir = Path(config_dir)
        self.config = ApplicationConfig()
        self.watchers = []
        
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.load_config()
    
    def load_config(self) -> ApplicationConfig:
        """Load configuration from files and environment"""
        # Load from YAML if exists
        config_file = self.config_dir / "config.yaml"
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f) or {}
                self._merge_config_data(data)
            except Exception as e:
                print(f"Failed to load config: {e}")
        
        # Load from environment variables
        self._load_from_environment()
        
        return self.config
    
    def _merge_config_data(self, data: Dict[str, Any]):
        """Merge configuration data"""
        if 'network' in data:
            self._update_dataclass(self.config.network, data['network'])
        if 'security' in data:
            self._update_dataclass(self.config.security, data['security'])
        if 'ui' in data:
            self._update_dataclass(self.config.ui, data['ui'])
        if 'files' in data:
            self._update_dataclass(self.config.files, data['files'])
    
    def _update_dataclass(self, target_obj: Any, source_data: Dict[str, Any]):
        """Update dataclass with dictionary data"""
        for key, value in source_data.items():
            if hasattr(target_obj, key):
                setattr(target_obj, key, value)
    
    def _load_from_environment(self):
        """Load from environment variables"""
        env_mappings = {
            'SERVER_IP': ('network.server_ip', str),
            'SERVER_PORT': ('network.server_port', int),
            'WINDOW_WIDTH': ('ui.window_width', int),
            'WINDOW_HEIGHT': ('ui.window_height', int),
            'DEBUG': ('debug', bool),
        }
        
        for env_var, (config_path, value_type) in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                try:
                    if value_type == bool:
                        converted_value = env_value.lower() in ('true', '1', 'yes')
                    elif value_type == int:
                        converted_value = int(env_value)
                    else:
                        converted_value = env_value
                    
                    self._set_nested_attribute(self.config, config_path, converted_value)
                except (ValueError, TypeError):
                    pass
    
    def _set_nested_attribute(self, obj: Any, path: str, value: Any):
        """Set nested attribute using dot notation"""
        parts = path.split('.')
        for part in parts[:-1]:
            obj = getattr(obj, part)
        setattr(obj, parts[-1], value)
    
    def get_config(self) -> ApplicationConfig:
        return self.config
    
    def save_config(self):
        """Save current configuration"""
        config_file = self.config_dir / "config.yaml"
        config_dict = {
            'network': {
                'server_ip': self.config.network.server_ip,
                'server_port': self.config.network.server_port,
                'client_timeout': self.config.network.client_timeout,
            },
            'ui': {
                'window_width': self.config.ui.window_width,
                'window_height': self.config.ui.window_height,
                'theme': self.config.ui.theme,
            },
            'debug': self.config.debug,
        }
        
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                yaml.dump(config_dict, f, default_flow_style=False, indent=2)
        except Exception as e:
            print(f"Failed to save config: {e}")

# Global config manager instance
config_manager = ConfigManager()
config = config_manager.get_config()