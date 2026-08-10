# report_generator.py
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import os


class PersonReportGenerator:
    def __init__(self, db):
        self.db = db
        
        # Créer le dossier "Rapports_GestionVentes" sur le Bureau
        bureau = os.path.join(os.environ['USERPROFILE'], 'Desktop')
        self.rapports_dir = os.path.join(bureau, "Rapports_GestionVentes")
        
        # Créer le dossier s'il n'existe pas
        if not os.path.exists(self.rapports_dir):
            os.makedirs(self.rapports_dir)
            print(f"📁 Dossier des rapports créé sur le Bureau: {self.rapports_dir}")
    
    def generate_report(self, personne_nom, personne_id, output_path=None):
        """
        Génère un rapport PDF pour une personne (factures enchaînées)
        """
        if output_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            # Nettoyer le nom pour éviter les caractères problématiques
            nom_propre = personne_nom.replace(' ', '_').replace('/', '_').replace('\\', '_')
            filename = f"Rapport_{nom_propre}_{timestamp}.pdf"
            output_path = os.path.join(self.rapports_dir, filename)
        
        # Créer le document
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            topMargin=1.5*cm,
            bottomMargin=1.5*cm,
            leftMargin=1.5*cm,
            rightMargin=1.5*cm
        )
        
        # Styles
        styles = getSampleStyleSheet()
        
        # Style pour le titre principal
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            alignment=TA_CENTER,
            spaceAfter=20,
            fontName='Helvetica-Bold'
        )
        
        # Style pour les sous-titres (factures)
        facture_style = ParagraphStyle(
            'FactureStyle',
            parent=styles['Heading2'],
            fontSize=12,
            alignment=TA_LEFT,
            spaceAfter=5,
            spaceBefore=15,
            fontName='Helvetica-Bold',
            textColor=colors.HexColor('#2C3E50')
        )
        
        # Style pour le texte normal
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=9,
            alignment=TA_LEFT,
            fontName='Helvetica'
        )
        
        # Récupérer les données structurées
        rapport_data = self.db.get_rapport_complet(personne_id)
        
        if not rapport_data:
            return None
        
        # Contenu du PDF
        story = []
        
        # ========== EN-TÊTE ==========
        # Titre principal
        story.append(Paragraph("RAPPORT DES COMMANDES", title_style))
        story.append(Spacer(1, 5))
        
        # Informations du client
        info_client = [
            f"<b>Client :</b> {rapport_data['personne']['nom']}",
            f"<b>Téléphone :</b> {rapport_data['personne']['contact'] if rapport_data['personne']['contact'] else 'Non renseigné'}",
            f"<b>Date du rapport :</b> {datetime.now().strftime('%d/%m/%Y à %H:%M')}",
            f"<b>Nombre de factures :</b> {rapport_data['nb_factures']}",
            f"<b>Total général restant :</b> {rapport_data['total_general_restant']} article(s)"
        ]
        
        for info in info_client:
            story.append(Paragraph(info, normal_style))
        
        story.append(Spacer(1, 15))
        
        # ========== FACTURES ==========
        if not rapport_data['factures']:
            story.append(Paragraph("Aucune facture trouvée pour cette personne.", normal_style))
        else:
            for i, facture in enumerate(rapport_data['factures']):
                # Séparateur entre les factures (sauf pour la première)
                if i > 0:
                    story.append(Spacer(1, 10))
                    story.append(Paragraph("_" * 100, normal_style))
                    story.append(Spacer(1, 10))
                
                # Titre de la facture
                story.append(Paragraph(f"Facture N° {facture['numero']}", facture_style))
                
                # Informations de la facture
                facture_info = [
                    f"<b>Date :</b> {facture['date']}"
                ]
                if facture['numero_cc']:
                    facture_info.append(f"<b>Claim Code :</b> {facture['numero_cc']}")
                facture_info.append(f"<b>Reste à livrer :</b> {facture['total_restant']} article(s)")
                
                for info in facture_info:
                    story.append(Paragraph(info, normal_style))
                
                story.append(Spacer(1, 8))
                
                # Tableau des produits
                if facture['details']:
                    # En-têtes du tableau
                    table_data = [
                        ['Produit', 'Qté Commandée', 'Qté Livrée', 'Reste']
                    ]
                    
                    # Remplir le tableau
                    for detail in facture['details']:
                        if detail['qte_restante'] > 0:
                            table_data.append([
                                f"• {detail['produit_nom']}",
                                str(detail['qte_commandee']),
                                str(detail['qte_livree']),
                                str(detail['qte_restante'])
                            ])
                        else:
                            table_data.append([
                                detail['produit_nom'],
                                str(detail['qte_commandee']),
                                str(detail['qte_livree']),
                                str(detail['qte_restante'])
                            ])
                    
                    # Créer le tableau
                    col_widths = [8*cm, 3.5*cm, 3.5*cm, 3.5*cm]
                    table = Table(table_data, colWidths=col_widths)
                    
                    # Style du tableau
                    table.setStyle(TableStyle([
                        # En-tête
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 9),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                        ('TOPPADDING', (0, 0), (-1, 0), 8),
                        
                        # Grille
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                        
                        # Alignement du texte
                        ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
                        ('ALIGN', (0, 1), (0, -1), 'LEFT'),
                        
                        # Police pour le corps
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 1), (-1, -1), 8),
                        
                        # Alternance des couleurs
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9F9F9')]),
                        
                        # Mettre en évidence les lignes avec reste > 0
                        ('TEXTCOLOR', (3, 1), (3, -1), colors.HexColor('#E74C3C')),
                        ('FONTNAME', (3, 1), (3, -1), 'Helvetica-Bold'),
                    ]))
                    
                    story.append(table)
                    story.append(Spacer(1, 5))
                    
                    # Ajouter une petite note si la facture a des restes
                    if facture['total_restant'] > 0:
                        note_style = ParagraphStyle(
                            'NoteStyle',
                            parent=normal_style,
                            textColor=colors.HexColor('#E74C3C'),
                            fontSize=8
                        )
                        story.append(Paragraph("<i>⚠️ Cette facture a des articles en attente de livraison</i>", note_style))
                else:
                    story.append(Paragraph("<i>Aucun détail pour cette facture</i>", normal_style))
        
        # ========== RÉCAPITULATIF FINAL ==========
        story.append(Spacer(1, 20))
        story.append(Paragraph("_" * 100, normal_style))
        story.append(Spacer(1, 10))
        
        # Récapitulatif général
        recap_style = ParagraphStyle(
            'RecapStyle',
            parent=normal_style,
            fontSize=10,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#2C3E50'),
            fontName='Helvetica-Bold'
        )
        
        story.append(Paragraph(
            f"RÉCAPITULATIF : {rapport_data['total_general_restant']} article(s) restant(s) sur {rapport_data['nb_factures']} facture(s)",
            recap_style
        ))
        
        # ========== PIED DE PAGE (optionnel) ==========
        footer_style = ParagraphStyle(
            'FooterStyle',
            parent=normal_style,
            fontSize=7,
            alignment=TA_CENTER,
            textColor=colors.grey
        )
        story.append(Spacer(1, 15))
        story.append(Paragraph(f"Document généré le {datetime.now().strftime('%d/%m/%Y')} par GestionVentesMLM", footer_style))
        
        # Générer le PDF
        doc.build(story)
        print(f"✅ Rapport généré sur le Bureau: {output_path}")
        return output_path


def generate_person_report(db, personne_nom, personne_id, output_path=None):
    """Fonction utilitaire pour générer un rapport"""
    generator = PersonReportGenerator(db)
    return generator.generate_report(personne_nom, personne_id, output_path)
