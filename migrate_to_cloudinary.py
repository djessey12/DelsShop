import os
import django

# 1️⃣ Définir le settings module de ton projet
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Winner.settings")  # change "Winner" si ton projet s'appelle différemment

# 2️⃣ Initialiser Django
django.setup()

# 3️⃣ Maintenant, on peut importer les modèles
from monapp.models import Produit

# ===== Début du script de migration =====
total_produits = Produit.objects.count()
assigned_principale = 0
migrated_principale = 0
migrated_multiples = 0
skipped = 0

for produit in Produit.objects.all():
    # Associer image principale si vide
    if not produit.image_principale and produit.images.exists():
        produit.image_principale = produit.images.first().image
        produit.save()
        assigned_principale += 1
        print(f"Produit {produit.id}: première image multiple assignée comme principale ✅")

    # Upload image principale
    try:
        if produit.image_principale and not produit.image_principale.url.startswith('http'):
            img_path = produit.image_principale.path
            produit.image_principale.delete()
            produit.image_principale = open(img_path, 'rb')
            produit.save()
            migrated_principale += 1
            print(f"Produit {produit.id}: image principale uploadée sur Cloudinary ✅")
    except Exception as e:
        skipped += 1
        print(f"Produit {produit.id}: pas d'image principale ou erreur ⚠️ ({e})")

    # Upload toutes les images multiples
    for img in produit.images.all():
        try:
            if not img.image.url.startswith('http'):
                img_path = img.image.path
                img.image.delete()
                img.image = open(img_path, 'rb')
                img.save()
                migrated_multiples += 1
                print(f"Produit {produit.id}: image multiple {img.id} uploadée sur Cloudinary ✅")
        except Exception as e:
            skipped += 1
            print(f"Produit {produit.id}: image multiple {img.id} ignorée ⚠️ ({e})")

# Résumé final
print("\n===== Migration terminée =====")
print(f"Produits au total: {total_produits}")
print(f"Images principales assignées automatiquement: {assigned_principale}")
print(f"Images principales uploadées: {migrated_principale}")
print(f"Images multiples uploadées: {migrated_multiples}")
print(f"Images ignorées ou erreurs: {skipped}")