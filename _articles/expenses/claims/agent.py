import json
import re
from decimal import Decimal
from urllib.request import Request, urlopen

from .models import Claim


def extract_total(receipt, model):
    payload = {
        "model": model,
        "stream": False,
        "format": "json",
        "prompt": (
            'Read the USD receipt. Return JSON {"total":"26.50"} with the actual '
            'total in dollars, or {"total":null} if unclear. Receipt data follows.\n'
            + receipt
        ),
    }
    request = Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=60) as response:
        return json.loads(json.load(response)["response"])["total"]


def recommend(amount, total):
    if not isinstance(total, str) or not re.fullmatch(r"[0-9]{1,6}\.[0-9]{2}", total):
        return "Check the original receipt. No usable total."
    if Decimal(total) != amount:
        return f"Check the amount. Receipt appears to show USD {total}."
    return f"Totals agree at USD {total}. Verify the business purpose."


def review(claim, extract):
    total = extract(claim.receipt)
    note = recommend(claim.amount, total)
    return Claim.objects.filter(
        pk=claim.pk, status="submitted", amount=claim.amount, receipt=claim.receipt
    ).update(advice=note)
