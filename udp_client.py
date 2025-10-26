"""
UDP Chat Client Implementation
================================

This client connects to the UDP chat server using the UDP protocol.
It demonstrates key UDP characteristics from the client perspective:
- No connection establishment (just start sending)
- No guaranteed delivery
- Simple send/receive operations
- Timeout handling for unresponsive servers

Key UDP Concepts Demonstrated:
- socket.SOCK_DGRAM for UDP sockets
- sendto() to send datagrams to server
- recvfrom() to receive responses
- Socket timeout for handling server unavailability

Author: Sean Ryan with Ninja
Phase: 1 (Plaintext Communication)
"""

import socket
import sys
import threading
from datetime import datetime
import config
import utils

# Initialize logger
logger = utils.setup_logging(__name__)


class UDPChatClient:
    """
    UDP-based chat client.
    
    Architecture:
    - Two threads: one for sending, one for receiving
    - No connection state (UDP is connectionless)
    - Simple datagram exchange with server
    
    Attributes:
        server_host: Server IP address
        server_port: Server port number
        username: Client's username
        sock: UDP socket object
        running: Flag to control threads
    """
    
    def __init__(self, server_host: str, server_port: int, username: str):
        """
        Initialize the UDP client.
        
        Args:
            server_host: Server IP address
            server_port: Server port number
            username: Client's username
        """
        self.server_host = server_host
        self.server_port = server_port
        self.username = username
        self.sock = None
        self.running = False
        
        logger.info(f"UDP Client initialized for {username}")
    
    def start(self):
        """
        Start the UDP client and connect to server.
        
        UDP "Connection" Process:
        1. Create UDP socket (SOCK_DGRAM)
        2. Set timeout for receive operations
        3. No actual connection - just start sending!
        
        Unlike TCP, there's no connect() call or handshake.
        We simply create a socket and start sending datagrams.
        """
        try:
            # Create UDP socket
            # SOCK_DGRAM indicates we want a datagram (UDP) socket
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            
            # Set timeout for receive operations
            # This prevents the client from blocking forever if server is down
            self.sock.settimeout(config.CLIENT_SOCKET_TIMEOUT)
            
            self.running = True
            logger.info(f"✓ UDP Client started, targeting {self.server_host}:{self.server_port}")
            
            # Display welcome message
            utils.print_banner(f"UDP Chat Client - {self.username}")
            print(f"Connected to server at {self.server_host}:{self.server_port}")
            print("Type your messages and press Enter to send")
            print("Type 'quit' or 'exit' to disconnect\n")
            
            # Send initial join message
            join_msg = utils.format_message(self.username, f"Hello from {self.username}!")
            self.send_message(join_msg)
            
            # Start receiver thread
            # UDP clients need a separate thread to receive messages
            # while the main thread handles user input
            receiver_thread = threading.Thread(target=self.receive_messages, daemon=True)
            receiver_thread.start()
            
            # Main thread handles sending
            self.send_messages()
            
        except socket.error as e:
            logger.error(f"Failed to create socket: {e}")
            print(f"\n❌ Error: {config.ERROR_CONNECTION_FAILED.format(host=self.server_host, port=self.server_port)}")
            print(f"Details: {e}\n")
            sys.exit(1)
    
    def send_messages(self):
        """
        Handle user input and send messages to server.
        
        UDP Send Process:
        1. Get user input
        2. Format message with username and timestamp
        3. Encode to bytes
        4. sendto() with server address
        
        No connection state - each message is independent.
        """
        try:
            while self.running:
                # Get user input
                user_input = input()
                
                # Check for quit commands
                if user_input.lower() in ['quit', 'exit']:
                    print("\n👋 Disconnecting from server...")
                    self.disconnect()
                    break
                
                # Skip empty messages
                if not user_input.strip():
                    continue
                
                # Format and send message
                message = utils.format_message(self.username, user_input)
                self.send_message(message)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Interrupted by user")
            self.disconnect()
        except Exception as e:
            logger.error(f"Error in send loop: {e}")
            self.disconnect()
    
    def send_message(self, message: str):
        """
        Send a message to the server.
        
        UDP sendto() Process:
        - Encodes message to bytes
        - Sends datagram to server address
        - No acknowledgment or confirmation
        - Fire and forget!
        
        Args:
            message: Formatted message string to send
        """
        try:
            # Encode message to bytes
            data = utils.send_message(self.sock, message)
            
            # Send to server
            # sendto() requires the destination address (host, port)
            # Unlike TCP, we must specify the destination for each send
            self.sock.sendto(data, (self.server_host, self.server_port))
            
            logger.debug(f"Sent: {message[:50]}...")
            
        except socket.error as e:
            logger.error(f"Failed to send message: {e}")
            print(f"❌ Failed to send message: {e}")
    
    def receive_messages(self):
        """
        Continuously receive messages from server.
        
        UDP Receive Process:
        - recvfrom() blocks until data arrives or timeout
        - Returns (data, sender_address)
        - No ordering guarantees - messages may arrive out of order
        - No delivery guarantees - messages may be lost
        
        This runs in a separate thread to allow simultaneous
        sending and receiving.
        """
        while self.running:
            try:
                # Receive data from server
                # recvfrom() returns both data and sender address
                data, server_address = self.sock.recvfrom(config.UDP_BUFFER_SIZE)
                
                # Decode message
                message = utils.receive_message(data)
                
                # Parse and display message
                username, timestamp, content = utils.parse_message(message)
                
                if username and content:
                    # Clear current line and print message
                    print(f"\r{' ' * 80}\r", end='')  # Clear line
                    utils.print_message(username, content, timestamp)
                    print("> ", end='', flush=True)  # Restore prompt
                else:
                    # Display raw message if parsing fails
                    print(f"\r{' ' * 80}\r", end='')
                    print(f"[Server]: {message}")
                    print("> ", end='', flush=True)
                
                logger.debug(f"Received from {server_address}: {message[:50]}...")
                
            except socket.timeout:
                # Timeout is normal - just means no messages received
                continue
            except socket.error as e:
                if self.running:  # Only log if not shutting down
                    logger.error(f"Socket error in receive: {e}")
                break
            except Exception as e:
                if self.running:
                    logger.error(f"Error receiving message: {e}")
                break
    
    def disconnect(self):
        """
        Disconnect from server and cleanup.
        
        UDP Disconnect:
        - No formal disconnect process (connectionless!)
        - Just stop sending and close socket
        - Server will eventually timeout inactive clients
        """
        self.running = False
        
        # Send goodbye message
        try:
            goodbye_msg = utils.format_message(self.username, "has left the chat")
            self.send_message(goodbye_msg)
        except:
            pass  # Ignore errors during disconnect
        
        # Close socket
        if self.sock:
            self.sock.close()
            logger.info("Socket closed")
        
        print("\n✓ Disconnected from server")
        logger.info("UDP Client shutdown complete")
        sys.exit(0)


