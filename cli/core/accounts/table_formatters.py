def wrap_account_type(account_type: str) -> str:
    """Apply rich color formatting for account type."""
    match account_type:
        case "Vendor":
            return f"[cyan]{account_type}"
        case "Operations":
            return f"[white]{account_type}"
        case "Client":
            return f"[magenta]{account_type}"
        case _:
            return account_type


def wrap_active(*, is_active: bool) -> str:
    """Return a marker for active accounts."""
    return "[red bold]\u2714" if is_active else ""
