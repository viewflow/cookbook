from django.contrib import admin
from django_fsm.admin import FlowAdminMixin

from .flow import Review
from .models import Claim, Decision


class History(admin.TabularInline):
    model = Decision
    extra = 0
    can_delete = False
    readonly_fields = ("reviewer", "outcome", "created")


@admin.register(Claim)
class ClaimAdmin(FlowAdminMixin, admin.ModelAdmin):
    flow_state = Review.state
    list_display = ("employee", "amount", "status")
    list_filter = ("status",)
    readonly_fields = ("employee", "amount", "receipt", "status", "advice")
    inlines = [History]

    def get_object_flow(self, request, obj):
        return Review(obj, request.user)

    def save_model(self, request, obj, form, change):
        # No editable fields. Only Review.record writes the decision.
        pass

    def has_add_permission(self, request):
        return False
