import json

import pytest
from cli.core.accounts.app import app, protocol_and_host
from cli.core.accounts.handlers import JsonFileHandler
from cli.core.errors import MPTAPIError
from cli.core.mpt.models import Account, Token
from typer.testing import CliRunner

runner = CliRunner()


@pytest.fixture
def vendor_token():
    return Token(
        id="TKN-1111-1111",
        account=Account(
            id="ACC-12345new",
            name="New Account",
            type="Vendor",
        ),
    )


@pytest.fixture
def existing_token():
    return Token(
        id="TKN-1111-1111",
        account=Account(id="ACC-12342", name="Account 2", type="Vendor"),
    )


@pytest.fixture
def account_file_path_patch(mocker, account_file_path):
    mocker.patch.object(JsonFileHandler, "_default_file_path", account_file_path)


@pytest.fixture
def new_accounts_path_patch(mocker, new_accounts_path):
    mocker.patch.object(JsonFileHandler, "_default_file_path", new_accounts_path)


def load_stored_accounts(file_path):
    with file_path.open(encoding="utf-8") as opened_file:
        return json.load(opened_file)


def assert_account_command_success(result):
    assert result.exit_code == 0, result.stdout


def test_add_account_accounts_file_not_exists(
    account_file_path, account_file_path_patch, mocker, vendor_token
):
    mocker.patch(
        "cli.core.accounts.api.account_api_service.MPTAccountService.get_authentication",
        return_value=vendor_token,
        autospec=True,
    )

    result = runner.invoke(app, ["add", "idt:TKN-1111-1111:secret"])

    assert result.exit_code == 0, result.stdout
    loaded_accounts = load_stored_accounts(account_file_path)
    assert loaded_accounts == [
        {
            "id": "ACC-12345new",
            "name": "New Account",
            "type": "Vendor",
            "token": "idt:TKN-1111-1111:secret",
            "token_id": "TKN-1111-1111",
            "environment": "https://api.platform.softwareone.com",
            "is_active": True,
        }
    ]


def test_add_account_accounts_file_exists(
    new_accounts_path, new_accounts_path_patch, mocker, vendor_token
):
    mocker.patch(
        "cli.core.accounts.api.account_api_service.MPTAccountService.get_authentication",
        return_value=vendor_token,
        autospec=True,
    )

    result = runner.invoke(app, ["add", "idt:TKN-1111-1111:secret"])

    assert result.exit_code == 0, result.stdout
    loaded_accounts = load_stored_accounts(new_accounts_path)
    assert loaded_accounts == [
        {
            "id": "ACC-12341",
            "name": "Account 1",
            "type": "Vendor",
            "token": "idt:TKN-1111-1111:secret",
            "token_id": "TKN-1111-1111",
            "environment": "https://example.com",
            "is_active": False,
        },
        {
            "id": "ACC-12342",
            "name": "Account 2",
            "type": "Vendor",
            "token": "idt:TKN-1111-1112:secret2",
            "token_id": "TKN-1111-1112",
            "environment": "https://example.com",
            "is_active": False,
        },
        {
            "id": "ACC-12345new",
            "name": "New Account",
            "type": "Vendor",
            "token": "idt:TKN-1111-1111:secret",
            "token_id": "TKN-1111-1111",
            "environment": "https://api.platform.softwareone.com",
            "is_active": True,
        },
    ]


def test_add_account_override_environment(
    new_accounts_path, new_accounts_path_patch, mocker, vendor_token
):
    mocker.patch(
        "cli.core.accounts.api.account_api_service.MPTAccountService.get_authentication",
        return_value=vendor_token,
        autospec=True,
    )

    result = runner.invoke(
        app,
        [
            "add",
            "idt:TKN-1111-1111:secret",
            "--environment",
            "https://new-environment.example.com",
        ],
    )

    assert result.exit_code == 0, result.stdout
    loaded_accounts = load_stored_accounts(new_accounts_path)
    assert loaded_accounts == [
        {
            "id": "ACC-12341",
            "name": "Account 1",
            "type": "Vendor",
            "token": "idt:TKN-1111-1111:secret",
            "token_id": "TKN-1111-1111",
            "environment": "https://example.com",
            "is_active": False,
        },
        {
            "id": "ACC-12342",
            "name": "Account 2",
            "type": "Vendor",
            "token": "idt:TKN-1111-1112:secret2",
            "token_id": "TKN-1111-1112",
            "environment": "https://example.com",
            "is_active": False,
        },
        {
            "id": "ACC-12345new",
            "name": "New Account",
            "type": "Vendor",
            "token": "idt:TKN-1111-1111:secret",
            "token_id": "TKN-1111-1111",
            "environment": "https://new-environment.example.com",
            "is_active": True,
        },
    ]


