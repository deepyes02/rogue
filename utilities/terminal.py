import subprocess
import tempfile
import sys
import os
import re
from typing import TypedDict, List, Annotated
from langgraph.graph import add_messages, StateGraph, END
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from utilities.agent_ui import AgentUI
from utilities.load_model import load_model


class FileManagerState(TypedDict):
    user_request: str
    current_dir: str
    target_path: str
    operation_result: str
    attempts: int
    generated_code: str
    execution_output: str
    error_output: str
    task_complete: bool
    verification_result: str
    verification_issue: str
    messages: Annotated[List, add_messages]


ui = AgentUI()
console = ui.console
llm = load_model()


# ========== Code Execution ==========
def execute_python_code(code: str) -> tuple[str, str]:
    """Execute Python code and return output and error"""
    pattern = r"```(?:python)?\n(.*?)```"
    match = re.search(pattern, code, re.DOTALL)
    if match:
        code = match.group(1).strip()
    else:
        code = code.strip("`")

    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(code)
            f.flush()
            temp_path = f.name
            result = subprocess.run(
                [sys.executable, temp_path], capture_output=True, text=True, timeout=60
            )
            return result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return "", "Execution timeout (60 seconds)"
    except Exception as e:
        return "", str(e)
    finally:
        os.unlink(temp_path)


# ========== LangGraph Nodes ==========
def code_generator_node(state: FileManagerState) -> FileManagerState:
    """Generate Python code to satisfy the user request"""
    attempts = state.get("attempts", 0)

    ui.print_header("CODE GENERATION", attempt=attempts + 1)
    ui.print_step(f"User Request: {state.get('user_request')[:80]}...", "🎯")

    context = ""
    if attempts > 0:
        context = f"""
        Previous attempt #{attempts} FAILED.
        Generated code: {state.get("generated_code", "")[:500]}
        Execution output: {state.get("execution_output", "")[:500]}
        Verification: {state.get("verification_result", "")}
        
        CRITICAL: The previous attempt did NOT satisfy the user request.
        Please fix the issues and generate CORRECT code.
        """

    system_prompt = f"""
    You are a Python code generator for file system operations.
    Generate ONLY raw Python code. No explanations, no markdown blocks.
    Code must be executable and correct.
    Use standard libraries (os, shutil, pathlib, glob, etc.).

    Current directory: {state.get("current_dir", os.getcwd())}
    User request: {state.get("user_request")}
    {context}

    CRITICAL RULES:
    - Handle errors with try/except
    - Print confirmation messages for each action
    - Print the final result so it can be verified
    - DO NOT print huge amounts of data (use file output instead)
    - Make sure the code ACTUALLY DOES what the user asked
    """

    with ui.create_progress() as progress:
        task = progress.add_task("[cyan]🤖 Generating code...", total=1)
        response = llm.invoke(
            [
                SystemMessage(content=system_prompt),
                HumanMessage(content="Generate code for: " + state["user_request"]),
            ]
        ).content
        progress.update(task, completed=1)

    ui.print_code(response)

    return {
        **state,
        "generated_code": response,
        "attempts": attempts + 1,
        "messages": state.get("messages", [])
        + [AIMessage(content=f"Generated attempt {attempts + 1}")],
    }


def code_executor_node(state: FileManagerState) -> FileManagerState:
    """Execute the generated code"""
    generated_code = state.get("generated_code", "")

    if not generated_code:
        ui.print_error("No code to execute")
        return {
            **state,
            "execution_output": "No code to execute",
            "task_complete": False,
        }

    ui.print_step("Running generated code...", "🏃")

    with ui.create_progress() as progress:
        task = progress.add_task("[green]⚙️ Executing...[/green]", total=1)
        stdout, stderr = execute_python_code(generated_code)
        progress.update(task, completed=1)

    output = stdout if stdout else stderr
    error = stderr if stderr else ""

    # Truncate to prevent token explosion
    MAX_LENGTH = 10000
    if len(output) > MAX_LENGTH:
        output = (
            output[:MAX_LENGTH]
            + f"\n\n... [TRUNCATED - original length: {len(output)} chars]"
        )

    if output:
        ui.print_output(output)
    if error:
        ui.print_error(f"Execution produced errors:\n{error[:500]}")
    else:
        ui.print_success("Task completed without errors.")

    return {
        **state,
        "execution_output": output,
        "error_output": error,
        "operation_result": output if not error else f"Error: {error}",
    }


