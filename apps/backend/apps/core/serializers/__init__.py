"""
Core serializers for LedgerSG.
"""

from .auth import (
    ChangePasswordSerializer,
    LoginSerializer,
    RegisterSerializer,
    UserSerializer,
)
from .organisation import (
    ChangeMemberRoleSerializer,
    ClaimEmailInvitationSerializer,
    EmailInvitationSerializer,
    FiscalPeriodSerializer,
    FiscalYearSerializer,
    GSTRegistrationSerializer,
    InviteMemberSerializer,
    MembershipSerializer,
    OrganisationCreateSerializer,
    OrganisationMemberSerializer,
    OrganisationSerializer,
    RoleSerializer,
    UserOrganisationSerializer,
)

__all__ = [
    # Auth serializers
    "UserSerializer",
    "RegisterSerializer",
    "LoginSerializer",
    "ChangePasswordSerializer",
    # Organisation serializers
    "OrganisationSerializer",
    "OrganisationCreateSerializer",
    "GSTRegistrationSerializer",
    "FiscalYearSerializer",
    "FiscalPeriodSerializer",
    "RoleSerializer",
    "UserOrganisationSerializer",
    "OrganisationMemberSerializer",
    # P87 — the membership-management surface
    "MembershipSerializer",
    "InviteMemberSerializer",
    "ChangeMemberRoleSerializer",
    # P89 — the email-token invitation surface
    "EmailInvitationSerializer",
    "ClaimEmailInvitationSerializer",
]
