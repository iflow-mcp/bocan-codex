#!/usr/bin/env python3
"""
Test script for HTTP-based MCP server
"""

import requests
import json
import time
import subprocess
import signal
import sys

# Test configuration
MCP_URL = "http://localhost:3003"
MCP_ENDPOINT = f"{MCP_URL}/mcp"

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{MCP_URL}/health", timeout=5)
        print(f"✓ Health check: {response.status_code}")
        print(f"  Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return False

def test_initialize():
    """Test MCP initialize"""
    try:
        payload = {
            "jsonrpc": "2.0",
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            },
            "id": 1
        }
        
        response = requests.post(
            MCP_ENDPOINT,
            json=payload,
            headers={"Accept": "application/json, text/event-stream"},
            timeout=10
        )
        print(f"✓ Initialize: {response.status_code}")
        
        if response.status_code == 200:
            session_id = response.headers.get('Mcp-Session-Id')
            print(f"  Session ID: {session_id}")
            return session_id
        else:
            print(f"  Response: {response.text}")
            return None
    except Exception as e:
        print(f"✗ Initialize failed: {e}")
        return None

def test_list_tools(session_id):
    """Test tools/list"""
    try:
        headers = {
            "Mcp-Session-Id": session_id,
            "Accept": "application/json, text/event-stream"
        }
        
        payload = {
            "jsonrpc": "2.0",
            "method": "tools/list",
            "id": 2
        }
        
        response = requests.post(MCP_ENDPOINT, json=payload, headers=headers, timeout=10)
        print(f"✓ List tools: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if 'result' in result and 'tools' in result['result']:
                tools = result['result']['tools']
                print(f"  Found {len(tools)} tools:")
                for tool in tools:
                    print(f"    - {tool['name']}: {tool.get('description', 'No description')[:60]}...")
                return len(tools)
        else:
            print(f"  Response: {response.text}")
        
        return 0
    except Exception as e:
        print(f"✗ List tools failed: {e}")
        return 0

def main():
    print("Testing MCP HTTP Server...")
    print("=" * 60)
    
    # Start the MCP server
    print("\n1. Starting MCP server...")
    server_process = subprocess.Popen(
        ["node", "dist/mcp/standalone.js"],
        cwd="/app/auto-mcp-upload/data/27703/server",
        env={"MCP_PORT": "3003"},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    # Wait for server to start
    time.sleep(3)
    
    try:
        # Test health
        print("\n2. Testing health endpoint...")
        if not test_health():
            return False
        
        # Test initialize
        print("\n3. Testing initialize...")
        session_id = test_initialize()
        if not session_id:
            return False
        
        # Test list tools
        print("\n4. Testing tools/list...")
        tool_count = test_list_tools(session_id)
        
        if tool_count > 0:
            print(f"\n✓ SUCCESS: MCP server is working correctly!")
            print(f"  Total tools available: {tool_count}")
            return True
        else:
            print(f"\n✗ FAILED: No tools found")
            return False
            
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        return False
    finally:
        # Cleanup
        print("\n5. Cleaning up...")
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server_process.kill()
        print("  Server stopped")

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)