from rich.console import Console
from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    TimeElapsedColumn,
)
from rich.panel import Panel
from rich.table import Table
from rich.syntax import Syntax

from rich.prompt import Prompt, Confirm
from rich import box


# ========== Rich UI Manager ==========
class AgentUI:
    def __init__(self):
        self.console = Console()
        self.current_step = ""

    def show_banner(self):
        """Display welcome banner"""
        banner = Panel(
            "[bold cyan]🤖 AUTONOMOUS FILE MANAGER AGENT[/bold cyan]\n\n"
            "[dim]Powered by LangGraph + AI - Your digital file assistant[/dim]\n\n"
            "[bold]Capabilities:[/bold]\n"
            "  • 📁 Create, read, update, delete files\n"
            "  • 📂 Create, move, copy directories\n"
            "  • 🔍 List and search for files\n"
            "  • ⚡ Execute Python code to accomplish complex tasks\n\n"
            "[bold yellow]⚠️  Warning:[/bold yellow] Be careful with destructive operations (delete, remove)",
            title="[bold]Welcome[/bold]",
            border_style="cyan",
            box=box.DOUBLE_EDGE,
            padding=(1, 2),
        )
        self.console.print(banner)

    def print_header(self, text: str, attempt: int = None):
        """Print a section header"""
        if attempt:
            header = f"🔧 {text} - Attempt {attempt}"
        else:
            header = f"🔧 {text}"
        self.console.rule(f"[bold blue]{header}[/bold blue]")

    def print_step(self, step: str, emoji: str = "▶"):
        """Print a progress step"""
        self.console.print(f"\n[cyan]{emoji}[/cyan] [yellow]{step}[/yellow]")

    def print_success(self, msg: str):
        """Print success message"""
        self.console.print(f"\n[bold green]✅ {msg}[/bold green]")

    def print_error(self, msg: str):
        """Print error message"""
        self.console.print(f"\n[bold red]❌ {msg}[/bold red]")

    def print_warning(self, msg: str):
        """Print warning message"""
        self.console.print(f"\n[bold yellow]⚠️ {msg}[/bold yellow]")

    def print_info(self, msg: str):
        """Print info message"""
        self.console.print(f"\n[dim]ℹ️ {msg}[/dim]")

    def print_code(self, code: str, max_lines: int = 10):
        """Pretty print generated code with syntax highlighting"""
        lines = code.split("\n")
        if len(lines) > max_lines:
            code = (
                "\n".join(lines[:max_lines])
                + f"\n\n[dim]... ({len(lines) - max_lines} more lines)[/dim]"
            )

        syntax = Syntax(
            code, "python", theme="monokai", line_numbers=True, word_wrap=True
        )
        panel = Panel(
            syntax,
            title="[bold]📝 Generated Code[/bold]",
            border_style="blue",
            padding=(0, 1),
        )
        self.console.print(panel)

    def print_output(self, output: str, max_lines: int = 25):
        """Pretty print execution output"""
        if not output or output.strip() == "":
            self.console.print(
                Panel(
                    "[dim]No output generated[/dim]",
                    title="💬 Output",
                    border_style="green",
                )
            )
            return

        lines = output.split("\n")
        if len(lines) > max_lines:
            output = (
                "\n".join(lines[:max_lines])
                + f"\n\n[dim]... ({len(lines) - max_lines} more lines)[/dim]"
            )

        panel = Panel(
            output,
            title="[bold]💬 Execution Output[/bold]",
            border_style="green",
            padding=(0, 1),
        )
        self.console.print(panel)

    def print_verification(self, success: bool, match: bool, issue: str):
        """Print verification results"""
        table = Table(
            title="🔍 Verification Results", box=box.ROUNDED, title_style="bold"
        )
        table.add_column("Check", style="cyan", width=15)
        table.add_column("Status", width=15)
        table.add_column("Details", style="dim")

        table.add_row(
            "Operation",
            "[green]✓ SUCCESS[/green]" if success else "[red]✗ FAILED[/red]",
            "",
        )
        table.add_row(
            "Match Request", "[green]✓ YES[/green]" if match else "[red]✗ NO[/red]", ""
        )
        if issue:
            table.add_row("Issue", "[yellow]⚠️[/yellow]", issue[:50])

        self.console.print(table)

    def create_progress(self, description: str = "Processing"):
        """Create a progress context manager"""
        return Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TimeElapsedColumn(),
            console=self.console,
            transient=False,
        )

    def show_final_result(self, success: bool, message: str, attempts: int):
        """Show final result panel"""
        if success:
            panel = Panel(
                f"[bold green]✅ SUCCESS[/bold green]\n\n{message}\n\n[dim]Completed in {attempts} attempt(s)[/dim]",
                title="[bold]🎉 FINAL RESULT[/bold]",
                border_style="green",
                box=box.HEAVY,
                padding=(1, 2),
            )
        else:
            panel = Panel(
                f"[bold red]❌ FAILED[/bold red]\n\n{message}\n\n[dim]Failed after {attempts} attempts[/dim]",
                title="[bold]⚠️ FINAL RESULT[/bold]",
                border_style="red",
                box=box.HEAVY,
                padding=(1, 2),
            )
        self.console.print(panel)

    def get_user_input(self) -> str:
        """Get user input with nice prompt"""
        self.console.print("\n[bold cyan]🦧 How may I help you?[/bold cyan]")
        return Prompt.ask("➡ ")

    def confirm_action(self, action: str) -> bool:
        """Ask for confirmation before dangerous operations"""
        return Confirm.ask(f"[yellow]⚠️ {action} may be destructive. Proceed?[/yellow]")
