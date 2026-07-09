import re
import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.owner_suite


def login_as_owner(page: Page):
    page.goto("https://leankit4878.leankit.com")

    page.get_by_placeholder("Email").fill("leankitlibby@gmail.com")
    page.get_by_placeholder("Password").fill("mickey12")

    page.get_by_role("button", name="Log In").click()

    close_button = page.get_by_role("button", name="Close")
    try:
        close_button.wait_for(state="visible", timeout=3000)
        close_button.click()
    except Exception:
        pass

    return page


def test_owner_can_access_boards(page: Page):
    """Positive Test: Owner user should be able to access the boards workspace."""
    login_as_owner(page)

    boards_heading = page.get_by_role("heading", name=re.compile(r"(Recent|All) Boards", re.I))
    expect(boards_heading.first).to_be_visible(timeout=15000)
    expect(page.get_by_role("button", name="Settings")).to_be_visible(timeout=15000)


def test_owner_can_view_account_settings_tabs(page: Page):
    """Positive Test: Owner should be able to open the account settings area and see key tabs."""
    login_as_owner(page)

    page.get_by_role("button", name="Settings").click()

    expect(page.get_by_role("tab", name="Account Details")).to_be_visible(timeout=15000)
    expect(page.get_by_role("tab", name="Account User List")).to_be_visible(timeout=15000)
    expect(page.get_by_role("tab", name="Teams")).to_be_visible(timeout=15000)


def test_owner_can_view_subscription_and_org_info(page: Page):
    """Positive Test: Owner should see organization and subscription details in account settings."""
    login_as_owner(page)

    page.get_by_role("button", name="Settings").click()

    expect(page.locator("body")).to_contain_text("Organization Name")
    expect(page.locator("body")).to_contain_text("Account Owner")
    expect(page.locator("body")).to_contain_text("AgilePlace For Scaled Teams")
    expect(page.get_by_role("button", name="Modify Subscription")).to_be_visible(timeout=15000)


def test_owner_can_open_modify_subscription_flow(page: Page):
    """Positive Test: Owner should be able to open the modify subscription experience."""
    login_as_owner(page)

    page.get_by_role("button", name="Settings").click()
    page.get_by_role("button", name=re.compile(r"Modify Subscription", re.I)).click()

    expect(page.locator("body")).to_contain_text("Modify Your Current Subscription")
    expect(page.locator("body")).to_contain_text("AgilePlace For Scaled Teams")
    expect(page.locator("body")).to_contain_text("To upgrade to AgilePlace For Enterprise")


def test_owner_user_list_search_shows_matching_role(page: Page):
    """Positive Test: Searching in Account User List should show a visible role value for the filtered user list."""
    login_as_owner(page)

    page.get_by_role("button", name="Settings").click()
    page.get_by_role("tab", name="Account User List").click()

    search_term = "libby"
    search_box = page.locator("input").first
    search_box.fill(search_term)
    page.wait_for_timeout(2000)

    expect(search_box).to_have_value(search_term)
    expect(page.locator("body")).to_contain_text("Role")
    expect(page.locator("body")).to_contain_text("Full")
