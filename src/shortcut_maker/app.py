"""Chat-style TUI application for creating shortcuts."""

from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import VerticalScroll, Container
from textual.widgets import Header, Footer, Input, Static
from textual.binding import Binding
from rich.text import Text

from shortcut_maker.parser import parse_paths
from shortcut_maker.shortcuts import create_shortcut, ShortcutStatus
from shortcut_maker.detector import get_platform_info


class ChatMessage(Static):
    """A chat message widget."""
    
    def __init__(self, content: str, is_user: bool = False, **kwargs):
        """Initialize chat message.
        
        Args:
            content: The message text
            is_user: True if user message, False if system message
        """
        super().__init__(**kwargs)
        self.content = content
        self.is_user = is_user
        
    def on_mount(self) -> None:
        """Style the message when mounted."""
        if self.is_user:
            # User messages: cyan with > prefix
            self.update(f"[cyan]>[/cyan] [bold cyan]{self.content}[/bold cyan]")
        else:
            # System messages: white
            self.update(f"[white]{self.content}[/white]")


class ShortcutMakerApp(App):
    """Chat-style TUI application for creating shortcuts."""
    
    CSS = """
    Screen {
        background: $surface;
    }
    
    #chat-view {
        height: 1fr;
        background: $surface;
        padding: 1;
    }
    
    ChatMessage {
        margin: 0 0 1 0;
        padding: 0;
    }
    
    Input {
        dock: bottom;
        background: $boost;
        border: tall $primary;
        margin: 1 0;
        padding: 0 1;
    }
    
    .path {
        color: $success;
    }
    
    .file {
        color: $accent;
    }
    
    .error {
        color: $error;
    }
    
    .success {
        color: $success;
    }
    
    .warning {
        color: $warning;
    }
    
    .info {
        color: $primary;
    }
    """
    
    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit", show=True),
        Binding("ctrl+d", "quit", "Quit", show=False),
    ]
    
    TITLE = "Shortcut Maker"
    SUB_TITLE = "Create cross-platform shortcuts"
    
    def __init__(self):
        super().__init__()
        self.state = "waiting_paths"  # States: waiting_paths, processing
        self.parsed_paths = []
        self.current_path_index = 0
        
    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header()
        with VerticalScroll(id="chat-view"):
            yield ChatMessage(self._get_welcome_message(), is_user=False)
            yield ChatMessage(self._get_prompt_message(), is_user=False)
        yield Input(placeholder="Enter paths here...", id="user-input")
        yield Footer()
    
    def _get_welcome_message(self) -> str:
        """Get welcome message with platform info."""
        info = get_platform_info()
        return (
            f"[bold]Welcome to Shortcut Maker![/bold]\n"
            f"[dim]Platform: {info.os_type.value} | Shell: {info.shell_type.value}[/dim]\n"
        )
    
    def _get_prompt_message(self) -> str:
        """Get path input prompt."""
        return (
            "Please enter the paths to files or folders you want to create shortcuts for.\n"
            "Supported formats:\n"
            "  • [cyan]\"/path/one\", \"/path/two\"[/cyan]\n"
            "  • [cyan][\"/path/one\", \"/path/two\"][/cyan]\n"
            "  • [cyan]{\"/path/one\", \"/path/two\"}[/cyan]\n"
        )
    
    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle user input submission."""
        user_input = event.value.strip()
        
        if not user_input:
            return
        
        # Clear input
        event.input.value = ""
        
        # Add user message to chat
        chat_view = self.query_one("#chat-view", VerticalScroll)
        await chat_view.mount(ChatMessage(user_input, is_user=True))
        
        # Process based on current state
        if self.state == "waiting_paths":
            await self._handle_paths_input(user_input)
        elif self.state == "waiting_name":
            await self._handle_name_input(user_input)
        elif self.state == "waiting_overwrite":
            await self._handle_overwrite_input(user_input)
        
        # Auto-scroll to bottom
        chat_view.scroll_end(animate=False)
    
    async def _handle_paths_input(self, user_input: str) -> None:
        """Handle path input from user."""
        chat_view = self.query_one("#chat-view", VerticalScroll)
        
        # Parse paths
        result = parse_paths(user_input)
        
        # Show parsing feedback
        await chat_view.mount(
            ChatMessage(
                f"[dim]Detected format: {result.format_detected}[/dim]", 
                is_user=False
            )
        )
        
        if result.parse_errors:
            for error in result.parse_errors:
                await chat_view.mount(
                    ChatMessage(f"[warning]⚠ {error}[/warning]", is_user=False)
                )
        
        # Filter valid paths
        valid_paths = [p for p in result.paths if p.exists]
        invalid_paths = [p for p in result.paths if not p.exists]
        
        # Show validation results
        if valid_paths:
            msg = f"[success]✓ Found {len(valid_paths)} valid path(s):[/success]\n"
            for p in valid_paths:
                path_display = f"[path]{p.resolved}[/path]"
                msg += f"  • {path_display}\n"
            await chat_view.mount(ChatMessage(msg, is_user=False))
        
        if invalid_paths:
            msg = f"[error]✗ {len(invalid_paths)} invalid path(s):[/error]\n"
            for p in invalid_paths:
                msg += f"  • [dim]{p.original}[/dim] - {p.error}\n"
            await chat_view.mount(ChatMessage(msg, is_user=False))
        
        if not valid_paths:
            await chat_view.mount(
                ChatMessage(
                    "[error]No valid paths found. Please try again.[/error]\n",
                    is_user=False
                )
            )
            await chat_view.mount(ChatMessage(self._get_prompt_message(), is_user=False))
            return
        
        # Store valid paths and start shortcut creation flow
        self.parsed_paths = valid_paths
        self.current_path_index = 0
        await self._prompt_for_name()
    
    async def _prompt_for_name(self) -> None:
        """Prompt user for shortcut name for current path."""
        chat_view = self.query_one("#chat-view", VerticalScroll)
        
        if self.current_path_index >= len(self.parsed_paths):
            # All done
            await self._show_completion()
            return
        
        current_path = self.parsed_paths[self.current_path_index]
        default_name = current_path.resolved.name
        
        msg = (
            f"\n[info]Creating shortcut {self.current_path_index + 1} of {len(self.parsed_paths)}[/info]\n"
            f"Source: [path]{current_path.resolved}[/path]\n"
            f"Default name: [file]{default_name}[/file]\n\n"
            f"Enter custom name (or press Enter for default):"
        )
        
        await chat_view.mount(ChatMessage(msg, is_user=False))
        self.state = "waiting_name"
    
    async def _handle_name_input(self, user_input: str) -> None:
        """Handle name input from user."""
        chat_view = self.query_one("#chat-view", VerticalScroll)
        
        current_path = self.parsed_paths[self.current_path_index]
        name = user_input.strip() if user_input.strip() else current_path.resolved.name
        
        # Create shortcut in current directory
        dest_dir = Path.cwd()
        
        result = create_shortcut(
            source=current_path.resolved,
            destination=dest_dir,
            name=name,
            force=False
        )
        
        if result.status == ShortcutStatus.SUCCESS:
            await chat_view.mount(
                ChatMessage(
                    f"[success]✓ Created {result.shortcut_type}: [file]{result.destination.name}[/file][/success]",
                    is_user=False
                )
            )
            self.current_path_index += 1
            await self._prompt_for_name()
            
        elif result.status == ShortcutStatus.DESTINATION_EXISTS:
            await chat_view.mount(
                ChatMessage(
                    f"[warning]⚠ File already exists: [file]{result.destination.name}[/file][/warning]\n"
                    f"Overwrite? (y/n):",
                    is_user=False
                )
            )
            self.state = "waiting_overwrite"
            self.pending_shortcut = (current_path, name)
            
        else:
            await chat_view.mount(
                ChatMessage(
                    f"[error]✗ Failed: {result.error_message}[/error]",
                    is_user=False
                )
            )
            self.current_path_index += 1
            await self._prompt_for_name()
    
    async def _handle_overwrite_input(self, user_input: str) -> None:
        """Handle overwrite confirmation."""
        chat_view = self.query_one("#chat-view", VerticalScroll)
        
        if user_input.lower() in ['y', 'yes']:
            current_path, name = self.pending_shortcut
            dest_dir = Path.cwd()
            
            result = create_shortcut(
                source=current_path.resolved,
                destination=dest_dir,
                name=name,
                force=True
            )
            
            if result.status == ShortcutStatus.SUCCESS:
                await chat_view.mount(
                    ChatMessage(
                        f"[success]✓ Overwritten: [file]{result.destination.name}[/file][/success]",
                        is_user=False
                    )
                )
            else:
                await chat_view.mount(
                    ChatMessage(
                        f"[error]✗ Failed: {result.error_message}[/error]",
                        is_user=False
                    )
                )
        else:
            await chat_view.mount(
                ChatMessage("[dim]Skipped.[/dim]", is_user=False)
            )
        
        self.current_path_index += 1
        self.state = "waiting_name"
        await self._prompt_for_name()
    
    async def _show_completion(self) -> None:
        """Show completion message."""
        chat_view = self.query_one("#chat-view", VerticalScroll)
        
        msg = (
            f"\n[success][bold]✓ All done![/bold][/success]\n"
            f"Created shortcuts in: [path]{Path.cwd()}[/path]\n\n"
            f"[dim]Press Ctrl+C to exit or enter more paths...[/dim]"
        )
        
        await chat_view.mount(ChatMessage(msg, is_user=False))
        self.state = "waiting_paths"
        self.parsed_paths = []
        self.current_path_index = 0


if __name__ == "__main__":
    app = ShortcutMakerApp()
    app.run()
