import os
import re
import pytest
from playwright.sync_api import Page, expect
from dotenv import load_dotenv

# Load the hidden environment variables
load_dotenv()

pytestmark = [
    pytest.mark.login_suite,
    pytest.mark.filterwarnings(
        "ignore:The 'report.extra' attribute is deprecated.*:DeprecationWarning"
    ),
]

# 1. Define the different user roles and credentials
@pytest.mark.parametrize(
    "email, password, expected_role",
    [
        (os.getenv("ADMIN_EMAIL"), os.getenv("ADMIN_PASSWORD"), "admin"),
        (os.getenv("RESTRICTED_EMAIL"), os.getenv("RESTRICTED_PASSWORD"), "restricted"),
        (os.getenv("OWNER_EMAIL"), os.getenv("OWNER_PASSWORD"), "owner")
    ],
    ids=["admin_user", "restricted_user", "owner_user"]  # <-- Hides raw values in logs/reports!
)
def test_leankit_login(page: Page, email, password, expected_role):
    # 2. Navigate to LeanKit
    page.goto("https://leankit4878.leankit.com")

    # 3. Fill the credentials dynamically
    email_input = page.get_by_placeholder("Email")
    email_input.fill(email)

    password_input = page.get_by_placeholder("Password")
    password_input.fill(password)

    # 4. Click the Login button
    login_button = page.get_by_role("button", name="Log In")
    login_button.click()

    # --- HANDLE COOKIE NOTICE POPUP DYNAMICALLY ---
    cookie_close_btn = page.get_by_role("button", name="Close")
    try:
        # Wait up to 3 seconds for the popup to physically render on the DOM
        cookie_close_btn.wait_for(state="visible", timeout=3000)
        cookie_close_btn.click()
    except Exception:
        # If the popup doesn't appear within 3 seconds, gracefully move on
        pass

    # 5. Dynamic Assertions based on who logged in
    if expected_role in ["admin", "owner"]:
        expect(page.get_by_role("heading", name=re.compile(r"(Recent|All) Boards", re.I)).first).to_be_visible(timeout=10000)
    elif expected_role == "restricted":
        expect(page.get_by_role("heading", name="All Boards")).to_be_visible(timeout=10000)


def test_leankit_login_no_access_user(page: Page):
    """Negative Test: A user without access should not be able to log in."""
    page.goto("https://leankit4878.leankit.com")

    page.get_by_placeholder("Email").fill("noaccess@example.com")
    page.get_by_placeholder("Password").fill("WrongPassword123!")

    page.get_by_role("button", name="Log In").click()

    expect(page.locator("body")).to_contain_text("Invalid credentials")
    expect(page).to_have_url(re.compile(r"/login$"))


def test_leankit_login_incorrect_password(page: Page):
    """Negative Test: An existing user with the wrong password should fail to log in."""
    page.goto("https://leankit4878.leankit.com")

    page.get_by_placeholder("Email").fill("leankitlibby@gmail.com")
    page.get_by_placeholder("Password").fill("wrong-password")

    page.get_by_role("button", name="Log In").click()

    expect(page.locator("body")).to_contain_text("Invalid credentials")
    expect(page).to_have_url(re.compile(r"/login$"))