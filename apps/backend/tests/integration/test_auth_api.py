"""
Integration tests for Authentication API endpoints.

Tests: register, login, logout, refresh, profile, change-password
"""

import pytest
from django.utils import timezone
from rest_framework import status

from apps.core.models import AppUser


@pytest.mark.django_db
def test_register_user_success(api_client) -> None:
    """P196 in-step re-aim: the register is the calm, enumeration-blind
    seam — the 201 body is the uniform message (no ``user``, no
    ``tokens``); the account IS created behind it and the login
    ceremony is the minting step."""
    url = "/api/v1/auth/register/"
    data = {
        "email": "newuser@example.com",
        "password": "SecurePass123!",
        "full_name": "New Test User",
    }

    response = api_client.post(url, data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    # P196 (audit 1's L-1): the calm body — one shape for every address
    assert set(response.data.keys()) == {"message"}, response.data
    assert "sign in" in response.data["message"]
    assert "tokens" not in response.data, "register never mints tokens"

    # Verify user was created in database
    user = AppUser.objects.get(email="newuser@example.com")
    assert user.full_name == "New Test User"
    assert user.check_password("SecurePass123!")

    # P197 in-step re-aim (the verified-email gates): the login ceremony
    # follows the verify step — the state-blind gate refuses the
    # unverified account with the same 401 a wrong password answers,
    # so the register→login chain registers → confirms the emailed
    # link → signs in (the P101 single-use token from the real
    # delivery channel).
    import re

    from django.core.mail import outbox

    raw_token = None
    for message in outbox:
        if "newuser@example.com" in (message.to or []):
            match = re.search(r"token=([A-Za-z0-9_\-]{20,})", message.body)
            if match:
                raw_token = match.group(1)
    assert raw_token is not None, "the register delivered the verification email"
    assert (
        api_client.post(
            "/api/v1/auth/verify-email/confirm/",
            {"token": raw_token},
            format="json",
        ).status_code
        == status.HTTP_200_OK
    )

    # P196: the LOGIN ceremony (the password proof) mints the tokens
    login = api_client.post(
        "/api/v1/auth/login/",
        {"email": "newuser@example.com", "password": "SecurePass123!"},
        format="json",
        **{"X-LedgerSG-API-Client": "v1"},
    )
    assert login.status_code == status.HTTP_200_OK
    assert login.data["user"]["email"] == "newuser@example.com"
    assert "password" not in login.data["user"]


@pytest.mark.django_db
def test_register_user_duplicate_email(api_client, test_user) -> None:
    """P196 in-step re-aim: a duplicate email answers the SAME calm 201
    (the enumeration oracle is dead) and creates NOTHING — the
    victim's password is untouched."""
    url = "/api/v1/auth/register/"
    data = {
        "email": test_user.email,  # Already exists
        "password": "SecurePass123!",
        "full_name": "Another User",
    }

    before_count = AppUser.objects.count()
    before_hash = test_user.password

    response = api_client.post(url, data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert set(response.data.keys()) == {"message"}
    assert AppUser.objects.count() == before_count, "no account may be created"
    test_user.refresh_from_db()
    assert test_user.password == before_hash, "the probe must not re-hash the victim"
    assert not AppUser.objects.get(id=test_user.id).check_password("SecurePass123!"), (
        "the probe's password must not work on the victim's account"
    )


@pytest.mark.django_db
def test_register_user_invalid_data(api_client) -> None:
    """Test registration with invalid data fails."""
    url = "/api/v1/auth/register/"

    # Missing required fields
    response = api_client.post(url, {}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST

    # Invalid email
    response = api_client.post(
        url, {"email": "not-an-email", "password": "pass123", "full_name": "Test"}, format="json"
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST

    # Password too short
    response = api_client.post(
        url, {"email": "test@example.com", "password": "123", "full_name": "Test"}, format="json"
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
def test_login_user_success(api_client, test_user) -> None:
    """Test successful login — the P194/H-05 API-client channel (the
    explicit header keeps the full body pair; the browser envelope
    drops the refresh secret — the split module owns that shape)."""
    url = "/api/v1/auth/login/"
    data = {"email": test_user.email, "password": "testpassword123"}

    response = api_client.post(
        url, data, format="json", HTTP_X_LEDGERSG_API_CLIENT="v1"
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data["tokens"]
    assert "refresh" in response.data["tokens"]
    assert response.data["user"]["email"] == test_user.email


@pytest.mark.django_db
def test_login_user_invalid_credentials(api_client, test_user) -> None:
    """Test login with invalid credentials fails."""
    url = "/api/v1/auth/login/"

    # Wrong password
    response = api_client.post(
        url, {"email": test_user.email, "password": "wrongpassword"}, format="json"
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

    # Non-existent user
    response = api_client.post(
        url, {"email": "nonexistent@example.com", "password": "password123"}, format="json"
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_login_user_inactive(api_client, test_user) -> None:
    """Test login with inactive user fails."""
    test_user.is_active = False
    test_user.save()

    url = "/api/v1/auth/login/"
    response = api_client.post(
        url, {"email": test_user.email, "password": "testpassword123"}, format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_get_profile_success(auth_client, test_user) -> None:
    """Test getting user profile when authenticated."""
    url = "/api/v1/auth/me/"

    response = auth_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert response.data["email"] == test_user.email
    assert response.data["full_name"] == test_user.full_name
    assert "id" in response.data


@pytest.mark.django_db
def test_get_profile_unauthenticated(api_client) -> None:
    """Test getting profile without authentication fails."""
    url = "/api/v1/auth/me/"

    response = api_client.get(url)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_refresh_token_success(api_client, test_user) -> None:
    """Test refreshing access token (the P194/H-05 API-client channel —
    the body ``refresh`` field is a channel only with the header)."""
    from rest_framework_simplejwt.tokens import RefreshToken

    # Get initial tokens
    refresh = RefreshToken.for_user(test_user)

    url = "/api/v1/auth/refresh/"
    response = api_client.post(
        url, {"refresh": str(refresh)}, format="json",
        HTTP_X_LEDGERSG_API_CLIENT="v1",
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data["tokens"]
    assert "refresh" in response.data["tokens"]
    # Rotation (H-05): the new refresh token must differ from the used one
    assert response.data["tokens"]["refresh"] != str(refresh)


@pytest.mark.django_db
def test_refresh_token_invalid(api_client) -> None:
    """Test refreshing with invalid token fails (the P194/H-05
    API-client channel — the body token is a channel only with the
    header)."""
    url = "/api/v1/auth/refresh/"

    response = api_client.post(
        url, {"refresh": "invalid.token.here"}, format="json",
        HTTP_X_LEDGERSG_API_CLIENT="v1",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_logout_success(auth_client, test_user) -> None:
    """Test user logout."""
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(test_user)

    url = "/api/v1/auth/logout/"
    response = auth_client.post(url, {"refresh": str(refresh)}, format="json")

    # Should succeed even if token blacklisting isn't fully configured
    assert response.status_code in [status.HTTP_200_OK, status.HTTP_204_NO_CONTENT]


@pytest.mark.django_db
def test_change_password_success(auth_client, test_user) -> None:
    """Test changing password."""
    url = "/api/v1/auth/change-password/"

    response = auth_client.post(
        url,
        {"old_password": "testpassword123", "new_password": "NewSecurePass456!"},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK

    # Verify password was changed
    test_user.refresh_from_db()
    assert test_user.check_password("NewSecurePass456!")


@pytest.mark.django_db
def test_change_password_wrong_current(auth_client, test_user) -> None:
    """Test changing password with wrong current password fails."""
    url = "/api/v1/auth/change-password/"

    response = auth_client.post(
        url,
        {"old_password": "wrongpassword", "new_password": "NewSecurePass456!"},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST

    # Verify password was NOT changed
    test_user.refresh_from_db()
    assert test_user.check_password("testpassword123")


@pytest.mark.django_db
def test_change_password_unauthenticated(api_client) -> None:
    """Test changing password without authentication fails."""
    url = "/api/v1/auth/change-password/"

    response = api_client.post(
        url, {"current_password": "oldpass", "new_password": "newpass"}, format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_token_expiration(api_client, test_user) -> None:
    """Test that expired tokens are rejected."""
    from datetime import timedelta

    from rest_framework_simplejwt.tokens import AccessToken

    # Create a token that's already expired
    token = AccessToken.for_user(test_user)
    token.set_exp(from_time=timezone.now() - timedelta(hours=1))

    url = "/api/v1/auth/me/"
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(token)}")

    response = api_client.get(url)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
