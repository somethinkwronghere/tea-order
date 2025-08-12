#!/usr/bin/env python3
"""
Test connection and menu updates
"""

import socket
import json
import time

def test_computer_list():
    """Test getting computer list from server"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('192.168.1.107', 12345))
        
        # Send request
        sock.send("GET_COMPUTER_LIST".encode('utf-8'))
        
        # Receive response
        response = sock.recv(4096).decode('utf-8')
        print(f"Raw response: {response}")
        
        # Parse JSON
        computers = json.loads(response)
        print(f"Parsed computers: {computers}")
        print(f"Computer count: {len(computers)}")
        
        sock.close()
        return True
        
    except Exception as e:
        print(f"Error testing computer list: {e}")
        return False

def test_menu_broadcast():
    """Test menu broadcast by listening"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('192.168.1.107', 12345))
        
        # Send listen request
        sock.send("LISTEN:TEST_CLIENT".encode('utf-8'))
        print("Listening for menu updates...")
        
        # Listen for 10 seconds
        sock.settimeout(10)
        
        while True:
            try:
                data = sock.recv(4096).decode('utf-8')
                if data:
                    print(f"Received: {data}")
                    if "UPDATE_MENU" in data:
                        print("Menu update received!")
                        break
            except socket.timeout:
                print("No menu update received in 10 seconds")
                break
        
        sock.close()
        return True
        
    except Exception as e:
        print(f"Error testing menu broadcast: {e}")
        return False

if __name__ == "__main__":
    print("=== Testing Connection ===")
    
    print("\n1. Testing computer list...")
    test_computer_list()
    
    print("\n2. Testing menu broadcast...")
    print("Now go to server admin panel and add a new menu item...")
    test_menu_broadcast()
    
    print("\nTest completed!")