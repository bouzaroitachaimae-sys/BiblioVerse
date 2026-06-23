from django.contrib import admin
from .models import Book, Category, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display        = ['name','slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display  = ['title','author','category','price_per_day','is_available','is_featured']
    list_filter   = ['category','is_available','is_featured']
    search_fields = ['title','author','isbn']
    list_editable = ['is_available','is_featured']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['user','book','rating','created_at']
    list_filter  = ['rating']
