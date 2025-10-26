# Supabase Database Reader MCP Server

A [FastMCP](https://github.com/jlowin/fastmcp) server that integrates with [Supabase](https://supabase.com) to read and query database tables. This server provides tools to list tables, read data, search with filters, and get table schemas.

## Features

- **List Tables**: Get all available tables in your Supabase database
- **Read Table Data**: Read all records from any table with optional limits
- **Search with Filters**: Query tables with specific column filters
- **Table Schema**: Get detailed schema information for any table
- **Health Check**: Verify server and Supabase connection status
- **MCP Integration**: Connect to Poke or other MCP clients for database operations

## Setup

### Prerequisites

- Python 3.8+
- Supabase project with database tables
- Supabase URL and API key

### Environment Variables

Create a `.env.local` file (for local development) or configure these in your deployment:

```bash
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key_here
```

**Getting Supabase Credentials:**

1. Go to your [Supabase Dashboard](https://supabase.com/dashboard)
2. Select your project
3. Go to Settings → API
4. Copy your Project URL (`SUPABASE_URL`)
5. Copy your `anon` public key (`SUPABASE_KEY`)

### Local Development

```bash
git clone <your-repo-url>
cd readDatabase
pip install -r requirements.txt
```

### Test Locally

```bash
python src/server.py
# then in another terminal run:
npx @modelcontextprotocol/inspector
```

Open http://localhost:3000 and connect to `http://localhost:8000/mcp` using "Streamable HTTP" transport.

## Available Tools

### `health_check`

Verify the server is operational and Supabase connection status.

**Parameters:** None

**Response:**
```json
{
  "status": "healthy",
  "message": "Supabase MCP Server is operational",
  "supabase_connected": true,
  "timestamp": "2024-01-01T10:00:00Z"
}
```

### `list_tables`

List all tables available in the Supabase database.

**Parameters:** None

**Response:**
```json
{
  "success": true,
  "tables": ["users", "products", "orders"],
  "message": "Tables retrieved successfully",
  "count": 3
}
```

### `read_table`

Read all records from a specified table.

**Parameters:**
- `table_name` (required): Name of the table to read from
- `limit` (optional): Maximum number of records to return (default: 100)

**Example:**
```json
{
  "table_name": "users",
  "limit": 50
}
```

**Response:**
```json
{
  "success": true,
  "table_name": "users",
  "data": [
    {"id": 1, "name": "John Doe", "email": "john@example.com"},
    {"id": 2, "name": "Jane Smith", "email": "jane@example.com"}
  ],
  "count": 2,
  "limit_applied": 50,
  "message": "Successfully read 2 records from table 'users'"
}
```

### `search_table`

Search for records in a table with optional filters.

**Parameters:**
- `table_name` (required): Name of the table to search
- `filters` (optional): Dictionary of column filters
- `limit` (optional): Maximum number of records to return (default: 100)

**Example:**
```json
{
  "table_name": "users",
  "filters": {"name": "John", "age": 25},
  "limit": 10
}
```

**Response:**
```json
{
  "success": true,
  "table_name": "users",
  "filters_applied": {"name": "John", "age": 25},
  "data": [
    {"id": 1, "name": "John", "age": 25, "email": "john@example.com"}
  ],
  "count": 1,
  "limit_applied": 10,
  "message": "Successfully found 1 records in table 'users'"
}
```

### `get_table_schema`

Get schema information for a specific table.

**Parameters:**
- `table_name` (required): Name of the table to get schema for

**Example:**
```json
{
  "table_name": "users"
}
```

**Response:**
```json
{
  "success": true,
  "table_name": "users",
  "schema": {
    "columns": [
      {"name": "id", "type": "bigint", "nullable": false},
      {"name": "name", "type": "text", "nullable": true},
      {"name": "email", "type": "text", "nullable": true}
    ]
  },
  "message": "Schema retrieved for table 'users'"
}
```

## Deployment

### Option 1: One-Click Deploy to Render

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/your-username/readDatabase)

### Option 2: Manual Deployment

1. **Set Environment Variables** in your deployment platform:
   - `SUPABASE_URL`: Your Supabase project URL
   - `SUPABASE_KEY`: Your Supabase anon key

2. **Deploy the application** with the following settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python src/server.py`
   - Port: `8000`

### Render CLI Deployment

```bash
# Install Render CLI
brew install render

# Login to Render
render login

# Deploy
render deploy

# Set environment variables
render services env set --service-id <SERVICE_ID> --key SUPABASE_URL --value https://your-project.supabase.co
render services env set --service-id <SERVICE_ID> --key SUPABASE_KEY --value your_supabase_anon_key_here
```

## Poke Integration

You can connect your MCP server to Poke at [poke.com/settings/connections](https://poke.com/settings/connections).

### Example Usage in Poke

**List all tables:**
```
Tell the subagent to use the "Supabase Database" integration's "list_tables" tool
```

**Read user data:**
```
Tell the subagent to use the "Supabase Database" integration's "read_table" tool to read the "users" table
```

**Search for specific users:**
```
Tell the subagent to use the "Supabase Database" integration's "search_table" tool to find users where name equals "John"
```

**Get table schema:**
```
Tell the subagent to use the "Supabase Database" integration's "get_table_schema" tool to get the schema for the "products" table
```

## Troubleshooting

### Common Issues

1. **"Supabase client not initialized" error:**
   - Ensure `.env.local` file exists with `SUPABASE_URL` and `SUPABASE_KEY`
   - Check that your Supabase credentials are correct
   - Verify your Supabase project is active

2. **"Table not found" error:**
   - Use `list_tables` to see available tables
   - Check table name spelling and case sensitivity
   - Ensure the table exists in your Supabase database

3. **"Permission denied" error:**
   - Check your Supabase RLS (Row Level Security) policies
   - Ensure your API key has the necessary permissions
   - Verify the table is accessible with your current credentials

4. **Connection timeout:**
   - Check your internet connection
   - Verify Supabase service status
   - Ensure your Supabase URL is correct

### Error Response Format

All tools return consistent error responses:

```json
{
  "success": false,
  "error": "Detailed error message",
  "error_type": "database_error|configuration_error|validation_error",
  "message": "Human-readable error description",
  "suggestion": "Recommended action to resolve the issue"
}
```

## Security Notes

- **API Key Security**: Never commit your `.env.local` file to version control
- **Row Level Security**: Configure RLS policies in Supabase to control data access
- **Network Security**: Use HTTPS in production environments
- **Access Control**: Limit API key permissions to only what's needed

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - see LICENSE file for details.
