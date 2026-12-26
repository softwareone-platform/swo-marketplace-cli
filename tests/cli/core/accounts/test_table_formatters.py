import pytest
from cli.core.accounts.table_formatters import wrap_account_type, wrap_active


@pytest.mark.parametrize(
    ("account_type", "expected"),
    [
        ("Vendor", "[cyan]Vendor"),
        ("Operations", "[white]Operations"),
        ("Client", "[magenta]Client"),
        ("Other", "Other"),
    ],
)
def test_wrap_account_type(account_type, expected):
    result = wrap_account_type(account_type)

    assert result == expected


@pytest.mark.parametrize(("is_active", "expected"), [(True, "[red bold]\u2714"), (False, "")])
def test_wrap_active(is_active, expected):
    result = wrap_active(is_active=is_active)

    assert result == expected
