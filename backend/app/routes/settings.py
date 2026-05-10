"""
Blog settings — custom domain, blog name, SEO, and site preferences.
"""

import secrets
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import BlogSettings
from app.schemas import (
    BlogSettingsOut,
    BlogSettingsUpdate,
    DomainVerifyRequest,
    DomainVerifyResponse,
    MessageOut,
)
from app.auth import get_current_user

router = APIRouter(prefix="/api/settings", tags=["settings"])


def _get_settings(db: Session) -> BlogSettings:
    """Get or create the singleton blog settings row."""
    settings = db.query(BlogSettings).first()
    if not settings:
        settings = BlogSettings(
            blog_title="My Blog",
            blog_description="An AI-powered blog",
        )
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


@router.get("", response_model=BlogSettingsOut)
def get_settings(db: Session = Depends(get_db)):
    """Get blog settings (public endpoint — no auth required)."""
    return _get_settings(db)


@router.put("", response_model=BlogSettingsOut)
def update_settings(
    payload: BlogSettingsUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Update blog settings (auth required)."""
    settings = _get_settings(db)

    update_data = payload.model_dump(exclude_unset=True)

    # If custom_domain is changing, reset verification
    if "custom_domain" in update_data:
        new_domain = update_data["custom_domain"]
        if new_domain and new_domain != settings.custom_domain:
            # Generate a verification token
            update_data["domain_verified"] = False
            update_data["domain_verification_token"] = secrets.token_hex(32)
        elif not new_domain:
            # Clearing the domain
            update_data["domain_verified"] = False
            update_data["domain_verification_token"] = None

    for field, value in update_data.items():
        setattr(settings, field, value)

    db.commit()
    db.refresh(settings)
    return settings


@router.post("/verify-domain", response_model=DomainVerifyResponse)
def verify_domain(
    payload: DomainVerifyRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Verify a custom domain by checking DNS TXT records.

    The user must add a TXT record to their DNS with the verification token.
    This endpoint checks if the record exists, then marks the domain as verified.
    """
    import dns.resolver  # lazy import

    settings = _get_settings(db)

    if not settings.custom_domain or settings.custom_domain != payload.domain:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Domain {payload.domain} is not configured. Set custom_domain first.",
        )

    if not settings.domain_verification_token:
        # Generate one if missing
        settings.domain_verification_token = secrets.token_hex(32)
        db.commit()
        db.refresh(settings)

    token = settings.domain_verification_token
    dns_record = f"blogai-verify={token}"

    # Try to resolve TXT record
    try:
        answers = dns.resolver.resolve(f"_blogai-verify.{payload.domain}", "TXT")
        for rdata in answers:
            txt_value = "".join(rdata.strings)
            if txt_value.strip('"') == token:
                settings.domain_verified = True
                db.commit()
                db.refresh(settings)
                return DomainVerifyResponse(
                    domain=payload.domain,
                    verified=True,
                    verification_token=token,
                    dns_record=dns_record,
                    message="✅ Domain verified! Your custom domain is now active.",
                )
    except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.exception.Timeout):
        pass
    except ImportError:
        # dnspython not installed — return the expected record for manual check
        pass

    return DomainVerifyResponse(
        domain=payload.domain,
        verified=settings.domain_verified,
        verification_token=token,
        dns_record=dns_record,
        message=(
            f"Create a TXT record for _blogai-verify.{payload.domain} "
            f"with value: {token}\n"
            "Then call this endpoint again to verify."
        ),
    )


@router.get("/domain-record", response_model=DomainVerifyResponse)
def get_domain_record(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Get the current domain verification record for manual DNS setup."""
    settings = _get_settings(db)

    if not settings.custom_domain:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No custom domain configured.",
        )

    if not settings.domain_verification_token:
        settings.domain_verification_token = secrets.token_hex(32)
        db.commit()
        db.refresh(settings)

    return DomainVerifyResponse(
        domain=settings.custom_domain,
        verified=settings.domain_verified,
        verification_token=settings.domain_verification_token,
        dns_record=f"blogai-verify={settings.domain_verification_token}",
        message="Add this TXT record to your DNS provider.",
    )
