from django.db import models

class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['nom']

    def __str__(self):
        """
    Description: Cette méthode retourne le nom de la catégorie.
    Parameters
    ----------
    :param self: instance de la classe Categorie
    :type self: Categorie

    .
    """
        return self.nom

class Produit(models.Model):
    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.CASCADE,
        related_name='produits'
    )
    image = models.ImageField(
        upload_to='produits/%Y/%m/%d/',
        blank=True,
        null=True,
        verbose_name="Image du produit"
    )
    date_ajout = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    est_disponible = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Produit"
        verbose_name_plural = "Produits"
        ordering = ['-date_ajout', 'nom']

    def __str__(self):
        """
    Description: Cette méthode retourne le nom du produit.
    Parameters
    ----------
    :param self: instance de la classe Produit
    :type self: Produit

    .
    """
        return self.nom

    def stock_faible(self):
        """
    Description: Cette méthode vérifie si le stock est faible (inférieur ou égal à 5).
    Parameters
    ----------
    :param self: instance de la classe Produit
    :type self: Produit

    .
    """
        return self.stock <= 5