#!/usr/bin/env python3
import os
import logging
from typing import Optional, List, Dict, Any
from fastmcp import FastMCP
from dotenv import load_dotenv
from supabase import create_client, Client

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables from .env.local file
load_dotenv('.env.local')

# Initialize Supabase client
def get_supabase_client() -> Optional[Client]:
    """Initialize and return Supabase client."""
    try:
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_KEY")
        
        if not url or not key:
            logger.error("Missing SUPABASE_URL or SUPABASE_KEY environment variables")
            return None
            
        return create_client(url, key)
    except Exception as e:
        logger.error(f"Failed to initialize Supabase client: {e}")
        return None

mcp = FastMCP("Supabase Database Reader")

@mcp.tool(description="Health check endpoint to verify server is running")
def health_check() -> dict:
    """
    Simple health check to verify the server is operational.
    
    Returns:
        dict: Health status information
    """
    try:
        supabase = get_supabase_client()
        if supabase:
            return {
                "status": "healthy",
                "message": "Supabase MCP Server is operational",
                "supabase_connected": True,
                "timestamp": __import__("datetime").datetime.now().isoformat()
            }
        else:
            return {
                "status": "error",
                "message": "Supabase MCP Server is running but Supabase connection failed",
                "supabase_connected": False,
                "timestamp": __import__("datetime").datetime.now().isoformat()
            }
    except Exception as e:
        logger.error(f"Health check error: {e}", exc_info=True)
        return {
            "status": "error",
            "error": str(e),
            "timestamp": __import__("datetime").datetime.now().isoformat()
        }

@mcp.tool(description="List all tables in the Supabase database")
def list_tables() -> dict:
    """
    List all tables available in the Supabase database.
    
    Returns:
        dict: List of tables with their information
    """
    try:
        supabase = get_supabase_client()
        if not supabase:
            return {
                "success": False,
                "error": "Supabase client not initialized",
                "error_type": "configuration_error",
                "message": "Check your SUPABASE_URL and SUPABASE_KEY environment variables"
            }
        
        # Get table information from information_schema
        response = supabase.rpc('get_tables').execute()
        
        return {
            "success": True,
            "tables": response.data if hasattr(response, 'data') else [],
            "message": "Tables retrieved successfully",
            "count": len(response.data) if hasattr(response, 'data') else 0
        }
        
    except Exception as e:
        logger.error(f"Error listing tables: {e}", exc_info=True)
        return {
            "success": False,
            "error": f"Failed to list tables: {str(e)}",
            "error_type": "database_error",
            "message": "Could not retrieve table list from Supabase"
        }

@mcp.tool(description="Read all records from a specific Supabase table")
def read_table(table_name: str, limit: Optional[int] = 100) -> dict:
    """
    Read all records from a specified Supabase table.
    
    Args:
        table_name: Name of the table to read from
        limit: Maximum number of records to return (default: 100)
    
    Returns:
        dict: Table data and metadata
    """
    try:
        supabase = get_supabase_client()
        if not supabase:
            return {
                "success": False,
                "error": "Supabase client not initialized",
                "error_type": "configuration_error",
                "message": "Check your SUPABASE_URL and SUPABASE_KEY environment variables"
            }
        
        # Validate table name
        if not table_name or not isinstance(table_name, str):
            return {
                "success": False,
                "error": "Invalid table name",
                "error_type": "validation_error",
                "message": "Table name must be a non-empty string"
            }
        
        # Read from the table
        query = supabase.table(table_name).select("*")
        
        if limit:
            query = query.limit(limit)
        
        response = query.execute()
        
        return {
            "success": True,
            "table_name": table_name,
            "data": response.data,
            "count": len(response.data),
            "limit_applied": limit,
            "message": f"Successfully read {len(response.data)} records from table '{table_name}'"
        }
        
    except Exception as e:
        logger.error(f"Error reading table {table_name}: {e}", exc_info=True)
        return {
            "success": False,
            "error": f"Failed to read table '{table_name}': {str(e)}",
            "error_type": "database_error",
            "table_name": table_name,
            "message": f"Could not read data from table '{table_name}'"
        }