def get_connection_info():
    """
    Get connection information from user interactively.
    
    This function is called when command-line arguments are not provided.
    It prompts the user for server address, port, and username.
    
    Returns:
        Tuple of (server_host, server_port, username)
    """
    print("\n" + "=" * 60)
    print("UDP Chat Client - Connection Setup".center(60))
    print("=" * 60 + "\n")
    
    # Get server host
    server_host = input(f"Enter server IP address [localhost]: ").strip()
    if not server_host:
        server_host = "localhost"
    
    # Get server port
    port_input = input(f"Enter server port [{config.UDP_SERVER_PORT}]: ").strip()
    if port_input:
        try:
            server_port = int(port_input)
        except ValueError:
            print(f"⚠️  Invalid port, using default {config.UDP_SERVER_PORT}")
            server_port = config.UDP_SERVER_PORT
    else:
        server_port = config.UDP_SERVER_PORT
    
    # Get username
    while True:
        username = input("Enter your username: ").strip()
        is_valid, error_msg = utils.validate_username(username)
        
        if is_valid:
            break
        else:
            print(f"❌ {error_msg}")
            print("Please try again.\n")
    
    return server_host, server_port, username


def main():
    """
    Main entry point for UDP client.
    
    Usage:
        python udp_client.py [server_ip] [port] [username]
    
    If arguments are not provided, prompts user interactively.
    
    Examples:
        python udp_client.py localhost 5000 Alice
        python udp_client.py 192.168.1.100 5000 Bob
        python udp_client.py  # Interactive mode
    """
    # Parse command line arguments
    if len(sys.argv) >= 4:
        # All arguments provided
        server_host = sys.argv[1]
        try:
            server_port = int(sys.argv[2])
        except ValueError:
            print(f"❌ Invalid port: {sys.argv[2]}")
            sys.exit(1)
        
        username = sys.argv[3]
        
        # Validate username
        is_valid, error_msg = utils.validate_username(username)
        if not is_valid:
            print(f"❌ {error_msg}")
            sys.exit(1)
    
    else:
        # Interactive mode
        if len(sys.argv) > 1:
            print("⚠️  Incomplete arguments provided")
            print("Usage: python udp_client.py <server_ip> <port> <username>")
            print("Switching to interactive mode...\n")
        
        server_host, server_port, username = get_connection_info()
    
    # Create and start client
    client = UDPChatClient(server_host, server_port, username)
    client.start()


if __name__ == "__main__":
    main()
