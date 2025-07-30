"""
Port Management Utility
Dynamic port detection and management
"""
import socket
from typing import Optional
from loguru import logger


def is_port_available(port: int, host: str = 'localhost') -> bool:
    """Check if a port is available"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            result = sock.connect_ex((host, port))
            return result != 0
    except Exception as e:
        logger.warning(f"Port check error for {port}: {e}")
        return False


def find_available_port(start_port: int = 8000, max_attempts: int = 100) -> Optional[int]:
    """Find an available port starting from start_port"""
    for port in range(start_port, start_port + max_attempts):
        if is_port_available(port):
            return port
    return None


def get_api_port() -> int:
    """Get available port for API server"""
    preferred_ports = [8001, 8000, 8002, 8003, 8080, 8081]
    
    # Try preferred ports first
    for port in preferred_ports:
        if is_port_available(port):
            logger.info(f"✅ API port selected: {port}")
            return port
    
    # Find any available port
    port = find_available_port(8000)
    if port:
        logger.info(f"✅ API port selected: {port}")
        return port
    
    # Fallback
    logger.warning("⚠️ No available port found, using 8001")
    return 8001


def get_dashboard_port() -> int:
    """Get available port for dashboard"""
    preferred_ports = [8502, 8501, 8503, 8504]
    
    # Try preferred ports first
    for port in preferred_ports:
        if is_port_available(port):
            logger.info(f"✅ Dashboard port selected: {port}")
            return port
    
    # Find any available port
    port = find_available_port(8500)
    if port:
        logger.info(f"✅ Dashboard port selected: {port}")
        return port
    
    # Fallback
    logger.warning("⚠️ No available port found, using 8502")
    return 8502


class PortManager:
    """Port management class"""
    
    def __init__(self):
        self.api_port = None
        self.dashboard_port = None
        self.allocated_ports = set()
    
    def allocate_api_port(self) -> int:
        """Allocate API port"""
        if self.api_port is None:
            self.api_port = get_api_port()
            self.allocated_ports.add(self.api_port)
        return self.api_port
    
    def allocate_dashboard_port(self) -> int:
        """Allocate dashboard port"""
        if self.dashboard_port is None:
            self.dashboard_port = get_dashboard_port()
            self.allocated_ports.add(self.dashboard_port)
        return self.dashboard_port
    
    def release_port(self, port: int):
        """Release a port"""
        self.allocated_ports.discard(port)
        if port == self.api_port:
            self.api_port = None
        if port == self.dashboard_port:
            self.dashboard_port = None
    
    def get_status(self) -> dict:
        """Get port allocation status"""
        return {
            'api_port': self.api_port,
            'dashboard_port': self.dashboard_port,
            'allocated_ports': list(self.allocated_ports)
        }


# Global port manager instance
port_manager = PortManager()
