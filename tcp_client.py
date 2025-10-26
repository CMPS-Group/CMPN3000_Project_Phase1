"""
TCP Chat Client Implementation
================================

This client connects to the TCP chat server using the TCP protocol.
It demonstrates key TCP characteristics from the client perspective:
- Connection establishment (three-way handshake)
- Reliable, ordered delivery
- Persistent connection
- Proper connection termination (four-way handshake)

Key TCP Concepts Demonstrated:
- socket.SOCK_STREAM for TCP sockets
- connect() to establish connection with server
- send() and recv() for data transfer
- Connection state management
- Graceful disconnect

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


class TCPChatClient:
    """
    TCP-based chat client.
    
    Architecture:
    - Two threads: one for sending, one for receiving
    - Maintains persistent connection with server
    - Handles connection state and graceful disconnect
    
    Attributes:
        server_host: Server IP address
        server_port: Server port number
        username: Client's username
        sock: TCP socket object (connected to server)
        running: Flag to control threads
    """
    
    def __init__(self, server_host: str, server_port: int, username: str):
        """
        Initialize the TCP client.
        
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
        
        logger.info(f"TCP Client initialized for {username}")
    
    def start(self):
        """
        Start the TCP client and connect to server.
        
        TCP Connection Process:
        1. Create TCP socket (SOCK_STREAM)
        2. connect() to server - this initiates three-way handshake:
           a. Client sends SYN (synchronize)
           b. Server responds with SYN-ACK (synchronize-acknowledge)
           c. Client sends ACK (acknowledge)
        3. Connection established - can now send/receive data
        
        Key Difference from UDP:
        - TCP requires explicit connection establishment
        - connect() blocks until handshake completes or timeout
        - Connection is persistent until explicitly closed
        """
        try:
            # Create TCP socket
            # SOCK_STREAM indicates we want a stream (TCP) socket
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Set timeout for connection attempt
            self.sock.settimeout(config.CONNECTION_TIMEOUT)
            
            # Connect to server
            # This initiates the three-way handshake
            # Blocks until connection is established or timeout
            logger.info(f"Connecting to {self.server_host}:{self.server_port}...")
            self.sock.connect((self.server_host, self.server_port))
            
            # Connection successful - set timeout for normal operations
            self.sock.settimeout(config.CLIENT_SOCKET_TIMEOUT)
            
            self.running = True
            logger.info(f"✓ Connected to server at {self.server_host}:{self.server_port}")
            
            # Display welcome message
            utils.print_banner(f"TCP Chat Client - {self.username}")
            print(f"✓ Connected to server at {self.server_host}:{self.server_port}")
            print("Type your messages and press Enter to send")
            print("Type 'quit' or 'exit' to disconnect\n")
            
            # Send initial join message with username
            # This is the handshake with the application layer
            join_msg = utils.format_message(self.username, f"Hello from {self.username}!")
            self.send_message(join_msg)
            
            # Start receiver thread
            # TCP clients need a separate thread to receive messages
            # while the main thread handles user input
            receiver_thread = threading.Thread(target=self.receive_messages, daemon=True)
            receiver_thread.start()
            
            # Main thread handles sending
            self.send_messages()
            
        except socket.timeout:
            logger.error(f"Connection timeout to {self.server_host}:{self.server_port}")
            print(f"\n❌ {config.ERROR_TIMEOUT}")
            print(f"Could not connect to {self.server_host}:{self.server_port}\n")
            sys.exit(1)
        except socket.error as e:
            logger.error(f"Failed to connect: {e}")
            print(f"\n❌ Error: {config.ERROR_CONNECTION_FAILED.format(host=self.server_host, port=self.server_port)}")
            print(f"Details: {e}\n")
            sys.exit(1)
    
    def send_messages(self):
        """
        Handle user input and send messages to server.
        
        TCP Send Process:
        1. Get user input
        2. Format message with username and timestamp
        3. Encode to bytes
        4. send() - TCP handles delivery, ordering, and retransmission
        
        Key TCP Features:
        - Guaranteed delivery (or error notification)
        - Ordered delivery (messages arrive in order sent)
        - Flow control (TCP manages send rate)
        - Congestion control (TCP adapts to network conditions)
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
        
        TCP send() Process:
        - Encodes message to bytes
        - Sends data through established connection
        - TCP guarantees delivery or error notification
        - May block if send buffer is full (flow control)
        
        Args:
            message: Formatted message string to send
        """
        try:
            # Encode message to bytes
            data = utils.send_message(self.sock, message)
            
            # Send to server
            # send() may not send all data at once (partial sends)
            # For production code, should use sendall() or loop until all sent
            self.sock.sendall(data)  # sendall() ensures all data is sent
            
            logger.debug(f"Sent: {message[:50]}...")
            
        except socket.error as e:
            logger.error(f"Failed to send message: {e}")
            print(f"❌ Failed to send message: {e}")
            print("Connection may be lost. Try reconnecting.")
            self.disconnect()
    
    def receive_messages(self):
        """
        Continuously receive messages from server.
        
        TCP Receive Process:
        - recv() blocks until data arrives or timeout
        - Returns bytes received (may be partial message)
        - Empty return means connection closed by peer
        - TCP guarantees ordered, reliable delivery
        
        Key TCP Features:
        - Messages arrive in order sent
        - No duplicate messages
        - Connection-oriented (know when peer disconnects)
        
        This runs in a separate thread to allow simultaneous
        sending and receiving.
        """
        while self.running:
            try:
                # Receive data from server
                # recv() blocks until data arrives or timeout
                data = self.sock.recv(config.TCP_BUFFER_SIZE)
                
                # Empty data means server closed connection
                if not data:
                    print("\n\n⚠️  Server closed the connection")
                    logger.info("Server closed connection")
                    self.disconnect()
                    break
                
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
                
                logger.debug(f"Received: {message[:50]}...")
                
            except socket.timeout:
                # Timeout is normal - just means no messages received
                continue
            except socket.error as e:
                if self.running:  # Only log if not shutting down
                    logger.error(f"Socket error in receive: {e}")
                    print(f"\n❌ Connection error: {e}")
                break
            except Exception as e:
                if self.running:
                    logger.error(f"Error receiving message: {e}")
                break
        
        # If we exit the loop, disconnect
        if self.running:
            self.disconnect()
    
    def disconnect(self):
        """
        Disconnect from server and cleanup.
        
        TCP Disconnect Process:
        1. Send goodbye message (application layer)
        2. close() socket - initiates four-way handshake:
           a. Client sends FIN (finish)
           b. Server sends ACK
           c. Server sends FIN
           d. Client sends ACK
        3. Connection fully closed
        
        Key Difference from UDP:
        - TCP has formal disconnect process
        - Both sides know connection is closed
        - Resources are properly released
        """
        self.running = False
        
        # Send goodbye message
        try:
            goodbye_msg = utils.format_message(self.username, "has left the chat")
            self.send_message(goodbye_msg)
        except:
            pass  # Ignore errors during disconnect
        
        # Close socket
        # This initiates the four-way handshake for connection termination
        if self.sock:
            try:
                # shutdown() signals we're done sending/receiving
                # SHUT_RDWR means shutdown both directions
                self.sock.shutdown(socket.SHUT_RDWR)
            except:
                pass  # Socket may already be closed
            
            self.sock.close()
            logger.info("Socket closed")
        
        print("\n✓ Disconnected from server")
        logger.info("TCP Client shutdown complete")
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
    print("TCP Chat Client - Connection Setup".center(60))
    print("=" * 60 + "\n")
    
    # Get server host
    server_host = input(f"Enter server IP address [localhost]: ").strip()
    if not server_host:
        server_host = "localhost"
    
    # Get server port
    port_input = input(f"Enter server port [{config.TCP_SERVER_PORT}]: ").strip()
    if port_input:
        try:
            server_port = int(port_input)
        except ValueError:
            print(f"⚠️  Invalid port, using default {config.TCP_SERVER_PORT}")
            server_port = config.TCP_SERVER_PORT
    else:
        server_port = config.TCP_SERVER_PORT
    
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
    Main entry point for TCP client.
    
    Usage:
        python tcp_client.py [server_ip] [port] [username]
    
    If arguments are not provided, prompts user interactively.
    
    Examples:
        python tcp_client.py localhost 6000 Alice
        python tcp_client.py 192.168.1.100 6000 Bob
        python tcp_client.py  # Interactive mode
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
            print("Usage: python tcp_client.py <server_ip> <port> <username>")
            print("Switching to interactive mode...\n")
        
        server_host, server_port, username = get_connection_info()
    
    # Create and start client
    client = TCPChatClient(server_host, server_port, username)
    client.start()


if __name__ == "__main__":
    main()
