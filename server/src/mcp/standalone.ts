#!/usr/bin/env node

/**
 * Standalone MCP Server Entry Point
 *
 * This file allows the MCP server to be run directly via npx.
 * It starts the MCP server without the full Express application.
 */

import { startMcpServer } from './server';

// Start the MCP server
startMcpServer();