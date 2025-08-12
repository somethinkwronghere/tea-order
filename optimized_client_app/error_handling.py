# Advanced Error Handling System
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
    def __init__(self):
        self.setup_logging()
        self.error_counts = {}
    
    def setup_logging(self):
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
        error_key = f"{type(error).__name__}:{context}"
        self.error_counts[error_key] = self.error_counts.get(error_key, 0) + 1
        
        if isinstance(error, CustomError):
            return self._handle_custom_error(error, context, show_user)
        else:
            return self._handle_generic_error(error, context, show_user)
    
    def _handle_custom_error(self, error: CustomError, context: str, show_user: bool) -> bool:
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
        
        if error.recovery_action:
            try:
                error.recovery_action()
                return True
            except Exception as recovery_error:
                self.logger.error(f"Recovery failed: {recovery_error}")
        
        return False
    
    def _handle_generic_error(self, error: Exception, context: str, show_user: bool) -> bool:
        import socket
        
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
        
        log_message = f"[{category.value}] {context}: {type(error).__name__}: {str(error)}"
        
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

# Global error handler
error_handler = ErrorHandler()

def handle_errors(context: str = "", show_user: bool = True, reraise: bool = False):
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