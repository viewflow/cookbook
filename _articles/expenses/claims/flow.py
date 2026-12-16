from django.core.exceptions import PermissionDenied
from django.db import transaction
from django_fsm import State, this

from .models import Claim, Decision


class Review:
    state = State(str, default="submitted")

    def __init__(self, claim, user):
        self.claim = claim
        self.user = user

    @state.getter()
    def current(self):
        return self.claim.status

    @state.setter()
    def update(self, value):
        self.claim.status = value

    def eligible(self, user, group):
        return (
            user == self.user
            and user != self.claim.employee
            and user.has_perm("claims.view_claim")
            and user.groups.filter(name=group).exists()
            and not self.claim.decision_set.filter(reviewer=user).exists()
        )

    def manager(self, user):
        return self.eligible(user, "Managers")

    def finance(self, user):
        return self.eligible(user, "Finance")

    @state.transition(
        "submitted",
        target="approved",
        permission=this.manager,
        conditions=[lambda flow: flow.claim.amount <= 100],
    )
    def approve(self):
        pass

    @state.transition(
        "submitted",
        target="finance",
        permission=this.manager,
        conditions=[lambda flow: flow.claim.amount > 100],
    )
    def refer(self):
        pass

    @state.transition("finance", target="approved", permission=this.finance)
    def pay(self):
        """Authorize reimbursement. No money is transferred."""

    @state.transition("submitted", target="rejected", permission=this.manager)
    @state.transition("finance", target="rejected", permission=this.finance)
    def reject(self):
        pass

    @state.on_success()
    @transaction.atomic
    def record(self, descriptor, source, target, **kwargs):
        changed = Claim.objects.filter(pk=self.claim.pk, status=source).update(
            status=target
        )
        if not changed:
            raise PermissionDenied("Another reviewer already decided.")
        Decision.objects.create(claim=self.claim, reviewer=self.user, outcome=target)
