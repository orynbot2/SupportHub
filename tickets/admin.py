from django.contrib import admin
from .models import Category,Ticket,TicketComment,TicketHistory
@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display=("number","title","author","category","priority","status","assignee","created_at")
    list_filter=("status","priority","category","created_at")
    search_fields=("number","title","description","author__username","assignee__username")
    ordering=("-created_at",)
    date_hierarchy="created_at"
    readonly_fields=("number","created_at","updated_at","closed_at")
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display=("name","created_at")
    search_fields=("name","description")
@admin.register(TicketComment)
class TicketCommentAdmin(admin.ModelAdmin):
    list_display=("ticket","author","created_at")
    search_fields=("ticket__number","text")
@admin.register(TicketHistory)
class TicketHistoryAdmin(admin.ModelAdmin):
    list_display=("ticket","user","change_type","created_at")
    readonly_fields=("ticket","user","change_type","old_value","new_value","created_at")
