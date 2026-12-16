import os

from claims.agent import extract_total, review
from claims.models import Claim

fixtures = {"Airport taxi USD 48.00": "48.00", "Hotel total USD 108.00": "108.00"}
model = os.environ.get("OLLAMA_MODEL")


def extract(receipt):
    return extract_total(receipt, model) if model else fixtures.get(receipt)


for claim in Claim.objects.filter(status="submitted"):
    if review(claim, extract):
        claim.refresh_from_db()
        print(claim, claim.advice)
