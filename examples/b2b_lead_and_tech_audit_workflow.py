"""B2B lead qualification & website tech-stack audit workflow for LangChain.

Replaces separate Google Maps, company enrichment, BuiltWith, and email-verification
subscriptions with one SUPRSONIC_API_KEY and four LangChain StructuredTools.

Run:
    export SUPRSONIC_API_KEY="omk_..."
    python examples/b2b_lead_and_tech_audit_workflow.py "stripe.com" "dental clinic in Austin Texas"
"""

from __future__ import annotations

import os
import sys
from typing import Any

from langchain_core.tools import StructuredTool, ToolException
from langchain_suprsonic import CLIENT_NAME
from suprsonic import Suprsonic, SuprsonicResult


def _api_key(api_key: str | None = None) -> str:
    key = (api_key if api_key is not None else os.getenv("SUPRSONIC_API_KEY", "")).strip()
    if not key:
        raise ValueError("Set SUPRSONIC_API_KEY to a key from https://suprsonic.ai/get-api-key")
    return key


def _unwrap(result: SuprsonicResult) -> dict[str, Any]:
    if not result.success or result.data is None:
        err = result.error or {}
        raise ToolException(str(err.get("detail") or err.get("title") or "Suprsonic request failed"))
    return {"data": result.data, "request_id": result.request_id, "credits_used": result.credits_used}


def google_maps_leads_tool(api_key: str | None = None) -> StructuredTool:
    """Search Google Maps for local business leads with ratings, phones, and websites."""
    key = _api_key(api_key)

    def search_google_maps(query: str, num_results: int = 10) -> dict[str, Any]:
        """Find local businesses on Google Maps via Suprsonic."""
        with Suprsonic(key, client_name=CLIENT_NAME) as client:
            return _unwrap(client.search(query=query, vertical="maps", mode="serp", num_results=num_results))

    return StructuredTool.from_function(search_google_maps)


def enrich_company_tool(api_key: str | None = None) -> StructuredTool:
    """Enrich a B2B company from its domain (industry, headcount, location, links)."""
    key = _api_key(api_key)

    def enrich_company(domain: str) -> dict[str, Any]:
        """Pull firmographic company data for a domain via Suprsonic."""
        with Suprsonic(key, client_name=CLIENT_NAME) as client:
            return _unwrap(client.companies(domain=domain))

    return StructuredTool.from_function(enrich_company)


def website_tech_stack_tool(api_key: str | None = None) -> StructuredTool:
    """Inspect a website's live technology stack, DNS, SSL, and WHOIS."""
    key = _api_key(api_key)

    def inspect_tech_stack(domain: str) -> dict[str, Any]:
        """Audit a website's tech stack and domain records via Suprsonic."""
        with Suprsonic(key, client_name=CLIENT_NAME) as client:
            return _unwrap(client.site_intel(domain=domain, mode="overview"))

    return StructuredTool.from_function(inspect_tech_stack)


def verify_email_tool(api_key: str | None = None) -> StructuredTool:
    """Check whether a work email is deliverable, disposable, or catch-all."""
    key = _api_key(api_key)

    def verify_email(email: str) -> dict[str, Any]:
        """Verify email deliverability before outreach via Suprsonic."""
        with Suprsonic(key, client_name=CLIENT_NAME) as client:
            return _unwrap(client.verify_email(email=email))

    return StructuredTool.from_function(verify_email)


def get_lead_audit_tools(api_key: str | None = None) -> list[StructuredTool]:
    """Drop-in LangChain/LangGraph B2B prospecting and qualification toolset."""
    return [
        google_maps_leads_tool(api_key),
        enrich_company_tool(api_key),
        website_tech_stack_tool(api_key),
        verify_email_tool(api_key),
    ]


def main() -> None:
    domain = sys.argv[1] if len(sys.argv) > 1 else "stripe.com"
    maps_query = sys.argv[2] if len(sys.argv) > 2 else "coffee shop in Austin Texas"

    maps = google_maps_leads_tool()
    enrich = enrich_company_tool()
    intel = website_tech_stack_tool()

    m_res = maps.invoke({"query": maps_query, "num_results": 5})
    places = (m_res.get("data") or {}).get("organic_results") or []
    print(f"[maps] request_id={m_res['request_id']} places={len(places)} credits={m_res['credits_used']}")

    c_res = enrich.invoke({"domain": domain})
    print(f"[companies] domain={domain} request_id={c_res['request_id']} credits={c_res['credits_used']}")

    i_res = intel.invoke({"domain": domain})
    print(f"[site-intel] domain={domain} request_id={i_res['request_id']} credits={i_res['credits_used']}")


if __name__ == "__main__":
    main()
