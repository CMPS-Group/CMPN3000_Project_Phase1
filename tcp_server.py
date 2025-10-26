"""
TCP Chat Server Implementation
================================

This server implements a connection-oriented chat system using TCP (Transmission Control Protocol).
It demonstrates the fundamental characteristics of TCP:
- Connection establishment (three-way handshake)
- Guaranteed delivery and ordering
- Flow control and congestion control
- Higher overhead than UDP but more reliable

The server operates in the same three modes as UDP:
1. CHAT MODE: When multiple users are connected, broadcasts messages
2. ECHO MODE: When only one user is connected, echoes with humor
3. DATA CHECKER MODE: Analyzes numeric input

Key TCP Concepts Demonstrated:
- socket.SOCK_STREAM for TCP sockets
- listen() to accept incoming connections
- accept() returns new socket for each client
- Multi-threading to handle multiple clients simultaneously
- Connection state management

Author: Sean Ryan with Ninja
Phase: 1 (Plaintext Communication)
"""

import socket
import signal
import sys
import threading
from datetime import datetime
from typing import Dict
import config
import utils

# Initialize logger
logger = utils.setup_logging(__name__)


class TCPChatServer:
    """
    TCP-based chat server supporting multiple concurrent clients.
    
    Architecture:
    - Multi-threaded: Each client connection runs in its own thread
    - Maintains registry of active clients (username -> socket mapping)
    - Main thread accepts new connections
    - Worker threads handle individual client communication
    
    Attributes:
        host: IP address to bind to
        port: Port number to listen on
        sock: Main server socket (listening socket)
        clients: Dictionary mapping usernames to client sockets
        clients_lock: Thread lock for safe access to clients dictionary
        running: Flag to control server operation
    """
    
    def __init__(self, host: str = config.TCP_SERVER_HOST, port: int = config.TCP_SERVER_PORT):
        """
        Initialize the TCP server.
        
        Args:
            host: IP address to bind to
            port: Port number to listen on
        """
        self.host = host
        self.port = port
        self.sock = None
        self.clients: Dict[str, socket.socket] = {}  # username -> socket
        self.clients_lock = threading.Lock()  # Thread-safe access to clients
        self.running = False
        
        logger.info(f"TCP Server initialized for {host}:{port}")
    
    def start(self):
        """
        Start the TCP server and begin accepting connections.
        
        TCP Socket Creation Process:
        1. socket.socket(AF_INET, SOCK_STREAM) - Create TCP socket
           - AF_INET: IPv4 addressing
           - SOCK_STREAM: Stream (TCP) socket type
        2. bind() - Associate socket with address and port
        3. listen() - Mark socket as passive (ready to accept connections)
        4. accept() - Block until client connects, return new socket
        
        Key Difference from UDP:
        - TCP requires listen() and accept() for connection establishment
        - Each client gets its own dedicated socket
        - Three-way handshake happens during accept()
        """
        try:
            # Create TCP socket
            # SOCK_STREAM indicates we want a stream (TCP) socket
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # Set socket options
            # SO_REUSEADDR allows reusing the address immediately after shutdown
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # Bind socket to address and port
            self.sock.bind((self.host, self.port))
            
            # Listen for incoming connections
            # The parameter specifies the maximum number of queued connections
            # This is the backlog - connections waiting to be accept()ed
            self.sock.listen(config.TCP_MAX_CONNECTIONS)
            
            self.running = True
            logger.info(f"✓ TCP Server started on {self.host}:{self.port}")
            print(config.WELCOME_MESSAGE)
            print(f"TCP Server listening on {self.host}:{self.port}")
            print(f"Maximum queued connections: {config.TCP_MAX_CONNECTIONS}")
            print("Press Ctrl+C to shutdown gracefully\n")
            
            # Setup signal handler for graceful shutdown
            signal.signal(signal.SIGINT, self.signal_handler)
            
            # Accept connections in main thread
            self.accept_connections()
            
        except OSError as e:
            if e.errno == 48 or e.errno == 98:  # Address already in use
                logger.error(config.ERROR_PORT_IN_USE.format(port=self.port))
                print(f"\n❌ Error: {config.ERROR_PORT_IN_USE.format(port=self.port)}")
                print("Please choose a different port or stop the other process.\n")
            else:
                logger.error(f"Failed to start server: {e}")
                print(f"\n❌ Error starting server: {e}\n")
            sys.exit(1)
    
    def accept_connections(self):
        """
        Accept incoming client connections.
        
        TCP Connection Acceptance:
        - accept() blocks until a client connects
        - Returns tuple: (client_socket, client_address)
        - client_socket is a NEW socket for this specific client
        - Original socket continues listening for more connections
        - Each client connection is handled in a separate thread
        
        This is a key difference from UDP:
        - UDP: One socket handles all clients
        - TCP: One socket per client + one listening socket
        """
        while self.running:
            try:
                # Accept new connection
                # This blocks until a client connects
                # The three-way handshake (SYN, SYN-ACK, ACK) happens here
                client_socket, client_address = self.sock.accept()
                
                logger.info(f"New connection from {client_address}")
                
                # Handle client in separate thread
                # This allows multiple clients to be served simultaneously
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_address),
                    daemon=True
                )
                client_thread.start()
                
            except socket.error as e:
                if self.running:  # Only log if not shutting down
                    logger.error(f"Error accepting connection: {e}")
            except Exception as e:
                logger.error(f"Unexpected error: {e}")
    
    def handle_client(self, client_socket: socket.socket, client_address: tuple):
        """
        Handle communication with a single client.
        
        This function runs in a separate thread for each client.
        It manages the entire lifecycle of a client connection:
        1. Receive initial handshake (username)
        2. Register client
        3. Process messages in a loop
        4. Handle disconnection
        5. Cleanup resources
        
        Args:
            client_socket: Socket object for this specific client
            client_address: Tuple of (ip, port) for this client
        """
        username = None
        
        try:
            # Set timeout for receive operations
            client_socket.settimeout(config.CLIENT_SOCKET_TIMEOUT)
            
            # Receive initial message (should contain username)
            data = client_socket.recv(config.TCP_BUFFER_SIZE)
            if not data:
                logger.warning(f"Client {client_address} disconnected before sending username")
                return
            
            # Parse initial message
            message = utils.receive_message(data)
            username, timestamp, content = utils.parse_message(message)
            
            if not username:
                logger.warning(f"Invalid initial message from {client_address}")
                error_msg = utils.format_server_message("Invalid username")
                client_socket.send(utils.send_message(client_socket, error_msg))
                return
            
            # Register client
            with self.clients_lock:
                if username in self.clients:
                    # Username already taken
                    error_msg = utils.format_server_message(
                        f"Username '{username}' is already taken. Please choose another."
                    )
                    client_socket.send(utils.send_message(client_socket, error_msg))
                    return
                
                self.clients[username] = client_socket
            
            logger.info(f"Client registered: {username} from {client_address}")
            
            # Notify all clients about new user
            join_msg = utils.format_server_message(f"{username} has joined the chat!")
            self.broadcast_message(join_msg, exclude=username)
            
            # Send welcome message to new user
            welcome = utils.format_server_message(
                f"Welcome {username}! There are {len(self.clients)} user(s) online."
            )
            client_socket.send(utils.send_message(client_socket, welcome))
            
            # Main message loop for this client
            while self.running:
                # Receive data from client
                # recv() blocks until data arrives or timeout
                data = client_socket.recv(config.TCP_BUFFER_SIZE)
                
                if not data:
                    # Empty data means client disconnected
                    logger.info(f"Client {username} disconnected")
                    break
                
                # Decode and process message
                message = utils.receive_message(data)
                logger.debug(f"Received from {username}: {message}")
                
                # Parse message
                msg_username, timestamp, content = utils.parse_message(message)
                
                if not content:
                    continue
                
                # Process based on content type
                if utils.is_number(content):
                    # DATA CHECKER MODE
                    analysis = utils.analyze_number(content)
                    response = utils.format_server_message(analysis)
                    client_socket.send(utils.send_message(client_socket, response))
                    
                elif len(self.clients) == 1:
                    # ECHO MODE (only this user online)
                    echo_response = utils.get_echo_response(content)
                    response = utils.format_server_message(echo_response)
                    client_socket.send(utils.send_message(client_socket, response))
                    
                else:
                    # CHAT MODE (multiple users)
                    self.broadcast_message(message, exclude=username)
        
        except socket.timeout:
            logger.info(f"Client {username} timed out")
        except socket.error as e:
            logger.error(f"Socket error with client {username}: {e}")
        except Exception as e:
            logger.error(f"Error handling client {username}: {e}")
        
        finally:
            # Cleanup: Remove client and close socket
            if username:
                with self.clients_lock:
                    if username in self.clients:
                        del self.clients[username]
                
                # Notify others about disconnection
                leave_msg = utils.format_server_message(f"{username} has left the chat.")
                self.broadcast_message(leave_msg)
                
                logger.info(f"Client {username} removed from registry")
            
            # Close client socket
            try:
                client_socket.close()
            except:
                pass
    
    def broadcast_message(self, message: str, exclude: str = None):
        """
        Send message to all connected clients except the sender.
        
        TCP Broadcasting:
        - Send to each client's dedicated socket
        - Handle send failures gracefully (remove dead connections)
        - Thread-safe access to clients dictionary
        
        Args:
            message: Message to broadcast
            exclude: Username to exclude from broadcast
        """
        # Create list of clients to avoid modifying dict during iteration
        with self.clients_lock:
            clients_to_send = [(username, sock) for username, sock in self.clients.items() 
                              if username != exclude]
        
        # Send to each client
        for username, client_socket in clients_to_send:
            try:
                client_socket.send(utils.send_message(client_socket, message))
                logger.debug(f"Broadcast to {username}: {message[:50]}...")
            except socket.error as e:
                logger.error(f"Failed to send to {username}: {e}")
                # Remove dead connection
                with self.clients_lock:
                    if username in self.clients:
                        del self.clients[username]
    
    def signal_handler(self, signum, frame):
        """
        Handle Ctrl+C for graceful shutdown.
        
        Graceful Shutdown Process:
        1. Set running flag to False
        2. Notify all clients
        3. Close all client sockets
        4. Close listening socket
        5. Exit cleanly
        
        Args:
            signum: Signal number
            frame: Current stack frame
        """
        print("\n\n🛑 Shutdown signal received...")
        logger.info("Initiating graceful shutdown")
        
        # Notify all clients
        shutdown_msg = utils.format_server_message(
            "Server is shutting down. Goodbye!"
        )
        self.broadcast_message(shutdown_msg)
        
        # Stop the server
        self.shutdown()
    
    def shutdown(self):
        """
        Shutdown the server and cleanup resources.
        
        Cleanup Process:
        - Set running flag to False
        - Close all client sockets
        - Close listening socket
        - Clear client registry
        """
        self.running = False
        
        # Close all client connections
        with self.clients_lock:
            for username, client_socket in self.clients.items():
                try:
                    client_socket.close()
                    logger.debug(f"Closed connection for {username}")
                except:
                    pass
            self.clients.clear()
        
        # Close listening socket
        if self.sock:
            self.sock.close()
            logger.info("Listening socket closed")
        
        logger.info("TCP Server shutdown complete")
        print(config.SHUTDOWN_MESSAGE)
        sys.exit(0)


def main():
    """
    Main entry point for TCP server.
    
    Usage:
        python tcp_server.py [port]
    
    If port is not specified, uses default from config.
    """
    # Parse command line arguments
    port = config.TCP_SERVER_PORT
    
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
            if not (1024 <= port <= 65535):
                print("⚠️  Warning: Port should be between 1024-65535")
                print(f"Using port {port} anyway...\n")
        except ValueError:
            print(f"❌ Invalid port number: {sys.argv[1]}")
            print(f"Using default port {config.TCP_SERVER_PORT}\n")
            port = config.TCP_SERVER_PORT
    
    # Create and start server
    server = TCPChatServer(port=port)
    server.start()


if __name__ == "__main__":
    main()