def test_add_account_token_failed(new_accounts_path_patch, mocker):
    mocker.patch(
        "cli.core.accounts.api.account_api_service.MPTAccountService.get_authentication",
        side_effect=MPTAPIError("critical error", "you can't perform the operation"),
        autospec=True,
    )

    result = runner.invoke(app, ["add", "idt:TKN-1111-1111:secret"])

    assert result.exit_code == 3, result.stdout


def test_add_existing_account_do_not_replace(
    new_accounts_path, new_accounts_path_patch, mocker, existing_token
):
    mocker.patch(
        "cli.core.accounts.api.account_api_service.MPTAccountService.get_authentication",
        return_value=existing_token,
        autospec=True,
    )

    result = runner.invoke(app, ["add", "idt:TKN-1111-1111:secret"], input="N\n")

    assert result.exit_code == 1, result.stdout
    loaded_accounts = load_stored_accounts(new_accounts_path)
    assert loaded_accounts == [
        {
            "id": "ACC-12341",
            "name": "Account 1",
            "type": "Vendor",
            "token": "idt:TKN-1111-1111:secret",
            "token_id": "TKN-1111-1111",
            "environment": "https://example.com",
            "is_active": True,
        },
        {
            "id": "ACC-12342",
            "name": "Account 2",
            "type": "Vendor",
            "token": "idt:TKN-1111-1112:secret2",
            "token_id": "TKN-1111-1112",
            "environment": "https://example.com",
            "is_active": False,
        },
    ]


def test_add_existing_account_replace(
    new_accounts_path, new_accounts_path_patch, mocker, existing_token
):
    mocker.patch(
        "cli.core.accounts.api.account_api_service.MPTAccountService.get_authentication",
        return_value=existing_token,
        autospec=True,
    )

    result = runner.invoke(app, ["add", "idt:TKN-1111-1111:secret"], input="y\n")

    assert_account_command_success(result)
    loaded_accounts = load_stored_accounts(new_accounts_path)
    assert loaded_accounts == [
        {
            "id": "ACC-12341",
            "name": "Account 1",
            "type": "Vendor",
            "token": "idt:TKN-1111-1111:secret",
            "token_id": "TKN-1111-1111",
            "environment": "https://example.com",
            "is_active": False,
        },
        {
            "id": "ACC-12342",
            "name": "Account 2",
            "type": "Vendor",
            "token": "idt:TKN-1111-1111:secret",
            "token_id": "TKN-1111-1111",
            "environment": "https://api.platform.softwareone.com",
            "is_active": True,
        },
    ]


def test_activate_account_file_not_exists(account_file_path_patch):
    result = runner.invoke(app, ["activate", "ACC-12345"])

    assert result.exit_code == 3, result.stdout


def test_activate_account_doesnot_exist(new_accounts_path_patch):
    result = runner.invoke(app, ["activate", "ACC-not-exists"])

    assert result.exit_code == 3, result.stdout


def test_activate_account(new_accounts_path, new_accounts_path_patch):
    result = runner.invoke(app, ["activate", "ACC-12342"])

    assert_account_command_success(result)
    loaded_accounts = load_stored_accounts(new_accounts_path)
    assert loaded_accounts == [
        {
            "id": "ACC-12341",
            "name": "Account 1",
            "type": "Vendor",
            "token": "idt:TKN-1111-1111:secret",
            "token_id": "TKN-1111-1111",
            "environment": "https://example.com",
            "is_active": False,
        },
        {
            "id": "ACC-12342",
            "name": "Account 2",
            "type": "Vendor",
            "token": "idt:TKN-1111-1112:secret2",
            "token_id": "TKN-1111-1112",
            "environment": "https://example.com",
            "is_active": True,
        },
    ]


def test_remove_accounts_file_not_exists(account_file_path_patch):
    result = runner.invoke(app, ["remove", "ACC-12345"])

    assert result.exit_code == 3, result.stdout


def test_remove_account_doesnot_exist(new_accounts_path_patch):
    result = runner.invoke(app, ["remove", "ACC-not-exists"])

    assert result.exit_code == 3, result.stdout


