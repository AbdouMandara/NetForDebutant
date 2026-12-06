from django.contrib import admin
from django.db.models import Count

from ai_generator.models import DocumentGeneration


@admin.register(DocumentGeneration)
class DocumentGenerationAdmin(admin.ModelAdmin):
    """L'administrateur voit tous les documents et le contenu généré.

    Seul un administrateur peut modifier ou supprimer du contenu
    pédagogique ; un utilisateur lambda n'a aucun accès à ces lignes
    (l'API filtre aussi côté backend, pas seulement ici).
    """

    list_display = (
        "original_filename",
        "user",
        "status",
        "notions_count",
        "file_size",
        "created_at",
        "processed_at",
    )
    list_filter = ("status", "created_at")
    search_fields = ("original_filename", "user__email", "user__username")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)

    # user possède un ModelAdmin avec search_fields → l'autocomplete marche
    autocomplete_fields = ("user",)
    filter_horizontal = ("generated_notions",)

    # Champs renseignés par le code, jamais à la main
    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
        "processed_at",
        "file_size",
        "mime_type",
    )

    def get_queryset(self, request):
        # Compteur des notions générées : une seule requête pour toute la
        # liste, au lieu d'un COUNT par ligne.
        return (
            super()
            .get_queryset(request)
            .annotate(_notions_count=Count("generated_notions", distinct=True))
        )

    @admin.display(description="Notions générées", ordering="_notions_count")
    def notions_count(self, obj):
        return obj._notions_count