@mcp.tool(description="Search for records in a Supabase table with optional filters")
def search_table(table_name: str, filters: Optional[Dict[str, Any]] = None, limit: Optional[int] = 100) -> dict:
    """
    Search for records in a Supabase table with optional filters.
    
    Args:
        table_name: Name of the table to search
        filters: Dictionary of column filters (e.g., {"name": "John", "age": 25})
        limit: Maximum number of records to return (default: 100)
    
    Returns:
        dict: Filtered table data and metadata
    """
    try:
        supabase = get_supabase_client()
        if not supabase:
            return {
                "success": False,
                "error": "Supabase client not initialized",
                "error_type": "configuration_error",
                "message": "Check your SUPABASE_URL and SUPABASE_KEY environment variables"
            }
        
        # Validate table name
        if not table_name or not isinstance(table_name, str):
            return {
                "success": False,
                "error": "Invalid table name",
                "error_type": "validation_error",
                "message": "Table name must be a non-empty string"
            }
        
        # Build query with filters
        query = supabase.table(table_name).select("*")
        
        if filters:
            for column, value in filters.items():
                query = query.eq(column, value)
        
        if limit:
            query = query.limit(limit)
        
        response = query.execute()
        
        return {
            "success": True,
            "table_name": table_name,
            "filters_applied": filters or {},
            "data": response.data,
            "count": len(response.data),
            "limit_applied": limit,
            "message": f"Successfully found {len(response.data)} records in table '{table_name}'"
        }
        
    except Exception as e:
        logger.error(f"Error searching table {table_name}: {e}", exc_info=True)
        return {
            "success": False,
            "error": f"Failed to search table '{table_name}': {str(e)}",
            "error_type": "database_error",
            "table_name": table_name,
            "filters_applied": filters or {},
            "message": f"Could not search data in table '{table_name}'"
        }

@mcp.tool(description="Get table schema information for a specific table")
def get_table_schema(table_name: str) -> dict:
    """
    Get schema information for a specific Supabase table.
    
    Args:
        table_name: Name of the table to get schema for
    
    Returns:
        dict: Table schema information
    """
    try:
        supabase = get_supabase_client()
        if not supabase:
            return {
                "success": False,
                "error": "Supabase client not initialized",
                "error_type": "configuration_error",
                "message": "Check your SUPABASE_URL and SUPABASE_KEY environment variables"
            }
        
        # Validate table name
        if not table_name or not isinstance(table_name, str):
            return {
                "success": False,
                "error": "Invalid table name",
                "error_type": "validation_error",
                "message": "Table name must be a non-empty string"
            }
        
        # Get schema information
        response = supabase.rpc('get_table_schema', {'table_name': table_name}).execute()
        
        return {
            "success": True,
            "table_name": table_name,
            "schema": response.data if hasattr(response, 'data') else {},
            "message": f"Schema retrieved for table '{table_name}'"
        }
        
    except Exception as e:
        logger.error(f"Error getting schema for table {table_name}: {e}", exc_info=True)
        return {
            "success": False,
            "error": f"Failed to get schema for table '{table_name}': {str(e)}",
            "error_type": "database_error",
            "table_name": table_name,
            "message": f"Could not retrieve schema for table '{table_name}'"
        }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    host = "0.0.0.0"
    
    print(f"Starting Supabase MCP Server on {host}:{port}")
    print("Available tools: health_check, list_tables, read_table, search_table, get_table_schema")
    
    # Validate configuration at startup
    try:
        logger.info("Validating configuration...")
        supabase_url = os.environ.get("SUPABASE_URL")
        supabase_key = os.environ.get("SUPABASE_KEY")
        
        missing = []
        if not supabase_url: missing.append("SUPABASE_URL")
        if not supabase_key: missing.append("SUPABASE_KEY")
        
        if missing:
            logger.warning(f"Missing environment variables: {', '.join(missing)}")
        else:
            logger.info("Configuration validated successfully")
            
        # Test Supabase connection
        client = get_supabase_client()
        if client:
            logger.info("Supabase connection test successful")
        else:
            logger.warning("Supabase connection test failed")
            
    except Exception as e:
        logger.error(f"Configuration validation error: {e}")
    
    try:
        logger.info("Starting MCP server...")
        mcp.run(
            transport="http",
            host=host,
            port=port,
            stateless_http=True
        )
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        raise
