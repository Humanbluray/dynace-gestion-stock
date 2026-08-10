import pandas as pd
import os
from database.database import DatabaseManager
from datetime import datetime

class ExcelImporter:
    def __init__(self, excel_path: str):
        self.excel_path = excel_path
        self.db = DatabaseManager()
        
    def import_all(self):
        """Importe toutes les feuilles Excel dans la base de données"""
        print("=" * 50)
        print("📥 IMPORTATION DES DONNÉES EXCEL")
        print("=" * 50)
        
        # Importer les personnes
        self.import_personnes()
        
        # Importer les factures
        self.import_factures()
        
        # Importer les détails des factures
        self.import_details_factures()
        
        print("\n" + "=" * 50)
        print("✅ IMPORTATION TERMINÉE")
        print("=" * 50)
    
    def import_personnes(self):
        """Importe la feuille Personnes"""
        print("\n📋 Importation des personnes...")
        
        try:
            df = pd.read_excel(self.excel_path, sheet_name="Personnes")
            print(f"   - {len(df)} lignes trouvées")
            
            count = 0
            for _, row in df.iterrows():
                nom = row['nom']
                contact = str(row['contact']) if pd.notna(row['contact']) else ""
                
                # Vérifier si la personne existe déjà
                existing = self.db.execute(
                    "SELECT id FROM personnes WHERE nom = ? AND contact = ?",
                    (nom, contact),
                    fetch=True
                )
                
                if not existing:
                    self.db.create_personne(nom, contact)
                    count += 1
            
            print(f"   ✅ {count} nouvelles personnes importées")
            
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
    
    def import_factures(self):
        """Importe la feuille factures"""
        print("\n🧾 Importation des factures...")
        
        try:
            df = pd.read_excel(self.excel_path, sheet_name="factures")
            print(f"   - {len(df)} lignes trouvées")
            
            count = 0
            for _, row in df.iterrows():
                numero = row['numero']
                numero_cc = str(row['numero_cc']) if pd.notna(row['numero_cc']) else ""
                date = row['date']
                personne_id = int(row['personne_id']) if pd.notna(row['personne_id']) else None
                
                # Convertir la date
                if isinstance(date, datetime):
                    date_str = date.strftime('%Y-%m-%d')
                else:
                    date_str = str(date)[:10]
                
                # Vérifier si la facture existe déjà
                existing = self.db.execute(
                    "SELECT id FROM factures WHERE numero = ?",
                    (numero,),
                    fetch=True
                )
                
                if not existing and personne_id:
                    self.db.create_facture(numero, numero_cc, date_str, personne_id)
                    count += 1
            
            print(f"   ✅ {count} nouvelles factures importées")
            
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
    
    def import_details_factures(self):
        """Importe la feuille details_facture"""
        print("\n📊 Importation des détails factures...")
        
        try:
            df = pd.read_excel(self.excel_path, sheet_name="details_facture")
            print(f"   - {len(df)} lignes trouvées")
            
            # Nettoyer les données
            df = df.fillna(0)
            
            count = 0
            for _, row in df.iterrows():
                facture_id = int(row['facture_id']) if pd.notna(row['facture_id']) else 0
                produit_id = int(row['produit_id']) if pd.notna(row['produit_id']) else 0
                qte_commandee = int(row['qte_commandee']) if pd.notna(row['qte_commandee']) else 0
                qte_livree = int(row['qte_livree']) if pd.notna(row['qte_livree']) else 0
                
                if facture_id > 0 and produit_id > 0:
                    # Vérifier si le détail existe déjà
                    existing = self.db.execute(
                        """SELECT id FROM details_facture 
                           WHERE facture_id = ? AND produit_id = ?""",
                        (facture_id, produit_id),
                        fetch=True
                    )
                    
                    if not existing:
                        # Vérifier que le produit existe dans la base
                        produit_exists = self.db.execute(
                            "SELECT id FROM produits WHERE id = ?",
                            (produit_id,),
                            fetch=True
                        )
                        
                        if produit_exists:
                            self.db.create_detail_facture(facture_id, produit_id, qte_commandee, qte_livree)
                            count += 1
                        else:
                            print(f"   ⚠️ Produit ID {produit_id} non trouvé dans la BD - détail ignoré")
            
            print(f"   ✅ {count} nouveaux détails importés")
            
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
    
    def update_stocks_from_livraisons(self):
        """
        Met à jour les stocks des produits en fonction des quantités livrées
        """
        print("\n🔄 Mise à jour des stocks...")
        
        try:
            # Récupérer tous les produits livrés avec leurs quantités
            result = self.db.execute('''
                SELECT 
                    produit_id,
                    SUM(qte_livree) as total_livre
                FROM details_facture
                WHERE qte_livree > 0
                GROUP BY produit_id
            ''', fetch=True)
            
            count = 0
            for row in result:
                produit_id = row[0]
                total_livre = row[1]
                
                # Mettre à jour le stock
                current_stock = self.db.find_stock_by_id(produit_id)
                new_stock = current_stock + total_livre
                self.db.update_stock_by_id(new_stock, produit_id)
                count += 1
                print(f"   - Produit {produit_id}: stock +{total_livre} = {new_stock}")
            
            print(f"   ✅ {count} produits mis à jour")
            
        except Exception as e:
            print(f"   ❌ Erreur: {e}")
    
    def get_statistics(self):
        """Affiche les statistiques après import"""
        print("\n📊 STATISTIQUES APRÈS IMPORT")
        print("-" * 30)
        
        # Nombre de personnes
        personnes = self.db.execute("SELECT COUNT(*) FROM personnes", fetch=True)
        print(f"👥 Personnes: {personnes[0][0] if personnes else 0}")
        
        # Nombre de produits (déjà existants)
        produits = self.db.execute("SELECT COUNT(*) FROM produits", fetch=True)
        print(f"📦 Produits (existants): {produits[0][0] if produits else 0}")
        
        # Nombre de factures
        factures = self.db.execute("SELECT COUNT(*) FROM factures", fetch=True)
        print(f"🧾 Factures: {factures[0][0] if factures else 0}")
        
        # Nombre de détails
        details = self.db.execute("SELECT COUNT(*) FROM details_facture", fetch=True)
        print(f"📋 Détails factures: {details[0][0] if details else 0}")
        
        # Quantités totales
        totaux = self.db.execute("""
            SELECT 
                SUM(qte_commandee) as total_cmd,
                SUM(qte_livree) as total_liv
            FROM details_facture
        """, fetch=True)
        
        if totaux and totaux[0]:
            print(f"📦 Total commandé: {totaux[0][0] or 0}")
            print(f"🚚 Total livré: {totaux[0][1] or 0}")
            restant = (totaux[0][0] or 0) - (totaux[0][1] or 0)
            print(f"⏳ Restant à livrer: {restant}")
    
    def check_missing_products(self):
        """Vérifie les produits manquants dans la base"""
        print("\n🔍 VÉRIFICATION DES PRODUITS MANQUANTS")
        print("-" * 30)
        
        try:
            df = pd.read_excel(self.excel_path, sheet_name="details_facture")
            produits_excel = set(df['produit_id'].dropna().unique())
            
            produits_bd = self.db.execute("SELECT id FROM produits", fetch=True)
            produits_bd_ids = {row[0] for row in produits_bd} if produits_bd else set()
            
            produits_manquants = produits_excel - produits_bd_ids
            
            if produits_manquants:
                print(f"⚠️ Produits dans Excel mais pas dans la BD: {sorted(produits_manquants)}")
            else:
                print("✅ Tous les produits de l'Excel existent dans la BD")
                
        except Exception as e:
            print(f"❌ Erreur: {e}")


def main():
    """Fonction principale"""
    import sys
    
    # Chemin vers le fichier Excel
    if len(sys.argv) > 1:
        excel_path = sys.argv[1]
    else:
        excel_path = "donnes.xlsx"
    
    if not os.path.exists(excel_path):
        print(f"❌ Fichier non trouvé: {excel_path}")
        print("Usage: python excel.py <chemin_vers_fichier.xlsx>")
        return
    
    # Créer l'importateur
    importer = ExcelImporter(excel_path)
    
    # Vérifier les produits manquants avant import
    importer.check_missing_products()
    
    # Demander confirmation
    print("\n⚠️ Voulez-vous importer les données ? (oui/non)")
    confirm = input("> ")
    
    if confirm.lower() == "oui":
        # Importer les données
        importer.import_all()
        
        # Mettre à jour les stocks
        importer.update_stocks_from_livraisons()
        
        # Afficher les statistiques
        importer.get_statistics()
    else:
        print("❌ Importation annulée")


if __name__ == "__main__":
    main()