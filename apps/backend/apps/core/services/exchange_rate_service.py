"""Exchange-rate resolution — the P82 rate table's first consumer.

The P82 context (audit report 2's F-04, verified at every seam): the
``core.exchange_rate`` table existed fully (the documented IRAS rate
store: ``1 foreign unit = X SGD``, "consistent rate source per invoice
date", ``UNIQUE(org_id, currency_code, rate_date)``) but had ZERO
service consumers — foreign-currency documents posted unconverted, and
payments took user-supplied rates with no table lookup.

This service closes that gap with the schema's own documented
semantics:

- **SGD is the base by definition** — no row is ever needed, the rate
  is 1.0 (a SGD row would be redundant data, not authority).
- **Foreign currencies resolve to the latest row at-or-before the
  document date** — the IRAS consistent-source doctrine (a weekend
  invoice uses Friday's rate; a rate dated AFTER the document date is
  not a posting rate).
- **Fail-closed**: no resolvable rate → a typed ``ValidationError``
  naming the currency and date. A foreign document must NEVER post at
  a silent 1.0 (the pre-P82 behaviour that mixed currencies in the
  trial balance).

Org scoping is the RLS doctrine's application-layer mirror: the lookup
filters ``org_id`` explicitly (the caller passes the tenant), matching
every other service's pattern.
"""

from datetime import date
from decimal import Decimal
from uuid import UUID

from apps.core.models import ExchangeRate
from common.exceptions import ValidationError

BASE_CURRENCY = "SGD"


class ExchangeRateService:
    """Resolve posting rates from the org's ``core.exchange_rate`` rows."""

    @staticmethod
    def resolve_rate(
        org_id: str | UUID, currency_code: str, rate_date: date
    ) -> Decimal:
        """The posting rate for ``currency_code`` on ``rate_date``.

        Args:
            org_id: the owning organisation (the RLS tenant)
            org_id: the owning organisation (the RLS tenant)
            currency_code: ISO-4217 code of the transaction currency
            rate_date: the document date the rate applies to

        Returns:
            The rate as a 6dp Decimal (``1 foreign unit = X SGD``).

        Raises:
            ValidationError: the currency is foreign and no row exists
                at-or-before ``rate_date`` for this org — the posting
                is refused (fail-closed; never a silent 1.0).
        """
        if currency_code == BASE_CURRENCY:
            return Decimal("1.000000")

        rate = (
            ExchangeRate.objects.filter(
                org_id=org_id,
                currency_code=currency_code,
                rate_date__lte=rate_date,
            )
            .order_by("-rate_date")
            .values_list("rate", flat=True)
            .first()
        )
        if rate is None:
            raise ValidationError(
                f"No exchange rate found for {currency_code} on or before "
                f"{rate_date.isoformat()} — seed a rate row "
                f"(core.exchange_rate) for this organisation before "
                "posting foreign-currency documents."
            )
        return rate
