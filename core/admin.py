from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
	list_display = ('user', 'type', 'title', 'is_read', 'created_at')
	list_filter = ('type', 'is_read')
	search_fields = ('title', 'message', 'order_ref', 'user__username', 'user__email')
	readonly_fields = ('created_at',)
