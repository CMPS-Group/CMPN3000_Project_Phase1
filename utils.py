"""
Utility Module for UDP/TCP Chat Application
============================================

This module provides shared functions used by both UDP and TCP implementations.
It includes message formatting, validation, data analysis, and logging utilities.

Key Functions:
- Message formatting and parsing
- Username validation
- Prime number detection
- Even/odd checking
- Logging setup

Author: Sean Ryan with Ninja
Phase: 1 (Plaintext Communication)
"""

import re
import logging
import random
from datetime import datetime
from typing import Tuple, Optional, List
import config


# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_logging(name: str, level: str = config.LOG_LEVEL) -> logging.Logger:
    """
    Configure and return a logger instance.
    
    This function sets up consistent logging across all modules.
    Logs include timestamps, module names, and severity levels.
    
    Args:
        name: Name of the logger (usually __name__ from calling module)
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    
    Example:
        logger = setup_logging(__name__)
        logger.info("Server started successfully")
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level))
    
    # Avoid adding multiple handlers if logger already exists
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            config.LOG_FORMAT,
            datefmt=config.LOG_DATE_FORMAT
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    return logger


# ============================================================================
# MESSAGE FORMATTING
# ============================================================================

def format_message(username: str, message: str, timestamp: Optional[str] = None) -> str:
    """
    Format a message for transmission.
    
    Message Format: USERNAME|TIMESTAMP|MESSAGE
    The delimiter (|) separates components for easy parsing.
    
    Args:
        username: Sender's username
        message: Message content
        timestamp: Optional timestamp (generated if not provided)
    
    Returns:
        Formatted message string
    
    Example:
        >>> format_message("Alice", "Hello!")
        "Alice|2024-01-15 10:30:45|Hello!"
    """
    if timestamp is None:
        timestamp = datetime.now().strftime(config.LOG_DATE_FORMAT)
    
    # Use the delimiter from config to separate components
    formatted = f"{username}{config.MESSAGE_DELIMITER}{timestamp}{config.MESSAGE_DELIMITER}{message}"
    return formatted


def parse_message(raw_message: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """
    Parse a received message into its components.
    
    Expected Format: USERNAME|TIMESTAMP|MESSAGE
    
    Args:
        raw_message: Raw message string received from network
    
    Returns:
        Tuple of (username, timestamp, message) or (None, None, None) if invalid
    
    Example:
        >>> parse_message("Alice|2024-01-15 10:30:45|Hello!")
        ("Alice", "2024-01-15 10:30:45", "Hello!")
    """
    try:
        parts = raw_message.split(config.MESSAGE_DELIMITER, 2)  # Split into max 3 parts
        
        if len(parts) == 3:
            username, timestamp, message = parts
            return username.strip(), timestamp.strip(), message.strip()
        else:
            return None, None, None
    except Exception:
        return None, None, None


def format_server_message(message: str) -> str:
    """
    Format a system/server message.
    
    Server messages use a special username "[SERVER]" to distinguish
    them from user messages.
    
    Args:
        message: Server message content
    
    Returns:
        Formatted server message
    
    Example:
        >>> format_server_message("User joined")
        "[SERVER]|2024-01-15 10:30:45|User joined"
    """
    return format_message("[SERVER]", message)


# ============================================================================
# USERNAME VALIDATION
# ============================================================================

def validate_username(username: str) -> Tuple[bool, str]:
    """
    Validate a username according to application rules.
    
    Rules:
    - Length between MIN_USERNAME_LENGTH and MAX_USERNAME_LENGTH
    - Only alphanumeric characters, underscores, and hyphens
    - Cannot be empty or whitespace-only
    
    Args:
        username: Username to validate
    
    Returns:
        Tuple of (is_valid, error_message)
        If valid: (True, "")
        If invalid: (False, "reason for invalidity")
    
    Example:
        >>> validate_username("Alice123")
        (True, "")
        >>> validate_username("A")
        (False, "Username must be 3-20 characters...")
    """
    # Check if username is empty or only whitespace
    if not username or not username.strip():
        return False, "Username cannot be empty"
    
    username = username.strip()
    
    # Check length
    if len(username) < config.MIN_USERNAME_LENGTH:
        return False, config.ERROR_INVALID_USERNAME.format(
            min=config.MIN_USERNAME_LENGTH,
            max=config.MAX_USERNAME_LENGTH
        )
    
    if len(username) > config.MAX_USERNAME_LENGTH:
        return False, config.ERROR_INVALID_USERNAME.format(
            min=config.MIN_USERNAME_LENGTH,
            max=config.MAX_USERNAME_LENGTH
        )
    
    # Check allowed characters
    if not all(c in config.ALLOWED_USERNAME_CHARS for c in username):
        return False, config.ERROR_INVALID_USERNAME.format(
            min=config.MIN_USERNAME_LENGTH,
            max=config.MAX_USERNAME_LENGTH
        )
    
    return True, ""


# ============================================================================
# DATA ANALYSIS FUNCTIONS
# ============================================================================

def is_number(text: str) -> bool:
    """
    Check if a string represents a valid number.
    
    Args:
        text: String to check
    
    Returns:
        True if text is a valid integer, False otherwise
    
    Example:
        >>> is_number("42")
        True
        >>> is_number("hello")
        False
    """
    try:
        int(text)
        return True
    except ValueError:
        return False


def is_prime(n: int) -> bool:
    """
    Determine if a number is prime.
    
    A prime number is a natural number greater than 1 that has no positive
    divisors other than 1 and itself.
    
    Algorithm: Trial division up to sqrt(n)
    Time Complexity: O(√n)
    
    Args:
        n: Number to check
    
    Returns:
        True if n is prime, False otherwise
    
    Example:
        >>> is_prime(7)
        True
        >>> is_prime(8)
        False
    """
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    
    # Check odd divisors up to sqrt(n)
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    
    return True


def analyze_number(num_str: str) -> str:
    """
    Perform comprehensive analysis on a number.
    
    Analysis includes:
    - Even/Odd classification
    - Prime/Composite classification
    - Fun facts about the number
    
    Args:
        num_str: String representation of the number
    
    Returns:
        Formatted analysis string
    
    Example:
        >>> analyze_number("7")
        "Number Analysis for 7:
        - Type: Odd
        - Classification: Prime
        - Fun Fact: 7 is a lucky prime number!"
    """
    try:
        num = int(num_str)
        
        # Build analysis
        analysis = [f"\n📊 Number Analysis for {num}:"]
        
        # Even or Odd
        if num % 2 == 0:
            analysis.append(f"  ✓ Type: Even")
        else:
            analysis.append(f"  ✓ Type: Odd")
        
        # Prime or Composite
        if num < 2:
            analysis.append(f"  ✓ Classification: Neither prime nor composite")
        elif is_prime(num):
            analysis.append(f"  ✓ Classification: Prime ⭐")
        else:
            analysis.append(f"  ✓ Classification: Composite")
        
        # Fun facts
        fun_facts = get_number_fun_fact(num)
        if fun_facts:
            analysis.append(f"  ✓ Fun Fact: {fun_facts}")
        
        return "\n".join(analysis)
    
    except ValueError:
        return f"❌ '{num_str}' is not a valid integer!"


def get_number_fun_fact(num: int) -> str:
    """
    Generate interesting facts about a number.
    
    Args:
        num: Number to analyze
    
    Returns:
        Fun fact string
    """
    facts = []
    
    # Special numbers
    if num == 0:
        return "Zero is the additive identity!"
    elif num == 1:
        return "One is the multiplicative identity!"
    elif num == 42:
        return "The Answer to Life, the Universe, and Everything!"
    elif num == 7:
        return "Lucky number 7!"
    elif num == 13:
        return "Some consider this unlucky, but it's a prime number, and Sean's birthdate (in August)!"
    
    # Perfect squares
    sqrt = int(num ** 0.5)
    if sqrt * sqrt == num:
        facts.append(f"{num} is a perfect square ({sqrt}²)")
    
    # Powers of 2
    if num > 0 and (num & (num - 1)) == 0:
        power = (num - 1).bit_length()
        facts.append(f"{num} is a power of 2 (2^{power})")
    
    # Fibonacci numbers (first 20)
    fib = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597, 2584, 4181]
    if num in fib:
        facts.append(f"{num} is a Fibonacci number!")
    
    return facts[0] if facts else f"{num} is a unique number!"


# ============================================================================
# ECHO MODE UTILITIES
# ============================================================================

def get_echo_response(message: str) -> str:
    """
    Generate a humorous echo response.
    
    When the server is in echo mode (no other users), it responds
    with playful variations of the user's message.
    
    Args:
        message: Original message from user
    
    Returns:
        Humorous echo response
    
    Example:
        >>> get_echo_response("Hello")
        "I heard you say: 'Hello' - but I'm just an echo!"
    """
    template = random.choice(config.ECHO_RESPONSES)
    return template.format(message=message)


# ============================================================================
# NETWORK UTILITIES (Phase 2 Preparation)
# ============================================================================

def send_message(sock, message: str, encoding: str = config.MESSAGE_ENCODING):
    """
    Send a message through a socket.
    
    This wrapper function will be extended in Phase 2 to support TLS encryption.
    For now, it simply encodes and sends the message.
    
    Args:
        sock: Socket object (UDP or TCP)
        message: Message string to send
        encoding: Character encoding (default: UTF-8)
    
    Phase 2 Note:
        This function will be modified to:
        1. Encrypt the message using TLS
        2. Add integrity checks (HMAC)
        3. Handle secure handshake
    """
    return message.encode(encoding)


def receive_message(data: bytes, encoding: str = config.MESSAGE_ENCODING) -> str:
    """
    Receive and decode a message from network data.
    
    This wrapper function will be extended in Phase 2 to support TLS decryption.
    For now, it simply decodes the received bytes.
    
    Args:
        data: Raw bytes received from network
        encoding: Character encoding (default: UTF-8)
    
    Returns:
        Decoded message string
    
    Phase 2 Note:
        This function will be modified to:
        1. Decrypt the message using TLS
        2. Verify integrity checks
        3. Handle secure session management
    """
    return data.decode(encoding)


# ============================================================================
# DISPLAY UTILITIES
# ============================================================================

def print_banner(text: str, width: int = 60):
    """
    Print a formatted banner for visual separation.
    
    Args:
        text: Text to display in banner
        width: Width of the banner
    """
    print("\n" + "=" * width)
    print(text.center(width))
    print("=" * width + "\n")


def print_message(username: str, message: str, timestamp: str = None):
    """
    Print a formatted chat message to console.
    
    Args:
        username: Sender's username
        message: Message content
        timestamp: Optional timestamp
    """
    if timestamp:
        print(f"[{timestamp}] {username}: {message}")
    else:
        print(f"{username}: {message}")


# ============================================================================
# ERROR HANDLING UTILITIES
# ============================================================================

def handle_socket_error(error: Exception, logger: logging.Logger, context: str = ""):
    """
    Handle and log socket-related errors consistently.
    
    Args:
        error: Exception that occurred
        logger: Logger instance for recording the error
        context: Additional context about where the error occurred
    """
    error_type = type(error).__name__
    error_msg = str(error)
    
    if context:
        logger.error(f"{context} - {error_type}: {error_msg}")
    else:
        logger.error(f"{error_type}: {error_msg}")
