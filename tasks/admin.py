from django.contrib import admin
from .models import Category, Task


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name',)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'category', 'priority', 'status', 'due_date', 'created_at')
    list_filter = ('status', 'priority', 'category', 'due_date')
    search_fields = ('title', 'description', 'user__username')
    list_editable = ('status', 'priority')
    ordering = ('due_date', '-created_at')