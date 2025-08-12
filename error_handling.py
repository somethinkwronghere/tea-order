# Comprehensive error handling system
import logging
import traceback
from enum import Enum
from typing import Optional, Callable, Any
from functools import wraps
import tkinter as tk
from tkinter import messagebox

class ErrorSeverity(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class ErrorCategory(Enum):
    NETWORK = "NETWORK"
    FILE_IO = "FILE_IO"
    GUI = "GUI"
    DATA_VALIDATION = "DATA_VALIDATION"
    BUSINESS_LOGIC = "BUSINESS_LOGIC"

class CustomError(Exception):
    """Base custom exception with categorization"""
    
    def __init__(self, message: str, category: ErrorCategory, severity: ErrorSeverity, 
                 user_message: Optional[str] = None, recovery_action: Optional[Callable] = None):
        super().__init__(message)
        self.category = category
        self.severity = severity
        self.user_message = user_message or message
        self.recovery_action = recovery_action

class NetworkError(CustomError):
    def __init__(self, message: str, severity: ErrorSeverity = ErrorSeverity.HIGH, **kwargs):
        super().__init__(message, ErrorCategory.NETWORK, severity, **kwargs)

class FileIOError(CustomError):
    def __init__(self, message: str, severity: ErrorSeverity = ErrorSeverity.MEDIUM, **kwargs):
        super().__init__(message, ErrorCategory.FILE_IO, severity, **kwargs)

class DataValidationError(CustomError):
    def __init__(self, message: str, severity: ErrorSeverity = ErrorSeverity.LOW, **kwargs):
        super().__init__(message, ErrorCategory.DATA_VALIDATION, severity, **kwargs)

class ErrorHandler:
    """Centralized error handling system"""
    
    def __init__(self):
        self.setup_logging()
        self.error_counts = {}
        self.recovery_strategies = {}
    
    def setup_logging(self):
        """Setup structured logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('app_errors.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def handle_error(self, error: Exception, context: str = "", show_user: bool = True) -> bool:
        """
        Centralized error handling
        Returns True if error was handled successfully
        """
        error_key = f"{type(error).__name__}:{context}"
        self.error_counts[error_key] = self.error_counts.get(error_key, 0) + 1
        
        if isinstance(error, CustomError):
            return self._handle_custom_error(error, context, show_user)
        else:
            return self._handle_generic_error(error, context, show_user)
    
    def _handle_custom_error(self, error: CustomError, context: str, show_user: bool) -> bool:
        """Handle custom categorized errors"""
        log_message = f"[{error.category.value}] {context}: {str(error)}"
        
        if error.severity == ErrorSeverity.CRITICAL:
            self.logger.critical(log_message, exc_info=True)
            if show_user:
                messagebox.showerror("Kritik Hata", error.user_message)
        elif error.severity == ErrorSeverity.HIGH:
            self.logger.error(log_message, exc_info=True)
            if show_user:
                messagebox.showerror("Hata", error.user_message)
        elif error.severity == ErrorSeverity.MEDIUM:
            self.logger.warning(log_message)
            if show_user:
                messagebox.showwarning("Uyarı", error.user_message)
        else:
            self.logger.info(log_message)
        
        # Try recovery action
        if error.recovery_action:
            try:
                error.recovery_action()
                return True
            except Exception as recovery_error:
                self.logger.error(f"Recovery failed: {recovery_error}")
        
        return False
    
    def _handle_generic_error(self, error: Exception, context: str, show_user: bool) -> bool:
        """Handle generic Python exceptions"""
        error_type = type(error).__name__
        
        # Categorize common exceptions
        if isinstance(error, (ConnectionError, socket.error, socket.timeout)):
            category = ErrorCategory.NETWORK
            severity = ErrorSeverity.HIGH
            user_msg = "Ağ bağlantısı sorunu. Lütfen bağlantınızı kontrol edin."
        elif isinstance(error, (FileNotFoundError, PermissionError, OSError)):
            category = ErrorCategory.FILE_IO
            severity = ErrorSeverity.MEDIUM
            user_msg = "Dosya işlemi hatası. Lütfen dosya izinlerini kontrol edin."
        elif isinstance(error, (ValueError, TypeError)):
            category = ErrorCategory.DATA_VALIDATION
            severity = ErrorSeverity.LOW
            user_msg = "Geçersiz veri girişi. Lütfen girdiğiniz bilgileri kontrol edin."
        else:
            category = ErrorCategory.BUSINESS_LOGIC
            severity = ErrorSeverity.MEDIUM
            user_msg = f"Beklenmeyen hata: {str(error)}"
        
        log_message = f"[{category.value}] {context}: {error_type}: {str(error)}"
        
        if severity == ErrorSeverity.CRITICAL:
            self.logger.critical(log_message, exc_info=True)
        elif severity == ErrorSeverity.HIGH:
            self.logger.error(log_message, exc_info=True)
        elif severity == ErrorSeverity.MEDIUM:
            self.logger.warning(log_message)
        else:
            self.logger.info(log_message)
        
        if show_user:
            if severity in [ErrorSeverity.CRITICAL, ErrorSeverity.HIGH]:
                messagebox.showerror("Hata", user_msg)
            elif severity == ErrorSeverity.MEDIUM:
                messagebox.showwarning("Uyarı", user_msg)
        
        return False

# Global error handler instance
error_handler = ErrorHandler()

def handle_errors(context: str = "", show_user: bool = True, reraise: bool = False):
    """Decorator for automatic error handling"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                handled = error_handler.handle_error(e, context or func.__name__, show_user)
                if reraise or not handled:
                    raise
                return None
        return wrapper
    return decorator

# Usage examples:
@handle_errors("Sipariş gönderme", show_user=True)
def send_order_safe(order, note, total_price, server_ip):
    """Safe order sending with error handling"""
    if not order.strip():
        raise DataValidationError(
            "Sipariş boş olamaz",
            user_message="Lütfen sipariş vermeden önce ürün ekleyin.",
            severity=ErrorSeverity.LOW
        )
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(5)
            sock.connect((server_ip, SERVER_PORT))
            message = f"{CLIENT_NAME}:{order}:{note}:{total_price}".encode()
            sock.send(message)
            return True
    except socket.timeout:
        raise NetworkError(
            "Sunucu bağlantı zaman aşımı",
            user_message="Sunucu yanıt vermiyor. Lütfen daha sonra tekrar deneyin.",
            severity=ErrorSeverity.HIGH
        )
    except ConnectionRefusedError:
        raise NetworkError(
            "Sunucu bağlantısı reddedildi",
            user_message="Sunucu kapalı veya erişilemez durumda.",
            severity=ErrorSeverity.HIGH
        )

@handle_errors("Dosya okuma", show_user=False)
def load_config_safe(file_path: str, default_value: Any = None):
    """Safe config loading with fallback"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        if default_value is not None:
            return default_value
        raise FileIOError(
            f"Konfigürasyon dosyası bulunamadı: {file_path}",
            user_message="Ayar dosyası eksik. Varsayılan ayarlar kullanılacak.",
            severity=ErrorSeverity.LOW
        )
    except json.JSONDecodeError as e:
        raise FileIOError(
            f"JSON parse hatası: {e}",
            user_message="Ayar dosyası bozuk. Varsayılan ayarlar kullanılacak.",
            severity=ErrorSeverity.MEDIUM
        )