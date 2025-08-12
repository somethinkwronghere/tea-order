# Advanced configuration management system
import os
import json
import yaml
from typing import Dict, Any, Optional, Union, List
from dataclasses import dataclass, field
from enum import Enum
import logging
from pathlib import Path

class Environment(Enum):
    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"

class ConfigFormat(Enum):
    JSON = "json"
    YAML = "yaml"
    ENV = "env"

@dataclass
class NetworkConfig:
    """Network configuration"""
    server_ip: str = "localhost"
    server_port: int = 12345
    client_timeout: int = 10
    max_retries: int = 3
    reconnect_delay: int = 5
    connection_pool_size: int = 5
    heartbeat_interval: int = 30

@dataclass
class SecurityConfig:
    """Security configuration"""
    password_hash_algorithm: str = "pbkdf2_hmac"
    password_iterations: int = 100000
    session_timeout: int = 3600
    max_login_attempts: int = 5
    rate_limit_window: int = 300
    encryption_enabled: bool = True
    ssl_enabled: bool = False
    ssl_cert_path: Optional[str] = None
    ssl_key_path: Optional[str] = None

@dataclass
class UIConfig:
    """UI configuration"""
    theme: str = "modern"
    window_width: int = 1200
    window_height: int = 800
    fullscreen: bool = False
    refresh_rate_ms: int = 1000
    animation_enabled: bool = True
    font_family: str = "Segoe UI"
    font_size: int = 10

@dataclass
class DatabaseConfig:
    """Database configuration"""
    type: str = "json"  # json, sqlite, postgresql
    host: Optional[str] = None
    port: Optional[int] = None
    database: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    connection_pool_size: int = 10
    timeout: int = 30

@dataclass
class LoggingConfig:
    """Logging configuration"""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file_path: Optional[str] = "app.log"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    backup_count: int = 5
    console_output: bool = True

@dataclass
class FileConfig:
    """File paths configuration"""
    data_directory: str = "./data"
    config_directory: str = "./config"
    log_directory: str = "./logs"
    temp_directory: str = "./temp"
    backup_directory: str = "./backups"
    
    # Specific files
    prices_file: str = "prices.json"
    stock_file: str = "stock.json"
    menu_file: str = "menu.json"
    users_file: str = "users.json"
    orders_file: str = "orders.jsonl"

