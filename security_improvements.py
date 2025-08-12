# Comprehensive security and data validation improvements
import hashlib
import secrets
import hmac
import json
import re
import time
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class SecurityLevel(Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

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
    """Centralized security management"""
    
    def __init__(self, security_level: SecurityLevel = SecurityLevel.MEDIUM):
        self.security_level = security_level
        self.failed_attempts: Dict[str, List[float]] = {}
        self.session_tokens: Dict[str, Dict[str, Any]] = {}
        self.rate_limits: Dict[str, List[float]] = {}
        
        # Generate encryption key
        self.encryption_key = self._generate_encryption_key()
        self.cipher_suite = Fernet(self.encryption_key)
    
    def _generate_encryption_key(self) -> bytes:
        """Generate encryption key from password"""
        password = b"tea_order_system_2024"  # Should be from config
        salt = b"stable_salt_for_tea"  # Should be random and stored securely
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password))
        return key
    
    def hash_password(self, password: str, salt: Optional[str] = None) -> tuple[str, str]:
        """Securely hash password with salt"""
        if salt is None:
            salt = secrets.token_hex(32)
        
        # Use PBKDF2 for password hashing
        password_bytes = password.encode('utf-8')
        salt_bytes = salt.encode('utf-8')
        
        hashed = hashlib.pbkdf2_hmac('sha256', password_bytes, salt_bytes, 100000)
        return hashed.hex(), salt
    
    def verify_password(self, password: str, hashed_password: str, salt: str) -> bool:
        """Verify password against hash"""
        computed_hash, _ = self.hash_password(password, salt)
        return hmac.compare_digest(computed_hash, hashed_password)
    
    def check_rate_limit(self, identifier: str, max_attempts: int = 5, 
                        time_window: int = 300) -> bool:
        """Check if rate limit is exceeded"""
        current_time = time.time()
        
        if identifier not in self.rate_limits:
            self.rate_limits[identifier] = []
        
        # Clean old attempts
        self.rate_limits[identifier] = [
            attempt_time for attempt_time in self.rate_limits[identifier]
            if current_time - attempt_time < time_window
        ]
        
        # Check limit
        if len(self.rate_limits[identifier]) >= max_attempts:
            return False
        
        # Record attempt
        self.rate_limits[identifier].append(current_time)
        return True
    
    def generate_session_token(self, user_id: str, permissions: List[str] = None) -> str:
        """Generate secure session token"""
        token = secrets.token_urlsafe(32)
        
        self.session_tokens[token] = {
            'user_id': user_id,
            'permissions': permissions or [],
            'created_at': time.time(),
            'expires_at': time.time() + 3600,  # 1 hour
            'last_activity': time.time()
        }
        
        return token
    
    def validate_session_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Validate session token"""
        if token not in self.session_tokens:
            return None
        
        session = self.session_tokens[token]
        current_time = time.time()
        
        # Check expiration
        if current_time > session['expires_at']:
            del self.session_tokens[token]
            return None
        
        # Update last activity
        session['last_activity'] = current_time
        return session
    
    def encrypt_data(self, data: str) -> str:
        """Encrypt sensitive data"""
        encrypted = self.cipher_suite.encrypt(data.encode('utf-8'))
        return base64.urlsafe_b64encode(encrypted).decode('utf-8')
    
    def decrypt_data(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        try:
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode('utf-8'))
            decrypted = self.cipher_suite.decrypt(encrypted_bytes)
            return decrypted.decode('utf-8')
        except Exception:
            raise ValueError("Failed to decrypt data")
    
    def sanitize_input(self, input_data: str, allow_html: bool = False) -> str:
        """Sanitize user input"""
        if not allow_html:
            # Remove HTML tags
            input_data = re.sub(r'<[^>]+>', '', input_data)
        
        # Remove potentially dangerous characters
        input_data = re.sub(r'[<>"\';\\]', '', input_data)
        
        # Limit length
        if len(input_data) > 1000:
            input_data = input_data[:1000]
        
        return input_data.strip()

class DataValidator:
    """Comprehensive data validation"""
    
    def __init__(self):
        self.validation_rules: Dict[str, List[ValidationRule]] = {}
        self.custom_validators: Dict[str, callable] = {}
        
        # Register built-in validators
        self._register_builtin_validators()
    
    def _register_builtin_validators(self):
        """Register built-in validation functions"""
        self.custom_validators.update({
            'email': self._validate_email,
            'phone': self._validate_phone,
            'price': self._validate_price,
            'quantity': self._validate_quantity,
            'order_note': self._validate_order_note,
            'client_name': self._validate_client_name
        })
    
    def add_validation_rule(self, entity: str, rule: ValidationRule):
        """Add validation rule for entity"""
        if entity not in self.validation_rules:
            self.validation_rules[entity] = []
        self.validation_rules[entity].append(rule)
    
    def validate_entity(self, entity: str, data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate entity data against rules"""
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
        """Validate single field"""
        errors = []
        field_value = data.get(rule.field_name)
        
        # Required check
        if rule.required and (field_value is None or field_value == ""):
            errors.append(rule.error_message or f"{rule.field_name} is required")
            return errors
        
        # Skip other validations if field is empty and not required
        if not rule.required and (field_value is None or field_value == ""):
            return errors
        
        # Convert to string for validation
        str_value = str(field_value) if field_value is not None else ""
        
        # Length checks
        if rule.min_length and len(str_value) < rule.min_length:
            errors.append(f"{rule.field_name} must be at least {rule.min_length} characters")
        
        if rule.max_length and len(str_value) > rule.max_length:
            errors.append(f"{rule.field_name} must not exceed {rule.max_length} characters")
        
        # Pattern check
        if rule.pattern and not re.match(rule.pattern, str_value):
            errors.append(rule.error_message or f"{rule.field_name} format is invalid")
        
        # Custom validator
        if rule.custom_validator:
            try:
                if not rule.custom_validator(field_value):
                    errors.append(rule.error_message or f"{rule.field_name} is invalid")
            except Exception as e:
                errors.append(f"Validation error for {rule.field_name}: {str(e)}")
        
        return errors
    
    def _validate_email(self, email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _validate_phone(self, phone: str) -> bool:
        """Validate phone number"""
        # Turkish phone number pattern
        pattern = r'^(\+90|0)?[5][0-9]{9}$'
        return bool(re.match(pattern, phone.replace(' ', '').replace('-', '')))
    
    def _validate_price(self, price: Union[str, float, int]) -> bool:
        """Validate price value"""
        try:
            price_float = float(price)
            return 0 <= price_float <= 10000  # Reasonable price range
        except (ValueError, TypeError):
            return False
    
    def _validate_quantity(self, quantity: Union[str, int]) -> bool:
        """Validate quantity value"""
        try:
            qty_int = int(quantity)
            return 1 <= qty_int <= 100  # Reasonable quantity range
        except (ValueError, TypeError):
            return False
    
    def _validate_order_note(self, note: str) -> bool:
        """Validate order note"""
        if not isinstance(note, str):
            return False
        
        # Check length
        if len(note) > 120:
            return False
        
        # Check line count
        if note.count('\n') > 2:
            return False
        
        # Check for suspicious content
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
        """Validate client name"""
        if not isinstance(name, str):
            return False
        
        # Check length
        if not (2 <= len(name) <= 100):
            return False
        
        # Check for valid characters (letters, numbers, spaces, hyphens)
        pattern = r'^[a-zA-Z0-9\s\-_()]+$'
        return bool(re.match(pattern, name))

class SecureOrderSystem:
    """Secure order system with validation and authentication"""
    
    def __init__(self):
        self.security_manager = SecurityManager(SecurityLevel.HIGH)
        self.validator = DataValidator()
        self.current_session: Optional[Dict[str, Any]] = None
        
        # Setup validation rules
        self._setup_validation_rules()
    
    def _setup_validation_rules(self):
        """Setup validation rules for order system"""
        # Order validation rules
        self.validator.add_validation_rule('order', ValidationRule(
            'client_name', required=True, min_length=2, max_length=100,
            custom_validator=self.validator.custom_validators['client_name'],
            error_message="Geçerli bir müşteri adı girin"
        ))
        
        self.validator.add_validation_rule('order', ValidationRule(
            'note', required=False, max_length=120,
            custom_validator=self.validator.custom_validators['order_note'],
            error_message="Not 120 karakteri geçemez ve en fazla 3 satır olabilir"
        ))
        
        # Order item validation rules
        self.validator.add_validation_rule('order_item', ValidationRule(
            'name', required=True, min_length=1, max_length=100,
            error_message="Ürün adı gerekli"
        ))
        
        self.validator.add_validation_rule('order_item', ValidationRule(
            'price', required=True,
            custom_validator=self.validator.custom_validators['price'],
            error_message="Geçerli bir fiyat girin"
        ))
        
        self.validator.add_validation_rule('order_item', ValidationRule(
            'quantity', required=True,
            custom_validator=self.validator.custom_validators['quantity'],
            error_message="Geçerli bir miktar girin (1-100)"
        ))
    
    def authenticate_user(self, username: str, password: str, client_ip: str) -> Optional[str]:
        """Authenticate user with security checks"""
        # Rate limiting
        if not self.security_manager.check_rate_limit(f"auth_{client_ip}", 5, 300):
            raise SecurityError("Too many authentication attempts. Please try again later.")
        
        # Sanitize input
        username = self.security_manager.sanitize_input(username)
        
        # Load user credentials (in real app, from secure database)
        user_credentials = self._load_user_credentials(username)
        if not user_credentials:
            return None
        
        # Verify password
        if self.security_manager.verify_password(password, 
                                               user_credentials['password_hash'],
                                               user_credentials['salt']):
            # Generate session token
            token = self.security_manager.generate_session_token(
                username, user_credentials.get('permissions', [])
            )
            return token
        
        return None
    
    def validate_order(self, order_data: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate order data"""
        errors = {}
        
        # Validate main order
        order_errors = self.validator.validate_entity('order', order_data)
        errors.update(order_errors)
        
        # Validate order items
        items = order_data.get('items', [])
        if not items:
            errors['items'] = ['En az bir ürün seçmelisiniz']
        
        for i, item in enumerate(items):
            item_errors = self.validator.validate_entity('order_item', item)
            if item_errors:
                for field, field_errors in item_errors.items():
                    key = f"items[{i}].{field}"
                    errors[key] = field_errors
        
        return errors
    
    def secure_send_order(self, order_data: Dict[str, Any], session_token: str) -> bool:
        """Securely send order with validation"""
        # Validate session
        session = self.security_manager.validate_session_token(session_token)
        if not session:
            raise SecurityError("Invalid or expired session")
        
        # Validate order data
        validation_errors = self.validate_order(order_data)
        if validation_errors:
            raise ValidationError("Order validation failed", validation_errors)
        
        # Sanitize order data
        sanitized_order = self._sanitize_order_data(order_data)
        
        # Encrypt sensitive data
        if 'note' in sanitized_order and sanitized_order['note']:
            sanitized_order['note'] = self.security_manager.encrypt_data(sanitized_order['note'])
        
        # Add security metadata
        sanitized_order['security'] = {
            'user_id': session['user_id'],
            'timestamp': time.time(),
            'checksum': self._calculate_checksum(sanitized_order)
        }
        
        # Send order (implementation depends on network layer)
        return self._send_order_to_server(sanitized_order)
    
    def _sanitize_order_data(self, order_data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize order data"""
        sanitized = {}
        
        # Sanitize string fields
        for key, value in order_data.items():
            if isinstance(value, str):
                sanitized[key] = self.security_manager.sanitize_input(value)
            elif isinstance(value, list):
                sanitized[key] = [
                    self._sanitize_order_item(item) if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                sanitized[key] = value
        
        return sanitized
    
    def _sanitize_order_item(self, item: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize individual order item"""
        sanitized = {}
        for key, value in item.items():
            if isinstance(value, str):
                sanitized[key] = self.security_manager.sanitize_input(value)
            else:
                sanitized[key] = value
        return sanitized
    
    def _calculate_checksum(self, data: Dict[str, Any]) -> str:
        """Calculate checksum for data integrity"""
        # Remove security field to avoid circular reference
        data_copy = dict(data)
        data_copy.pop('security', None)
        
        data_str = json.dumps(data_copy, sort_keys=True)
        return hashlib.sha256(data_str.encode('utf-8')).hexdigest()
    
    def _load_user_credentials(self, username: str) -> Optional[Dict[str, Any]]:
        """Load user credentials (mock implementation)"""
        # In real application, load from secure database
        mock_users = {
            'admin': {
                'password_hash': 'hashed_password_here',
                'salt': 'salt_here',
                'permissions': ['admin', 'order', 'view']
            },
            'user': {
                'password_hash': 'hashed_password_here',
                'salt': 'salt_here',
                'permissions': ['order', 'view']
            }
        }
        return mock_users.get(username)
    
    def _send_order_to_server(self, order_data: Dict[str, Any]) -> bool:
        """Send order to server (mock implementation)"""
        # Implementation depends on network layer
        print(f"Sending secure order: {order_data}")
        return True

class SecurityError(Exception):
    """Security-related error"""
    pass

class ValidationError(Exception):
    """Data validation error"""
    
    def __init__(self, message: str, errors: Dict[str, List[str]]):
        super().__init__(message)
        self.errors = errors

# Usage example:
def create_secure_order_system():
    """Create secure order system"""
    secure_system = SecureOrderSystem()
    
    # Example authentication
    try:
        token = secure_system.authenticate_user("admin", "password123", "192.168.1.100")
        if token:
            print(f"Authentication successful. Token: {token}")
            
            # Example order
            order_data = {
                'client_name': 'Test User',
                'note': 'Şekersiz lütfen',
                'items': [
                    {'name': 'Çay', 'price': 1.0, 'quantity': 2},
                    {'name': 'Kahve', 'price': 4.0, 'quantity': 1}
                ]
            }
            
            # Send secure order
            success = secure_system.secure_send_order(order_data, token)
            print(f"Order sent: {success}")
        
    except (SecurityError, ValidationError) as e:
        print(f"Security/Validation error: {e}")
    
    return secure_system