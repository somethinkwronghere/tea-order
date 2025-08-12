# Security and Data Validation
import hashlib
import secrets
import hmac
import json
import re
import time
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass

@dataclass
class ValidationRule:
    field_name: str
    required: bool = True
    min_length: Optional[int] = None
    max_length: Optional[int] = None
    pattern: Optional[str] = None
    custom_validator: Optional[callable] = None
    error_message: Optional[str] = None

class SecurityManager:
    def __init__(self):
        self.failed_attempts: Dict[str, List[float]] = {}
        self.session_tokens: Dict[str, Dict[str, Any]] = {}
        self.rate_limits: Dict[str, List[float]] = {}
    
    def hash_password(self, password: str, salt: Optional[str] = None) -> tuple[str, str]:
        if salt is None:
            salt = secrets.token_hex(32)
        
        password_bytes = password.encode('utf-8')
        salt_bytes = salt.encode('utf-8')
        
        hashed = hashlib.pbkdf2_hmac('sha256', password_bytes, salt_bytes, 100000)
        return hashed.hex(), salt
    
    def verify_password(self, password: str, hashed_password: str, salt: str) -> bool:
        computed_hash, _ = self.hash_password(password, salt)
        return hmac.compare_digest(computed_hash, hashed_password)
    
    def check_rate_limit(self, identifier: str, max_attempts: int = 5, 
                        time_window: int = 300) -> bool:
        current_time = time.time()
        
        if identifier not in self.rate_limits:
            self.rate_limits[identifier] = []
        
        # Clean old attempts
        self.rate_limits[identifier] = [
            attempt_time for attempt_time in self.rate_limits[identifier]
            if current_time - attempt_time < time_window
        ]
        
        if len(self.rate_limits[identifier]) >= max_attempts:
            return False
        
        self.rate_limits[identifier].append(current_time)
        return True
    
    def sanitize_input(self, input_data: str, allow_html: bool = False) -> str:
        if not allow_html:
            input_data = re.sub(r'<[^>]+>', '', input_data)
        
        input_data = re.sub(r'[<>"\';\\]', '', input_data)
        
        if len(input_data) > 1000:
            input_data = input_data[:1000]
        
        return input_data.strip()

class DataValidator:
    def __init__(self):
        self.validation_rules: Dict[str, List[ValidationRule]] = {}
        self.custom_validators: Dict[str, callable] = {}
        self._register_builtin_validators()
    
    def _register_builtin_validators(self):
        self.custom_validators.update({
            'price': self._validate_price,
            'quantity': self._validate_quantity,
            'order_note': self._validate_order_note,
            'client_name': self._validate_client_name
        })
    
    def add_validation_rule(self, entity: str, rule: ValidationRule):
        if entity not in self.validation_rules:
            self.validation_rules[entity] = []
        self.validation_rules[entity].append(rule)
    
    def validate_entity(self, entity: str, data: Dict[str, Any]) -> Dict[str, List[str]]:
        errors: Dict[str, List[str]] = {}
        
        if entity not in self.validation_rules:
            return errors
        
        for rule in self.validation_rules[entity]:
            field_errors = self._validate_field(data, rule)
            if field_errors:
                if rule.field_name not in errors:
                    errors[rule.field_name] = []
                errors[rule.field_name].extend(field_errors)
        
        return errors
    
    def _validate_field(self, data: Dict[str, Any], rule: ValidationRule) -> List[str]:
        errors = []
        field_value = data.get(rule.field_name)
        
        if rule.required and (field_value is None or field_value == ""):
            errors.append(rule.error_message or f"{rule.field_name} is required")
            return errors
        
        if not rule.required and (field_value is None or field_value == ""):
            return errors
        
        str_value = str(field_value) if field_value is not None else ""
        
        if rule.min_length and len(str_value) < rule.min_length:
            errors.append(f"{rule.field_name} must be at least {rule.min_length} characters")
        
        if rule.max_length and len(str_value) > rule.max_length:
            errors.append(f"{rule.field_name} must not exceed {rule.max_length} characters")
        
        if rule.pattern and not re.match(rule.pattern, str_value):
            errors.append(rule.error_message or f"{rule.field_name} format is invalid")
        
        if rule.custom_validator:
            try:
                if not rule.custom_validator(field_value):
                    errors.append(rule.error_message or f"{rule.field_name} is invalid")
            except Exception as e:
                errors.append(f"Validation error for {rule.field_name}: {str(e)}")
        
        return errors
    
    def _validate_price(self, price: Union[str, float, int]) -> bool:
        try:
            price_float = float(price)
            return 0 <= price_float <= 10000
        except (ValueError, TypeError):
            return False
    
    def _validate_quantity(self, quantity: Union[str, int]) -> bool:
        try:
            qty_int = int(quantity)
            return 1 <= qty_int <= 100
        except (ValueError, TypeError):
            return False
    
    def _validate_order_note(self, note: str) -> bool:
        if not isinstance(note, str):
            return False
        
        if len(note) > 120:
            return False
        
        if note.count('\n') > 2:
            return False
        
        suspicious_patterns = [
            r'<script',
            r'javascript:',
            r'on\w+\s*=',
            r'eval\s*\(',
            r'exec\s*\('
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, note, re.IGNORECASE):
                return False
        
        return True
    
    def _validate_client_name(self, name: str) -> bool:
        if not isinstance(name, str):
            return False
        
        if not (2 <= len(name) <= 100):
            return False
        
        pattern = r'^[a-zA-Z0-9\s\-_()]+$'
        return bool(re.match(pattern, name))

# Global instances
security_manager = SecurityManager()
data_validator = DataValidator()