@dataclass
class ApplicationConfig:
    """Main application configuration"""
    environment: Environment = Environment.DEVELOPMENT
    debug: bool = False
    version: str = "2.0.0"
    
    # Sub-configurations
    network: NetworkConfig = field(default_factory=NetworkConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    files: FileConfig = field(default_factory=FileConfig)
    
    # Custom settings
    custom: Dict[str, Any] = field(default_factory=dict)

class ConfigManager:
    """Advanced configuration manager"""
    
    def __init__(self, config_dir: str = "./config", environment: Environment = None):
        self.config_dir = Path(config_dir)
        self.environment = environment or self._detect_environment()
        self.config: Optional[ApplicationConfig] = None
        self.watchers: List[callable] = []
        
        # Ensure config directory exists
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Load configuration
        self.load_config()
    
    def _detect_environment(self) -> Environment:
        """Auto-detect environment from environment variables"""
        env_name = os.getenv('APP_ENV', 'development').lower()
        try:
            return Environment(env_name)
        except ValueError:
            return Environment.DEVELOPMENT
    
    def load_config(self) -> ApplicationConfig:
        """Load configuration from multiple sources"""
        # Start with default config
        self.config = ApplicationConfig()
        self.config.environment = self.environment
        
        # Load base configuration
        self._load_base_config()
        
        # Load environment-specific configuration
        self._load_environment_config()
        
        # Load local overrides
        self._load_local_config()
        
        # Load from environment variables
        self._load_from_environment()
        
        # Validate configuration
        self._validate_config()
        
        # Notify watchers
        self._notify_watchers()
        
        return self.config
    
    def _load_base_config(self):
        """Load base configuration file"""
        base_config_path = self.config_dir / "config.yaml"
        if base_config_path.exists():
            self._merge_config_file(base_config_path)
    
    def _load_environment_config(self):
        """Load environment-specific configuration"""
        env_config_path = self.config_dir / f"config.{self.environment.value}.yaml"
        if env_config_path.exists():
            self._merge_config_file(env_config_path)
    
    def _load_local_config(self):
        """Load local configuration overrides"""
        local_config_path = self.config_dir / "config.local.yaml"
        if local_config_path.exists():
            self._merge_config_file(local_config_path)
    
    def _merge_config_file(self, config_path: Path):
        """Merge configuration from file"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                if config_path.suffix.lower() == '.yaml':
                    data = yaml.safe_load(f)
                else:
                    data = json.load(f)
            
            self._merge_config_data(data)
        
        except Exception as e:
            logging.warning(f"Failed to load config file {config_path}: {e}")
    
    def _merge_config_data(self, data: Dict[str, Any]):
        """Merge configuration data into current config"""
        if not data:
            return
        
        # Update network config
        if 'network' in data:
            self._update_dataclass(self.config.network, data['network'])
        
        # Update security config
        if 'security' in data:
            self._update_dataclass(self.config.security, data['security'])
        
        # Update UI config
        if 'ui' in data:
            self._update_dataclass(self.config.ui, data['ui'])
        
        # Update database config
        if 'database' in data:
            self._update_dataclass(self.config.database, data['database'])
        
        # Update logging config
        if 'logging' in data:
            self._update_dataclass(self.config.logging, data['logging'])
        
        # Update file config
        if 'files' in data:
            self._update_dataclass(self.config.files, data['files'])
        
        # Update main config
        main_fields = ['environment', 'debug', 'version']
        for field in main_fields:
            if field in data:
                setattr(self.config, field, data[field])
        
        # Update custom settings
        if 'custom' in data:
            self.config.custom.update(data['custom'])
    
    def _update_dataclass(self, target_obj: Any, source_data: Dict[str, Any]):
        """Update dataclass object with dictionary data"""
        for key, value in source_data.items():
            if hasattr(target_obj, key):
                setattr(target_obj, key, value)
    
    def _load_from_environment(self):
        """Load configuration from environment variables"""
        env_mappings = {
            'APP_DEBUG': ('debug', bool),
            'APP_VERSION': ('version', str),
            
            # Network
            'SERVER_IP': ('network.server_ip', str),
            'SERVER_PORT': ('network.server_port', int),
            'CLIENT_TIMEOUT': ('network.client_timeout', int),
            
            # Security
            'SESSION_TIMEOUT': ('security.session_timeout', int),
            'MAX_LOGIN_ATTEMPTS': ('security.max_login_attempts', int),
            'ENCRYPTION_ENABLED': ('security.encryption_enabled', bool),
            
            # UI
            'WINDOW_WIDTH': ('ui.window_width', int),
            'WINDOW_HEIGHT': ('ui.window_height', int),
            'FULLSCREEN': ('ui.fullscreen', bool),
            
            # Database
            'DB_TYPE': ('database.type', str),
            'DB_HOST': ('database.host', str),
            'DB_PORT': ('database.port', int),
            'DB_NAME': ('database.database', str),
            'DB_USER': ('database.username', str),
            'DB_PASSWORD': ('database.password', str),
            
            # Logging
            'LOG_LEVEL': ('logging.level', str),
            'LOG_FILE': ('logging.file_path', str),
        }
        
        for env_var, (config_path, value_type) in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                try:
                    # Convert value to appropriate type
                    if value_type == bool:
                        converted_value = env_value.lower() in ('true', '1', 'yes', 'on')
                    elif value_type == int:
                        converted_value = int(env_value)
                    else:
                        converted_value = env_value
                    
                    # Set nested attribute
                    self._set_nested_attribute(self.config, config_path, converted_value)
                
                except (ValueError, TypeError) as e:
                    logging.warning(f"Invalid environment variable {env_var}={env_value}: {e}")
    
    def _set_nested_attribute(self, obj: Any, path: str, value: Any):
        """Set nested attribute using dot notation"""
        parts = path.split('.')
        for part in parts[:-1]:
            obj = getattr(obj, part)
        setattr(obj, parts[-1], value)
    
    def _validate_config(self):
        """Validate configuration values"""
        errors = []
        
        # Validate network config
        if not (1 <= self.config.network.server_port <= 65535):
            errors.append("Invalid server port")
        
        if self.config.network.client_timeout <= 0:
            errors.append("Client timeout must be positive")
        
        # Validate security config
        if self.config.security.session_timeout <= 0:
            errors.append("Session timeout must be positive")
        
        if self.config.security.max_login_attempts <= 0:
            errors.append("Max login attempts must be positive")
        
        # Validate UI config
        if self.config.ui.window_width <= 0 or self.config.ui.window_height <= 0:
            errors.append("Window dimensions must be positive")
        
        if self.config.ui.refresh_rate_ms <= 0:
            errors.append("Refresh rate must be positive")
        
        # Validate file paths
        try:
            Path(self.config.files.data_directory).mkdir(parents=True, exist_ok=True)
            Path(self.config.files.log_directory).mkdir(parents=True, exist_ok=True)
        except Exception as e:
            errors.append(f"Cannot create directories: {e}")
        
        if errors:
            raise ValueError(f"Configuration validation failed: {'; '.join(errors)}")
    
    def save_config(self, config_path: Optional[Path] = None):
        """Save current configuration to file"""
        if config_path is None:
            config_path = self.config_dir / f"config.{self.environment.value}.yaml"
        
        config_dict = self._config_to_dict()
        
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_dict, f, default_flow_style=False, indent=2)
        except Exception as e:
            logging.error(f"Failed to save config to {config_path}: {e}")
            raise
    
    def _config_to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary"""
        return {
            'environment': self.config.environment.value,
            'debug': self.config.debug,
            'version': self.config.version,
            'network': {
                'server_ip': self.config.network.server_ip,
                'server_port': self.config.network.server_port,
                'client_timeout': self.config.network.client_timeout,
                'max_retries': self.config.network.max_retries,
                'reconnect_delay': self.config.network.reconnect_delay,
                'connection_pool_size': self.config.network.connection_pool_size,
                'heartbeat_interval': self.config.network.heartbeat_interval,
            },
            'security': {
                'password_hash_algorithm': self.config.security.password_hash_algorithm,
                'password_iterations': self.config.security.password_iterations,
                'session_timeout': self.config.security.session_timeout,
                'max_login_attempts': self.config.security.max_login_attempts,
                'rate_limit_window': self.config.security.rate_limit_window,
                'encryption_enabled': self.config.security.encryption_enabled,
                'ssl_enabled': self.config.security.ssl_enabled,
            },
            'ui': {
                'theme': self.config.ui.theme,
                'window_width': self.config.ui.window_width,
                'window_height': self.config.ui.window_height,
                'fullscreen': self.config.ui.fullscreen,
                'refresh_rate_ms': self.config.ui.refresh_rate_ms,
                'animation_enabled': self.config.ui.animation_enabled,
                'font_family': self.config.ui.font_family,
                'font_size': self.config.ui.font_size,
            },
            'database': {
                'type': self.config.database.type,
                'host': self.config.database.host,
                'port': self.config.database.port,
                'database': self.config.database.database,
                'connection_pool_size': self.config.database.connection_pool_size,
                'timeout': self.config.database.timeout,
            },
            'logging': {
                'level': self.config.logging.level,
                'format': self.config.logging.format,
                'file_path': self.config.logging.file_path,
                'max_file_size': self.config.logging.max_file_size,
                'backup_count': self.config.logging.backup_count,
                'console_output': self.config.logging.console_output,
            },
            'files': {
                'data_directory': self.config.files.data_directory,
                'config_directory': self.config.files.config_directory,
                'log_directory': self.config.files.log_directory,
                'temp_directory': self.config.files.temp_directory,
                'backup_directory': self.config.files.backup_directory,
                'prices_file': self.config.files.prices_file,
                'stock_file': self.config.files.stock_file,
                'menu_file': self.config.files.menu_file,
                'users_file': self.config.files.users_file,
                'orders_file': self.config.files.orders_file,
            },
            'custom': self.config.custom,
        }
    
    def get_config(self) -> ApplicationConfig:
        """Get current configuration"""
        return self.config
    
    def update_config(self, updates: Dict[str, Any]):
        """Update configuration with new values"""
        self._merge_config_data(updates)
        self._validate_config()
        self._notify_watchers()
    
    def add_watcher(self, callback: callable):
        """Add configuration change watcher"""
        self.watchers.append(callback)
    
    def remove_watcher(self, callback: callable):
        """Remove configuration change watcher"""
        if callback in self.watchers:
            self.watchers.remove(callback)
    
    def _notify_watchers(self):
        """Notify all watchers of configuration changes"""
        for watcher in self.watchers:
            try:
                watcher(self.config)
            except Exception as e:
                logging.error(f"Config watcher error: {e}")

class ConfigurableApplication:
    """Base class for configurable applications"""
    
    def __init__(self, config_dir: str = "./config"):
        self.config_manager = ConfigManager(config_dir)
        self.config = self.config_manager.get_config()
        
        # Setup logging based on configuration
        self._setup_logging()
        
        # Watch for configuration changes
        self.config_manager.add_watcher(self._on_config_changed)
    
    def _setup_logging(self):
        """Setup logging based on configuration"""
        log_config = self.config.logging
        
        # Create log directory
        if log_config.file_path:
            log_path = Path(log_config.file_path)
            log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Configure logging
        handlers = []
        
        if log_config.console_output:
            handlers.append(logging.StreamHandler())
        
        if log_config.file_path:
            from logging.handlers import RotatingFileHandler
            handlers.append(RotatingFileHandler(
                log_config.file_path,
                maxBytes=log_config.max_file_size,
                backupCount=log_config.backup_count,
                encoding='utf-8'
            ))
        
        logging.basicConfig(
            level=getattr(logging, log_config.level.upper()),
            format=log_config.format,
            handlers=handlers,
            force=True
        )
        
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def _on_config_changed(self, new_config: ApplicationConfig):
        """Handle configuration changes"""
        self.config = new_config
        self._setup_logging()  # Reconfigure logging
        self.logger.info("Configuration updated")
    
    def reload_config(self):
        """Reload configuration from files"""
        self.config_manager.load_config()

# Usage example and default configuration files
def create_default_config_files():
    """Create default configuration files"""
    config_dir = Path("./config")
    config_dir.mkdir(exist_ok=True)
    
    # Base configuration
    base_config = {
        'version': '2.0.0',
        'debug': False,
        'network': {
            'server_ip': 'localhost',
            'server_port': 12345,
            'client_timeout': 10,
            'max_retries': 3,
            'reconnect_delay': 5,
        },
        'security': {
            'session_timeout': 3600,
            'max_login_attempts': 5,
            'encryption_enabled': True,
        },
        'ui': {
            'theme': 'modern',
            'window_width': 1200,
            'window_height': 800,
            'refresh_rate_ms': 1000,
        },
        'logging': {
            'level': 'INFO',
            'file_path': 'logs/app.log',
            'console_output': True,
        }
    }
    
    # Development configuration
    dev_config = {
        'debug': True,
        'logging': {
            'level': 'DEBUG',
        },
        'network': {
            'server_ip': '127.0.0.1',
        }
    }
    
    # Production configuration
    prod_config = {
        'debug': False,
        'logging': {
            'level': 'WARNING',
            'console_output': False,
        },
        'security': {
            'session_timeout': 1800,  # 30 minutes
            'encryption_enabled': True,
        }
    }
    
    # Save configuration files
    with open(config_dir / "config.yaml", 'w') as f:
        yaml.dump(base_config, f, default_flow_style=False, indent=2)
    
    with open(config_dir / "config.development.yaml", 'w') as f:
        yaml.dump(dev_config, f, default_flow_style=False, indent=2)
    
    with open(config_dir / "config.production.yaml", 'w') as f:
        yaml.dump(prod_config, f, default_flow_style=False, indent=2)

# Example usage
if __name__ == "__main__":
    # Create default config files
    create_default_config_files()
    
    # Create configurable application
    app = ConfigurableApplication()
    
    print(f"Environment: {app.config.environment.value}")
    print(f"Server IP: {app.config.network.server_ip}")
    print(f"Debug mode: {app.config.debug}")
    
    # Update configuration
    app.config_manager.update_config({
        'network': {'server_port': 8080},
        'custom': {'feature_flags': {'new_ui': True}}
    })
    
    print(f"Updated server port: {app.config.network.server_port}")
    print(f"Custom settings: {app.config.custom}")