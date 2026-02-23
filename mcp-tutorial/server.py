from mcp.server.fastmcp import FastMCP
# 1. Initialize the FastMCP server with a descriptive name
mcp = FastMCP("LocalTaskManager")
# 2. Set up a simple in-memory database
# In a real-world scenario, you'd replace this with SQLite or PostgreSQL.
tasks = []
current_id = 1
# 3. Define our first Tool: Adding a task
@mcp.tool()
def add_task(title: str, description: str = "") -> str:
    """
    Add a new task to the user's task list.
    The AI will read this docstring to understand what the tool does.
    """
    global current_id
    tasks.append({
        "id": current_id,
        "title": title,
        "description": description,
        "status": "pending"
    })
    current_id += 1
    return f"Success! Task '{title}' was added to the tracker."
# 4. Define our second Tool: Listing pending tasks
@mcp.tool()
def get_pending_tasks() -> str:
    """Retrieve all pending tasks so the user knows what to do next."""
    pending = [t for t in tasks if t["status"] == "pending"]
    
    if not pending:
        return "You're all caught up! No pending tasks right now."
    
    output = "Here are your pending tasks:\n"
    for t in pending:
        output += f"- [ID: {t['id']}] {t['title']} (Details: {t['description']})\n"
        
    return output
# 5. Run the server
if __name__ == "__main__":
    # We use "stdio" transport. This means the AI client will communicate
    # with this Python script via standard input and output streams.
    mcp.run(transport="stdio")