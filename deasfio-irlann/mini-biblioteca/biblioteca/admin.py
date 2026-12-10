from django.contrib import admin
from .models import Author, Book, Category

class BookInline(admin.TabularInline):
    model = Book.authors.through
    fk_name = "author"
    extra = 1  
    can_delete = False
    verbose_name = "livro"
    verbose_name_plural = "livros"

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name", "nationality")
    search_fields = ("name",)
    inlines = [BookInline]

    def has_delete_permission(self, request, obj=None):
        if obj is not None and obj.exclusive_books().exists():
            return False
        return super().has_delete_permission(request, obj)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "authors_list",
        "year_of_publication",
        "available",
        "registered_by",
    )
    search_fields = ("title", "authors__name", "registered_by__email")
    list_filter = ("available", "categories")
    filter_horizontal = ("authors", "categories")
    exclude = ("registered_by",)

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .filter(registered_by=request.user)
            .prefetch_related("authors")
        )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.registered_by = request.user
        super().save_model(request, obj, form, change)

    @admin.display(description="Autores")
    def authors_list(self, obj):
        return ", ".join(author.name for author in obj.authors.all())
