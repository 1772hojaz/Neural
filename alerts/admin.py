from django.contrib import admin
from .models import Alert


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['patient', 'severity', 'is_read', 'is_acknowledged', 'created_at']
    list_filter = ['severity', 'is_read', 'is_acknowledged', 'created_at']
    search_fields = ['patient__patient_id', 'message']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Alert Info', {'fields': ('patient', 'assessment', 'severity')}),
        ('Message', {'fields': ('message', 'action_required')}),
        ('Status', {'fields': ('is_read', 'is_acknowledged', 'acknowledged_by', 'acknowledged_at')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at')}),
    )
