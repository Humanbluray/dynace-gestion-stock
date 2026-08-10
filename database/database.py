import sqlite3
import os
import datetime


class DatabaseManager:
    def __init__(self, app_name="GestionVentesMLM"):
        self.db_path = self._get_db_path(app_name)
        self._init_database()

    # ==================== CHEMIN DB ====================
    def _get_db_path(self, app_name):
        app_data = os.getenv('APPDATA', os.path.expanduser('~'))
        db_dir = os.path.join(app_data, app_name)

        os.makedirs(db_dir, exist_ok=True)

        return os.path.join(db_dir, f"{app_name}.db")

    # ==================== CONNEXION ====================
    def _connect(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    # ==================== EXECUTION ====================
    def execute(self, query, params=(), fetch=False, many=False):
        try:
            with self._connect() as conn:
                cursor = conn.cursor()

                if many:
                    cursor.executemany(query, params)
                else:
                    cursor.execute(query, params)

                if fetch:
                    return cursor.fetchall()

                conn.commit()

        except sqlite3.Error as e:
            print(f"[ERREUR SQL] {e}")
            return None

    # ==================== INIT DB ====================
    def _init_database(self):
        self.execute('''
            CREATE TABLE IF NOT EXISTS personnes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom TEXT NOT NULL,
                contact TEXT
            )
        ''')

        self.execute('''
            CREATE TABLE IF NOT EXISTS produits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nom_produit TEXT NOT NULL,
                qte INTEGER DEFAULT 0,
                stock_alerte INTEGER DEFAULT 5
            )
        ''')

        self.execute('''
            CREATE TABLE IF NOT EXISTS factures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero TEXT UNIQUE NOT NULL,
                numero_cc TEXT,
                date TEXT,
                personne_id INTEGER,
                FOREIGN KEY (personne_id) REFERENCES personnes(id)
            )
        ''')

        self.execute('''
            CREATE TABLE IF NOT EXISTS details_facture (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                facture_id INTEGER,
                produit_id INTEGER,
                qte_commandee INTEGER,
                qte_livree INTEGER,
                FOREIGN KEY (facture_id) REFERENCES factures(id) ON DELETE CASCADE,
                FOREIGN KEY (produit_id) REFERENCES produits(id)
            )
        ''')

        self.execute('''
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero TEXT,
                numero_cc TEXT,
                produit_id INTEGER,
                qte_commandee INTEGER,
                observations TEXT,
                FOREIGN KEY (produit_id) REFERENCES produits(id)
            )
        ''')
        
        self.execute('''
            CREATE TABLE IF NOT EXISTS entrees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE,
                produit_id INTEGER,
                qte_commandee INTEGER,
                FOREIGN KEY (produit_id) REFERENCES produits(id)
            )
        ''')
        
        self.execute('''
            CREATE TABLE IF NOT EXISTS office (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT
            )
        ''')
        
        self.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                login TEXT,
                password TEXT,
                rights TEXT
            )
        ''')

        # Table pour version DB (important pour mises à jour)
        self.execute('''
            CREATE TABLE IF NOT EXISTS meta (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
       

        self._init_version()

    # ==================== VERSIONING ====================
    def _init_version(self):
        version = self.get_db_version()
        if version is None:
            self.execute(
                "INSERT INTO meta (key, value) VALUES ('db_version', '1')"
            )

    def get_db_version(self):
        result = self.execute(
            "SELECT value FROM meta WHERE key='db_version'",
            fetch=True
        )
        return int(result[0][0]) if result else None

    def set_db_version(self, version):
        self.execute(
            "UPDATE meta SET value=? WHERE key='db_version'",
            (str(version),)
        )

    # ==================== MIGRATIONS ====================
    def migrate(self):
        version = self.get_db_version()

        if version == 1:
            # Exemple future update
            # self.execute("ALTER TABLE produits ADD COLUMN prix REAL DEFAULT 0")
            self.set_db_version(2)

    # ==================== CRUD PERSONNES ====================
    def create_personne(self, nom, contact):
        self.execute(
            "INSERT INTO personnes (nom, contact) VALUES (?, ?)",
            (nom, contact)
        )

    def get_personnes(self):
        personnes = self.execute("SELECT * FROM personnes", fetch=True)
        result = []
        for personne in personnes:
            dico = {
                "id": personne[0],
                "nom": personne[1],
                "tel": personne[2]
            }
            
            result.append(dico)
        
        return result

    def update_personne(self, id_personne, nom, contact):
        self.execute(
            "UPDATE personnes SET nom=?, contact=? WHERE id=?",
            (nom, contact, id_personne)
        )

    def delete_personne(self, id_personne):
        self.execute(
            "DELETE FROM personnes WHERE id=?",
            (id_personne,)
        )
    
    # ==================== CRUD PERSONNES ====================
    def get_factures(self):
        dico_factures = []

        factures = self.execute(
            """
            SELECT 
                f.id,
                f.numero,
                f.numero_cc,
                f.date,
                f.personne_id,
                p.nom

            FROM factures f
            LEFT JOIN personnes p ON f.personne_id = p.id
            ORDER BY f.id DESC
            """,
            fetch=True
        )

        for facture in factures:
            dico = {
                "id": facture[0],
                "numero": facture[1],
                "numero_cc": facture[2],
                "date": facture[3],
                "id personne": facture[4], 
                "nom": facture[5],  #
            }
            dico_factures.append(dico)

        return dico_factures


    def create_facture(self, numero: str, numero_cc: str, date: str, person_id: int):
        self.execute(
            "INSERT INTO factures (numero, numero_cc, date, personne_id) VALUES (?,?,?,?)",
            (numero, numero_cc, date, person_id)
        )
    
    def create_detail_facture(self, facture_id, produit_id, qte_commandee, qte_livree):
        self.execute(
            "INSERT INTO details_facture (facture_id, produit_id, qte_commandee, qte_livree) VALUES (?,?,?,?)",
            (facture_id, produit_id, qte_commandee, qte_livree)
        )
    
    def update_status_facture(self, statut, facture_id):
        self.execute(
            "UPDATE factures SET statut=? WHERE id=?", (statut, facture_id)
        )
    
    def get_products_list(self):
        final = []
        product_list = self.execute(
            "SELECT id, nom_produit FROM produits", fetch=True
        )
        
        for product in product_list:
            final.append(
                {"id": product[0], 'nom': product[1]}
            )
        return final

    def get_names_list(self):
        final = []
        product_list = self.execute(
            "SELECT id, nom FROM personnes", fetch=True
        )
        
        for product in product_list:
            final.append(
                {"id": product[0], 'nom': product[1]}
            )
        return final

    def get_product_name_by_id(self, product_id):
        result = self.execute(
            "SELECT nom_produit FROM produits WHERE id=?",
            (product_id,), fetch=True
        )
        return result[0][0] if result else None

    def all_numero_factures(self):
        factures = []
        for facture_number in self.execute("SELECT numero FROM factures", fetch=True):
            factures.append(facture_number[0])
            
        claim_codes = []   
        for code in self.execute("SELECT numero_cc FROM factures", fetch=True):
            claim_codes.append(code[0])
            
        return factures, claim_codes

    def get_last_facture_id(self):
        id_factures = self.execute(
            "SELECT id FROM factures ORDER BY id DESC", fetch=True
        )
        return id_factures[0][0]

    def get_facture_details_by_id(self, facture_id):
        details = []
        result = self.execute(
            """
            SELECT 
                df.id,
                df.produit_id,
                p.nom_produit,
                df.qte_commandee,
                df.qte_livree
                
            FROM details_facture df
            LEFT JOIN produits p ON df.produit_id = p.id
            WHERE df.facture_id=?
            """,
            (facture_id,), fetch=True
        )

        for detail in result:
            details.append({
                "id": detail[0],
                "produit_id": detail[1],
                "nom_produit": detail[2],
                "qte_commandee": detail[3],
                "qte_livree": detail[4],
                "qte_restante": detail[3] - detail[4]
            })
        
        return details

    def delete_detail_by_id(self, id_detail):
        self.execute(
            """
            DELETE FROM details_facture WHERE id = ?
            """,
            (id_detail,)
        )

    def update_stock_by_id(self, new_qte: int, product_id: int):
        self.execute(
            "UPDATE produits SET qte = ? WHERE id = ?",
            (new_qte, product_id)
        )
        
    def find_stock_by_id(self, produit_id):
        result = self.execute(
            "SELECT qte FROM produits WHERE id = ?", (produit_id,), fetch=True
        )
        return result[0][0]

    def qte_com_and_liv_by_detail_id(self, detail_id):
        self.execute(
            "SELECT qte_commandee, qte_livree FROM details_facture WHERE id = ?", (detail_id,), fetch=True
        )
        
    def update_qte_liv(self, new_qte_global, detail_id):
        self.execute(
            "UPDATE details_facture SET qte_livree = ? WHERE id = ?", (new_qte_global, detail_id)
        )
    
    def get_details_facture_complete(self, person_name: str = None):
        """
        Récupère tous les détails des factures avec:
        - tous les champs de details_facture
        - nom du produit
        - nom de la personne (client)
        Si person_name est fourni, filtre sur cette personne
        """
        
        if person_name:
            result = self.execute('''
                SELECT 
                    df.id,
                    df.facture_id,
                    df.produit_id,
                    df.qte_commandee,
                    df.qte_livree,
                    p.nom_produit as produit_nom,
                    pers.nom as personne_nom,
                    pers.contact as personne_contact,
                    f.numero as facture_numero,
                    f.numero_cc,
                    f.date as facture_date
                    
                FROM details_facture df
                LEFT JOIN produits p ON df.produit_id = p.id
                LEFT JOIN factures f ON df.facture_id = f.id
                LEFT JOIN personnes pers ON f.personne_id = pers.id
                WHERE pers.nom = ? AND (df.qte_commandee - df.qte_livree) > 0
                ORDER BY f.date DESC, df.id
            ''', (person_name,), fetch=True)
        else:
            result = self.execute('''
                SELECT 
                    df.id,
                    df.facture_id,
                    df.produit_id,
                    df.qte_commandee,
                    df.qte_livree,
                    p.nom_produit as produit_nom,
                    pers.nom as personne_nom,
                    pers.contact as personne_contact,
                    f.numero as facture_numero,
                    f.numero_cc,
                    f.date as facture_date
                    
                FROM details_facture df
                LEFT JOIN produits p ON df.produit_id = p.id
                LEFT JOIN factures f ON df.facture_id = f.id
                LEFT JOIN personnes pers ON f.personne_id = pers.id
                WHERE (df.qte_commandee - df.qte_livree) > 0
                ORDER BY f.date DESC, df.id
            ''', fetch=True)
        
        details = []
        for row in result:
            details.append({
                "id": row[0],
                "facture_id": row[1],
                "produit_id": row[2],
                "qte_commandee": row[3],
                "qte_livree": row[4],
                "qte_restante": row[3] - row[4],  # Calcul direct
                "produit_nom": row[5],
                "personne_nom": row[6],
                "personne_contact": row[7],
                "facture_numero": row[8],
                "facture_numero_cc": row[9],
                "facture_date": row[10]
            })
        
        return details

    def get_grouped_by_produit_personne(self, person_nom: str):
        """
        Regroupe les quantités commandées et livrées par produit et par personne
        Retourne pour chaque couple (personne, produit) le total commandé et livré
        """
        result = self.execute('''
            SELECT 
                pers.id as personne_id,
                pers.nom as personne_nom,
                pers.contact as personne_contact,
                p.id as produit_id,
                p.nom_produit as produit_nom,
                SUM(df.qte_commandee) as total_commandee,
                SUM(df.qte_livree) as total_livree,
                SUM(df.qte_commandee - df.qte_livree) as total_restant
            FROM details_facture df
            LEFT JOIN factures f ON df.facture_id = f.id
            LEFT JOIN personnes pers ON f.personne_id = pers.id
            LEFT JOIN produits p ON df.produit_id = p.id
            WHERE pers.nom = ?  -- ← AJOUTER CE WHERE
            GROUP BY pers.id, p.id
            ORDER BY pers.nom, p.nom_produit
        ''', (person_nom,), fetch=True)  
        
        grouped = []
        for row in result:
            if row[5] is not None:  # Vérifier que le produit existe
                grouped.append({
                    "personne_id": row[0],
                    "personne_nom": row[1],
                    "personne_contact": row[2],
                    "produit_id": row[3],
                    "produit_nom": row[4],
                    "total_commandee": row[5] if row[5] else 0,
                    "total_livree": row[6] if row[6] else 0,
                    "total_restant": row[7] if row[7] else 0
                })
        
        return grouped
       
    def get_qte_restante_by_facture_id(self, facture_id: int) -> int:
        """
        Retourne la quantité totale restante à livrer pour une facture donnée
        """
        result = self.execute('''
            SELECT 
                SUM(df.qte_commandee - df.qte_livree) as qte_restante
            FROM details_facture df
            WHERE df.facture_id = ?
        ''', (facture_id,), fetch=True)
        
        # Retourne 0 si aucune ligne ou si la somme est None
        return result[0][0] if result and result[0][0] is not None else 0

    def get_products_with_remaining_qte(self):
        """
        Retourne pour chaque produit :
        - produit_id
        - nom_produit
        - stock actuel
        - stock_alerte
        - total_qte_restante
        - total_entrees
        - total_sorties
        """

        result = self.execute("""
            SELECT
                p.id AS produit_id,
                p.nom_produit,
                p.qte AS stock,
                p.stock_alerte,

                COALESCE(df.total_restant, 0) AS total_qte_restante,
                COALESCE(e.total_entrees, 0) AS total_entrees,
                COALESCE(df.total_sorties, 0) AS total_sorties

            FROM produits p

            LEFT JOIN (
                SELECT
                    produit_id,
                    SUM(qte_commandee - qte_livree) AS total_restant,
                    SUM(qte_livree) AS total_sorties
                FROM details_facture
                GROUP BY produit_id
            ) df
            ON p.id = df.produit_id

            LEFT JOIN (
                SELECT
                    produit_id,
                    SUM(qte_commandee) AS total_entrees
                FROM entrees
                GROUP BY produit_id
            ) e
            ON p.id = e.produit_id

            ORDER BY total_qte_restante DESC, p.nom_produit
        """, fetch=True)

        products = []

        for row in result:
            products.append({
                "produit_id": row[0],
                "produit_nom": row[1],
                "stock": row[2],
                "stock_alerte": row[3],
                "total_qte_restante": row[4],
                "total_entrees": row[5],
                "total_sorties": row[6]
            })

        return products

    def create_produit(self, nom, stock_alerte):
        self.execute(
            "INSERT INTO produits (nom_produit, stock_alerte) VALUES (?, ?)",
            (nom, stock_alerte)
        )
    
    def create_entry(self, produit_id, qte):
        today = str(datetime.date.today())
        self.execute(
            "INSERT INTO entrees (date, produit_id, qte_commandee) VALUES (?, ?, ?)",
            (today, produit_id, qte)
        )
    
    def check_first_connexion(self):
        """
        Vérifie si c'est la première connexion
        Retourne True si la table office est vide, False sinon
        """
        try:
            result = self.execute("SELECT COUNT(*) FROM office", fetch=True)
            
            if result and result[0][0] > 0:
                print(f"✅ Base déjà configurée - {result[0][0]} bureau(x) trouvé(s)")
                return False
            else:
                print("🔧 Première connexion - Configuration initiale requise")
                return True
                
        except Exception as e:
            print(f"❌ Erreur check_first_connexion: {e}")
            return True  # En cas d'erreur, on considère que c'est la première connexion

    def create_office(self, offcie_name):
        self.execute(
            "INSERT INTO office (name) VALUES (?)", (offcie_name,)
        )
    
    def create_user(self, login, password, rights):
        self.execute(
            "INSERT INTO users (login, password, rights) VALUES (?, ?, ?)", (login, password, rights)
        )
    
    def auth_user(self, user_datas):
        """
        Authentifie un utilisateur
        user_datas = {"login": "username", "password": "password"}
        Retourne True si authentifié, False sinon
        """
        try:
            result = self.execute(
                "SELECT id, login, rights FROM users WHERE login = ? AND password = ?",
                (user_datas['login'], user_datas['password']),
                fetch=True
            )
            
            # Vérifier si un utilisateur a été trouvé
            if result and len(result) > 0:
                print(f"✅ Utilisateur authentifié : {result[0][1]} (Rôle: {result[0][2]})")
                return True
            else:
                print(f"❌ Échec authentification pour {user_datas['login']}")
                return False
                
        except Exception as e:
            print(f"❌ Erreur lors de l'authentification : {e}")
            return False

    def get_user_role(self, user_datas: dict):
        """Retourne le rôle d'un utilisateur"""
        try:
            result = self.execute(
                "SELECT rights FROM users WHERE login = ? AND password = ?",
                (user_datas['login'], user_datas['password']),
                fetch=True  
            )
            
            if result and len(result) > 0:
                return result[0][0]
            else:
                return None
                
        except Exception as e:
            print(f"❌ Erreur get_user_role: {e}")
            return None
        
    def get_total_by_personne_produit_filtered(self, personne_id=None, produit_id=None):
        """
        Version avec filtres optionnels
        - personne_id: filtrer par personne
        - produit_id: filtrer par produit
        """
        query = '''
            SELECT 
                pers.id as personne_id,
                pers.nom as personne_nom,
                pers.contact as personne_contact,
                p.id as produit_id,
                p.nom_produit as produit_nom,
                COALESCE(SUM(df.qte_commandee), 0) as total_commandee,
                COALESCE(SUM(df.qte_livree), 0) as total_livree,
                COALESCE(SUM(df.qte_commandee - df.qte_livree), 0) as total_restant
            FROM personnes pers
            LEFT JOIN factures f ON pers.id = f.personne_id
            LEFT JOIN details_facture df ON f.id = df.facture_id
            LEFT JOIN produits p ON df.produit_id = p.id
            WHERE 1=1
        '''
        params = []
        
        if personne_id:
            query += " AND pers.id = ?"
            params.append(personne_id)
        
        if produit_id:
            query += " AND p.id = ?"
            params.append(produit_id)
        
        query += " GROUP BY pers.id, p.id ORDER BY pers.nom, total_commandee DESC"
        
        result = self.execute(query, tuple(params), fetch=True)
        
        resultats = []
        for row in result:
            resultats.append({
                "personne_id": row[0],
                "personne_nom": row[1],
                "personne_contact": row[2],
                "produit_id": row[3],
                "produit_nom": row[4] if row[4] else "Aucun produit",
                "total_commandee": row[5],
                "total_livree": row[6],
                "total_restant": row[7],
                "taux_livraison": round((row[6] / row[5] * 100), 1) if row[5] > 0 else 0
            })
        
        return resultats

    def get_personne_by_id(self, person_id):
        """Récupère une personne par son ID"""
        result = self.execute(
            "SELECT id, nom, contact FROM personnes WHERE id = ?",
            (person_id,),
            fetch=True
        )
        return result[0] if result else None

    def get_facture_details_by_id(self, facture_id):
        """Récupère tous les détails d'une facture"""
        result = self.execute('''
            SELECT 
                df.id,
                df.produit_id,
                p.nom_produit,
                df.qte_commandee,
                df.qte_livree,
                (df.qte_commandee - df.qte_livree) as qte_restante
            FROM details_facture df
            LEFT JOIN produits p ON df.produit_id = p.id
            WHERE df.facture_id = ?
        ''', (facture_id,), fetch=True)
        
        details = []
        for row in result:
            details.append({
                "id": row[0],
                "produit_id": row[1],
                "nom_produit": row[2],
                "qte_commandee": row[3],
                "qte_livree": row[4],
                "qte_restante": row[5]
            })
        return details
    
    def get_rapport_complet(self, person_id: int):
        """
        Retourne un rapport complet pour une personne avec toutes ses factures et détails
        Structure retournée:
        {
            "personne": {"id": 1, "nom": "LEADER GISELE", "contact": "655509419"},
            "factures": [
                {
                    "id": 88,
                    "numero": "HQ00581826",
                    "numero_cc": "...",
                    "date": "2026-04-30",
                    "details": [
                        {
                            "produit_id": 1,
                            "produit_nom": "ROCENTA",
                            "qte_commandee": 2,
                            "qte_livree": 0,
                            "qte_restante": 2
                        },
                        ...
                    ],
                    "total_restant": 2
                },
                ...
            ],
            "total_general_restant": 25
        }
        """
        
        # 1. Récupérer les infos de la personne
        personne = self.execute(
            "SELECT id, nom, contact FROM personnes WHERE id = ?",
            (person_id,),
            fetch=True
        )
        
        if not personne:
            return None
        
        personne_data = {
            "id": personne[0][0],
            "nom": personne[0][1],
            "contact": personne[0][2] if personne[0][2] else ""
        }
        
        # 2. Récupérer toutes les factures de la personne
        factures = self.execute('''
            SELECT id, numero, numero_cc, date 
            FROM factures 
            WHERE personne_id = ?
            ORDER BY date DESC
        ''', (person_id,), fetch=True)
        
        factures_data = []
        total_general_restant = 0
        
        if factures:
            for facture in factures:
                facture_id = facture[0]
                facture_numero = facture[1]
                facture_cc = facture[2] if facture[2] else ""
                facture_date = facture[3] if facture[3] else ""
                
                # 3. Récupérer les détails de chaque facture
                details = self.execute('''
                    SELECT 
                        df.produit_id,
                        p.nom_produit,
                        df.qte_commandee,
                        df.qte_livree,
                        (df.qte_commandee - df.qte_livree) as qte_restante
                    FROM details_facture df
                    JOIN produits p ON df.produit_id = p.id
                    WHERE df.facture_id = ?
                    ORDER BY p.nom_produit
                ''', (facture_id,), fetch=True)
                
                details_data = []
                total_restant_facture = 0
                
                if details:
                    for detail in details:
                        qte_restante = detail[4] if detail[4] else 0
                        total_restant_facture += qte_restante
                        
                        details_data.append({
                            "produit_id": detail[0],
                            "produit_nom": detail[1],
                            "qte_commandee": detail[2],
                            "qte_livree": detail[3],
                            "qte_restante": qte_restante
                        })
                
                total_general_restant += total_restant_facture
                
                factures_data.append({
                    "id": facture_id,
                    "numero": facture_numero,
                    "numero_cc": facture_cc,
                    "date": facture_date,
                    "details": details_data,
                    "total_restant": total_restant_facture
                })
        
        return {
            "personne": personne_data,
            "factures": factures_data,
            "total_general_restant": total_general_restant,
            "nb_factures": len(factures) if factures else 0
        }

    def update_facture_number(self, number, claim_code, id_facture):
        try:
            self.execute(
                "UPDATE factures SET numero = ?, numero_cc = ? WHERE id = ?", (number, claim_code, id_facture),
            )
        except Exception as e:
            print(f"erreur SQl:{e}")

    def delete_facture(self, id_facture):
        try:
            self.execute(
                "DELETE FROM factures WHERE id = ?", (id_facture,),
            )
        except Exception as e:
            print("Exception", e)


# if __name__ == "__main__":
#     db= DatabaseManager()
#     print(len(db.all_numero_factures()[0]))
#     print(len(db.all_numero_factures()[1]))

