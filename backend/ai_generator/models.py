import uuid

from django.conf import settings
from django.db import models


class DocumentGeneration(models.Model):
    """Document importé par un utilisateur et traitement par l'IA.

    Un document appartient à un seul utilisateur ; un utilisateur peut en
    importer plusieurs. Le fichier lui-même vit sur Tigris (STORAGES
    "default"), PostgreSQL ne conserve que les métadonnées et une
    référence vers le fichier distant.

    Le contenu pédagogique généré est relié par `generated_notions` :
    c'est cette relation — et non un champ `user` sur Notion — qui sert à
    déterminer le propriétaire d'une notion.
    """

    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        PROCESSING = "PROCESSING", "En cours de traitement"
        COMPLETED = "COMPLETED", "Traité"
        FAILED = "FAILED", "Échec"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="documents",
        help_text="Propriétaire du document et du contenu qu'il a généré.",
    )

    file = models.FileField(
        upload_to="documents/%Y/%m/",
        max_length=255,
        help_text="Fichier source, stocké sur Tigris.",
    )
    original_filename = models.CharField(
        max_length=255,
        help_text="Nom du fichier tel que fourni par l'utilisateur.",
    )
    mime_type = models.CharField(max_length=100)
    file_size = models.BigIntegerField(help_text="Taille en octets.")

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    error_message = models.TextField(
        blank=True,
        null=True,
        help_text="Raison de l'échec, renseignée uniquement si status=FAILED.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Fin du traitement réussi ; reste vide en cas d'échec.",
    )

    # Suppression logique : on ne supprime ni le fichier Tigris, ni le
    # contenu pédagogique généré (dont dépendent les tentatives des
    # utilisateurs, protégées par PROTECT). Une date renseignée signifie
    # « masqué » : le document et ses notions deviennent invisibles.
    deleted_at = models.DateTimeField(blank=True, null=True, db_index=True)

    generated_notions = models.ManyToManyField(
        "network.Notion",
        related_name="source_documents",
        blank=True,
        help_text="Notions créées à partir de ce document.",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.original_filename} ({self.get_status_display()})"

    @property
    def is_deleted(self) -> bool:
        """Vrai si le document a été supprimé (logiquement)."""
        return self.deleted_at is not None

    @property
    def is_active(self) -> bool:
        """Vrai tant que le document n'a pas été supprimé."""
        return self.deleted_at is None
