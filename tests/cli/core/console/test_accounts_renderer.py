import io

import pytest
from cli.core.accounts.models import Account
from cli.core.console.renderers.accounts import AccountsTableRenderer
from rich.console import Console

# realistic length: much longer than a terminal column can hold
SECRET = "idt:TKN-1234-5678:a1B2c3D4a1B2c3D4a1B2c3D4a1B2c3D4a1B2c3D4a1B2c3D4a1B2c3D4a1B2c3D4"
WIDE_TERMINAL_WIDTH = 200


@pytest.fixture
def account():
    return Account(
        id="ACC-1234-5678",
        name="SoftwareOne Vendor",
        type="Vendor",
        token=SECRET,
        token_id="TKN-1234-5678",  # ruff:ignore[hardcoded-password-argument]
        environment="https://api.platform.softwareone.com",
        is_active=True,
    )


def render_text(table, width):
    output = io.StringIO()
    Console(file=output, width=width, color_system=None).print(table)
    return output.getvalue()


def column_text(rendered, header):
    lines = rendered.splitlines()
    header_line = next(line for line in lines if header in line)
    start = header_line.rfind("│", 0, header_line.index(header)) + 1
    end = header_line.find("│", start)
    body = lines[lines.index(header_line) + 2 : -1]
    return "".join(line[start:end].strip() for line in body)


def test_render_without_secret(account):
    table = AccountsTableRenderer().render("Accounts", [account])

    result = render_text(table, width=WIDE_TERMINAL_WIDTH)

    assert "TKN-1234-5678" in result
    assert "Secret" not in result
    assert "idt:" not in result


@pytest.mark.parametrize("width", [80, 100, WIDE_TERMINAL_WIDTH])
def test_render_with_secret_keeps_full_secret(account, width):
    table = AccountsTableRenderer().render("Accounts", [account], with_secret=True)

    result = render_text(table, width=width)

    assert column_text(result, "Secret") == SECRET
    assert "…" not in column_text(result, "Secret")