def test_remove_account_donot_remove(new_accounts_path_patch):
    result = runner.invoke(app, ["remove", "ACC-12341"], input="N\n")

    assert result.exit_code == 1, result.stdout


def test_remove_account(new_accounts_path, new_accounts_path_patch):
    result = runner.invoke(app, ["remove", "ACC-12341"], input="y\n")

    assert_account_command_success(result)
    loaded_accounts = load_stored_accounts(new_accounts_path)
    assert loaded_accounts == [
        {
            "id": "ACC-12342",
            "name": "Account 2",
            "type": "Vendor",
            "token": "idt:TKN-1111-1112:secret2",
            "token_id": "TKN-1111-1112",
            "environment": "https://example.com",
            "is_active": False,
        }
    ]


def test_list_accounts_accounts_file_not_exists(account_file_path_patch):
    result = runner.invoke(app, ["list"])

    assert_account_command_success(result)


def test_list_accounts(new_accounts_path_patch):
    result = runner.invoke(app, ["list"])

    assert_account_command_success(result)
    assert all((token in result.stdout) for token in ("TKN-1111-1111", "TKN-1111-1112"))
    assert "idt:" not in result.stdout


def test_accounts_without_command_lists_accounts(new_accounts_path_patch):
    result = runner.invoke(app, [])

    assert result.exit_code == 0, result.output
    assert "Available accounts" in result.stdout
    assert all((account in result.stdout) for account in ("ACC-12341", "ACC-12342")), result.stdout
    assert "idt:" not in result.stdout


def test_list_active_account(new_accounts_path_patch):
    result = runner.invoke(app, ["list", "--active"])

    assert_account_command_success(result)
    assert "ACC-12341" in result.stdout
    assert "ACC-12342" not in result.stdout


@pytest.mark.parametrize(
    ("args", "expected", "not_expected"),
    [
        (["show"], ("ACC-12341", "TKN-1111-1111"), ("ACC-12342", "idt:", "Secret")),
        (["show", "ACC-12342"], ("ACC-12342", "TKN-1111-1112"), ("ACC-12341", "idt:", "Secret")),
        (
            ["show", "ACC-12342", "--with-secret"],
            ("ACC-12342", "Secret", "idt:TKN-1111-1112:secret2"),
            ("ACC-12341",),
        ),
    ],
)
def test_show_account(new_accounts_path_patch, args, expected, not_expected):
    wide_terminal = {"COLUMNS": "200"}  # secret fits on one line; wrapping: renderer tests

    result = runner.invoke(app, args, env=wide_terminal)

    assert result.exit_code == 0, result.output
    assert all(text in result.stdout for text in expected), result.stdout
    assert not any(text in result.stdout for text in not_expected), result.stdout


def test_show_account_not_found(new_accounts_path_patch):
    result = runner.invoke(app, ["show", "ACC-not-exists"])

    assert result.exit_code == 3, result.stdout


def test_show_no_active_account(account_file_path_patch):
    result = runner.invoke(app, ["show"])

    assert result.exit_code == 3, result.stdout


@pytest.mark.parametrize(
    ("input_url", "expected"),
    [
        ("//[2001:db8:85a3::8a2e:370:7334]:80/a", "https://[2001:db8:85a3::8a2e:370:7334]:80/a"),
        ("//example.com", "https://example.com"),
        ("http://example.com", "http://example.com"),
        ("http://example.com:88/something/else", "http://example.com:88/something/else"),
        ("http://user@example.com:88/", "http://example.com:88"),
        ("http://user:pass@example.com:88/", "http://example.com:88"),
        ("http://example.com/public", "http://example.com"),
        ("http://example.com/public/", "http://example.com"),
        ("http://example.com/public/else", "http://example.com/public/else"),
        ("http://example.com/public/v1", "http://example.com"),
        ("http://example.com/public/v1/", "http://example.com"),
        ("http://example.com/else/public", "http://example.com/else/public"),
        ("http://example.com/elsepublic", "http://example.com/elsepublic"),
    ],
)
def test_protocol_and_host(input_url, expected):
    result = protocol_and_host(input_url)

    assert result == expected


@pytest.mark.parametrize(
    "input_url",
    [
        "http//example.com",
        "://example.com",
        "http:example.com",
        "http:/example.com",
    ],
)
def test_protocol_and_host_error(input_url):
    with pytest.raises(ValueError):
        protocol_and_host(input_url)
