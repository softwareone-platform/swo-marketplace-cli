from typing import Annotated

import typer
from cli.core.accounts.api.account_api_service import MPTAccountService
from cli.core.accounts.client import CLIMPTClient
from cli.core.accounts.constants import FETCHING, READING, REMOVING, STATUS_MSG
from cli.core.accounts.flows import (
    disable_accounts_except,
    does_account_exist,
    find_account,
    find_active_account,
    get_or_create_accounts,
    remove_account,
    write_accounts,
)
from cli.core.accounts.models import Account
from cli.core.accounts.url_parser import protocol_and_host
from cli.core.console import console
from cli.core.console.renderers.accounts import AccountsTableRenderer
from cli.core.errors import (
    AccountNotFoundError,
    MPTAPIError,
    NoActiveAccountFoundError,
)

app = typer.Typer()
accounts_table_renderer = AccountsTableRenderer()


@app.callback(invoke_without_command=True)
def accounts(ctx: typer.Context) -> None:
    """Manage SoftwareOne Marketplace accounts. Without a command, lists all accounts."""
    if ctx.invoked_subcommand is None:
        list_accounts(active_only=False)


@app.command(name="add")
def add_account(
    secret: Annotated[str, typer.Argument(help="SoftwareOne Marketplace API Token secret")],
    environment: Annotated[
        str,
        typer.Option(
            "--environment",
            "-e",
            help="Protocol and host part of API URL for environment",
            parser=protocol_and_host,
        ),
    ] = "https://api.platform.softwareone.com",
):
    """Add an account to work with the SoftwareOne Marketplace."""
    with console.status(STATUS_MSG[READING]) as status:
        status.update(f"{STATUS_MSG[FETCHING]} from environment {environment}")
        account_service = MPTAccountService(CLIMPTClient(Account.from_secret(secret, environment)))
        try:
            token = account_service.get_authentication(secret)
        except (MPTAPIError, ValueError) as error:
            console.print(
                f"Cannot find account for token {secret} on "
                f"environment {environment}. Exception: {error!s}"
            )
            raise typer.Exit(code=3)
        account = Account.from_token(token, secret, environment)

    accounts = get_or_create_accounts()
    if does_account_exist(accounts, account):
        typer.confirm(
            f"Token for account {account.id} ({account.name}) already exists. Replace it?",
            abort=True,
        )
        accounts = remove_account(accounts, account)

    with console.status(f"Adding account {account.id} ({account.name}) to the configuration file"):
        accounts.append(account)
        accounts = disable_accounts_except(accounts, account)

        write_accounts(accounts)

    console.print(accounts_table_renderer.render("Account has been added", [account]))


@app.command(name="activate")
def activate_account(
    account_id: Annotated[
        str,
        typer.Argument(help="SoftwareOne Marketplace Account ID", metavar="ACCOUNT-ID"),
    ],
):
    """Activate SoftwareOne Marketplace account."""
    with console.status(STATUS_MSG[READING]):
        accounts = get_or_create_accounts()

    try:
        account = find_account(accounts, account_id)
    except AccountNotFoundError as error:
        console.print(str(error))
        raise typer.Exit(code=3)

    with console.status(f"Making account {account.id} ({account.name}) active"):
        accounts = disable_accounts_except(accounts, account)
        write_accounts(accounts)

    console.print(accounts_table_renderer.render("Account has been activated", [account]))


@app.command(name="remove")
def extract_account(
    account_id: Annotated[
        str,
        typer.Argument(help="SoftwareOne Marketplace Account ID", metavar="ACCOUNT-ID"),
    ],
):
    """Remove SoftwareOne Marketplace account."""
    with console.status(STATUS_MSG[READING]):
        accounts = get_or_create_accounts()

    try:
        account = find_account(accounts, account_id)
    except AccountNotFoundError as error:
        console.print(str(error))
        raise typer.Exit(code=3)

    typer.confirm(
        f"Do you want to remove {account.id} ({account.name})?",
        abort=True,
    )

    status_msg = f"{STATUS_MSG[REMOVING]} {account.id} ({account.name})"
    with console.status(status_msg):
        accounts = remove_account(accounts, account)
        write_accounts(accounts)

    console.print(accounts_table_renderer.render("Account has been deleted", [account]))


@app.command(name="list")
def list_accounts(
    active_only: Annotated[  # ruff:ignore[boolean-positional-parameter-default]
        bool, typer.Option("--active", "-a", help="Show only current active account")
    ] = False,
):
    """List available SoftwareOne Marketplace accounts."""
    with console.status(STATUS_MSG[READING]):
        accounts = get_or_create_accounts()

        if active_only:
            accounts = list(filter(lambda account: account.is_active, accounts))

    if not accounts:
        console.print("No account found")
        raise typer.Exit(code=0)

    console.print(accounts_table_renderer.render("Available accounts", accounts))


@app.command(name="show")
def show_account(
    account_id: Annotated[
        str | None,
        typer.Argument(
            help="SoftwareOne Marketplace Account ID. Defaults to the active account",
            metavar="[ACCOUNT-ID]",
            show_default=False,
        ),
    ] = None,
    with_secret: Annotated[  # ruff:ignore[boolean-positional-parameter-default]
        bool, typer.Option("--with-secret", help="Add a column with the token secret")
    ] = False,
):
    """Show a SoftwareOne Marketplace account (the active one by default)."""
    with console.status(STATUS_MSG[READING]):
        accounts = get_or_create_accounts()

    try:
        account = (
            find_account(accounts, account_id) if account_id else find_active_account(accounts)
        )
    except (AccountNotFoundError, NoActiveAccountFoundError) as error:
        console.print(str(error))
        raise typer.Exit(code=3)

    console.print(
        accounts_table_renderer.render("Account details", [account], with_secret=with_secret)
    )


if __name__ == "__main__":
    app()