def verifier_node(state: FileManagerState) -> FileManagerState:
    """Verify if the result matches the user request"""
    ui.print_step("Verifying results...", "🔍")

    verification_prompt = f"""
    User request: {state.get("user_request")}
    Code executed: {state.get("generated_code")[:2000]}
    Output: {state.get("execution_output", "")[:2000]}
    Error: {state.get("error_output", "")[:500]}

    Answer these questions:
    1. Was the operation successful? (yes/no)
    2. Does the output match what the user asked for? (yes/no)
    3. If not, what's missing or wrong?
    4. Does your answer contains an software engineer level analyis of the given task ? 
    
    Format your response EXACTLY as:
    SUCCESS: yes/no
    MATCH: yes/no
    ISSUE: [description if any]
    """

    with ui.create_progress() as progress:
        task = progress.add_task("[magenta]🔍 Analyzing results...[/magenta]", total=1)
        response = llm.invoke([HumanMessage(content=verification_prompt)]).content
        progress.update(task, completed=1)

    response_lower = response.lower()
    success = "success: yes" in response_lower
    match = "match: yes" in response_lower
    issue = ""
    for line in response.split("\n"):
        if line.lower().startswith("issue:"):
            issue = line[6:].strip()
            break

    ui.print_verification(success, match, issue)

    if success and match:
        ui.print_success("Verification PASSED! Task completed successfully.")
    else:
        ui.print_error(
            f"Verification FAILED: {issue if issue else 'Results do not match request'}"
        )

    return {
        **state,
        "verification_result": response,
        "task_complete": success and match,
        "verification_issue": issue,
    }


def summarizer_node(state: FileManagerState) -> FileManagerState:
    """Provide the final answer to the user"""
    ui.print_header("FINAL RESULT")
    if state.get("task_complete"):
        system_prompt = (
            "You are a helpful assistant summarizing a successful file operation."
        )
        summary_prompt = f"""
        User asked: {state.get("user_request")}
        
        Operation succeeded after {state.get("attempts")} attempt(s).
        Execution output: {state.get("execution_output", "")[:500]}
        Provide a clear, friendly completion message to the user.
        Include what was done and the result.
        """
    else:
        system_prompt = "You are a helpful assistant explaining what went wrong."
        summary_prompt = f"""
        User asked: {state.get("user_request")}
        Operation FAILED after {state.get("attempts")} attempts.
        Issue identified: {state.get("verification_issue", "Unknown")}
        Last output: {state.get("execution_output", "")[:500]}
        Explain what went wrong and suggest alternative approaches.
        """
    with ui.create_progress() as progress:
        task = progress.add_task("[cyan]✍️ Generating final response...[/cyan]", total=1)
        response = llm.invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=summary_prompt)]
        )
        progress.update(task, completed=1)

    ui.show_final_result(
        success=state.get("task_complete", False),
        message=response.content,
        attempts=state.get("attempts", 0),
    )

    return {
        **state,
        "messages": state.get("messages", []) + [AIMessage(content=response.content)],
    }


def should_continue(state: FileManagerState) -> str:
    """Determine whether to continue or retry"""
    task_complete = state.get("task_complete", False)
    attempts = state.get("attempts", 0)
    max_attempts = 3

    if task_complete:
        ui.print_info("Task verification passed - proceeding to summary")
        return "summarize"
    elif attempts >= max_attempts:
        ui.print_warning(f"Maximum attempts ({max_attempts}) reached - giving up")
        return "summarize"
    else:
        remaining = max_attempts - attempts
        ui.print_info(
            f"Retrying... ({remaining} more attempt{'s' if remaining != 1 else ''} remaining)"
        )
        return "retry"


# ========== Build Graph ==========
def build_file_manager_agent():
    workflow = StateGraph(FileManagerState)
    workflow.add_node("generator", code_generator_node)
    workflow.add_node("execute", code_executor_node)
    workflow.add_node("verify", verifier_node)
    workflow.add_node("summarize", summarizer_node)

    workflow.set_entry_point("generator")
    workflow.add_edge("generator", "execute")
    workflow.add_edge("execute", "verify")
    workflow.add_conditional_edges(
        "verify", should_continue, {"retry": "generator", "summarize": "summarize"}
    )
    workflow.add_edge("summarize", END)
    return workflow.compile()


# ========== Main ==========
if __name__ == "__main__":
    ui.show_banner()

    # Get user input with nice prompt
    user_input = ui.get_user_input()

    # Confirm dangerous operations
    dangerous_keywords = ["delete", "remove", "rm", "unlink", "rmdir"]
    if any(keyword in user_input.lower() for keyword in dangerous_keywords):
        if not ui.confirm_action("This operation may delete files"):
            console.print("[yellow]Operation cancelled by user[/yellow]")
            sys.exit(0)

    # Run the agent
    agent = build_file_manager_agent()

    console.print("\n[bold cyan]🚀 Starting autonomous agent...[/bold cyan]\n")

    result = agent.invoke(
        {
            "user_request": user_input,
            "current_dir": os.path.expanduser("~/Desktop"),
            "attempts": 0,
            "task_complete": False,
            "messages": [],
        }
    )

    console.print("\n[bold green]✨ Agent execution complete[/bold green]")
