"""
Configuration Module for UDP/TCP Chat Application
==================================================

This module contains all configuration constants used across the application.
Using a centralized configuration file makes it easy to modify settings
without changing the main code, and prepares for Phase 2 (TLS integration).

Author: Sean Ryan with Ninja
Phase: 1 (Plaintext Communication)
"""

# ============================================================================
# SERVER CONFIGURATION
# ============================================================================

# UDP Server Settings
UDP_SERVER_HOST = '0.0.0.0'  # Bind to all available interfaces
UDP_SERVER_PORT = 5000        # Default UDP port
UDP_BUFFER_SIZE = 1024        # Maximum bytes to receive at once

# TCP Server Settings
TCP_SERVER_HOST = '0.0.0.0'  # Bind to all available interfaces
TCP_SERVER_PORT = 6000        # Default TCP port
TCP_BUFFER_SIZE = 1024        # Maximum bytes to receive at once
TCP_MAX_CONNECTIONS = 5       # Maximum pending connections in listen queue

# ============================================================================
# CLIENT CONFIGURATION
# ============================================================================

# Timeout Settings (in seconds)
CLIENT_SOCKET_TIMEOUT = 30    # How long to wait for server response
CONNECTION_TIMEOUT = 10       # How long to wait for TCP connection

# ============================================================================
# PROTOCOL SETTINGS
# ============================================================================

# Message Format
MESSAGE_ENCODING = 'utf-8'    # Character encoding for all messages
MESSAGE_DELIMITER = '|'       # Separator for message components

# Username Validation
MIN_USERNAME_LENGTH = 3       # Minimum characters in username
MAX_USERNAME_LENGTH = 20      # Maximum characters in username
ALLOWED_USERNAME_CHARS = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-'

# ============================================================================
# SERVER MODES
# ============================================================================

# The server operates in three modes based on context:
MODE_CHAT = 'CHAT'           # Multi-user chat room
MODE_ECHO = 'ECHO'           # Echo mode when alone
MODE_DATA_CHECKER = 'DATA'   # Numeric data analysis

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

# Log Levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

# ============================================================================
# PHASE 2 PREPARATION (TLS/SSL)
# ============================================================================

# These settings will be used in Phase 2 for secure communication
# TLS_CERT_FILE = 'server.crt'      # Server certificate
# TLS_KEY_FILE = 'server.key'       # Server private key
# TLS_VERSION = ssl.PROTOCOL_TLS    # TLS protocol version
# TLS_CIPHERS = 'HIGH:!aNULL:!eNULL:!EXPORT:!DES:!MD5:!PSK:!RC4'

# ============================================================================
# HUMOR RESPONSES (for Echo Mode)
# ============================================================================

ECHO_RESPONSES = [
    "I heard you say: '{message}' - but I'm just an echo!",
    "'{message}' - Wow, that's deep! (Not really, I'm just echoing)",
    "You said '{message}'. I agree! (I have to, I'm an echo)",
    "'{message}' - The server agrees wholeheartedly!",
    "Echo echo echo... '{message}'",
    "'{message}' - Fascinating! Tell me more! (Just kidding, I'll just echo it)",
]

# ============================================================================
# DATA ANALYSIS MESSAGES
# ============================================================================

DATA_ANALYSIS_PROMPT = """
Data Checker Mode Activated!
Send me numbers and I'll analyze them:
- Even or Odd
- Prime or Composite
- Fun facts about the number
"""

# ============================================================================
# SYSTEM MESSAGES
# ============================================================================

WELCOME_MESSAGE = """
╔════════════════════════════════════════════════════════════╗
║          Welcome to the Chat Application!                  ║
║  Phase 1: UDP/TCP Implementation (Plaintext)               ║
╚════════════════════════════════════════════════════════════╝
"""

SHUTDOWN_MESSAGE = """
Server is shutting down gracefully...
All clients will be disconnected.
Thank you for using the chat application!
"""

# ============================================================================
# ERROR MESSAGES
# ============================================================================

ERROR_INVALID_USERNAME = "Username must be {min}-{max} characters and contain only letters, numbers, _ or -"
ERROR_PORT_IN_USE = "Port {port} is already in use. Please choose a different port."
ERROR_CONNECTION_FAILED = "Failed to connect to server at {host}:{port}"
ERROR_TIMEOUT = "Connection timed out. Server may be unavailable."
ERROR_INVALID_MESSAGE = "Invalid message format received."
