from cli.core.accounts.models import Account
from cli.core.accounts.table_formatters import wrap_account_type, wrap_active
from rich import box
from rich.table import Table
from rich.text import Text


class AccountsTableRenderer:
    """Render account collections as rich tables."""

    def render(self, title: str, accounts: list[Account], *, with_secret: bool = False) -> Table:
        """Build the accounts table for console output.

        The Token column shows only the token ID. The token secret is added as a separate
        Secret column only when ``with_secret`` is set.
        """
        table = Table(title=title, box=box.ROUNDED)
        table.add_column("ID", no_wrap=True)
        table.add_column("Name")
        table.add_column("Type")
        table.add_column("Token", no_wrap=True)
        if with_secret:
            table.add_column("Secret", overflow="fold", min_width=8)
        table.add_column("Environment", no_wrap=True)
        table.add_column("Active", justify="center")

        for account in accounts:
            secret_cell = [Text(account.token)] if with_secret else []
            table.add_row(
                account.id,
                account.name,
                wrap_account_type(account.type),
                account.token_id,
                *secret_cell,
                account.environment,
                wrap_active(is_active=account.is_active),
            )

        return table
