import customtkinter as ctk
import tkinter as tk #Utiliser pour avoir acces a ListBox qui n'a pas avec CustomKinter.
import matplotlib.pyplot as plt

#FigureCanvasTkAgg est une classe de Matplotlib qui permet d'intégrer un graphique Matplotlib directement dans une interface Tkinter ou CustomTkinter.
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from BilanMusical import BilanMusical
from GestionnaireCSV import GestionnaireCSV
from ClassementUtilisateurs import ClassementUtilisateurs

#Hérite de CTkFrame pour que PageWrapped soit directement un cadre graphique.
#Cela permet d'utiliser les méthodes de CTkFrame sans devoir créer
#un cadre supplémentaire comme attribut de la classe.
class PageWrapped(ctk.CTkFrame):

    #Initialise la page Wrapped
    def __init__(self, parent, collection, graphiques):

        #Initialise le cadre graphique de la page Wrapped dans
        #le cadre parent de l'app qui est déja fait.
        ctk.CTkFrame.__init__(self, parent)

        #Conserve une référence à l'objet GestionnaireGraphiques
        #pour utiliser ses méthodes de création de graphiques.
        self.graphiques = graphiques

        #Conserve une référence à l'objet CollectionMusicale
        #pour accéder aux données musicales et à ses méthodes.
        self.collection = collection

        #Crée un objet BilanMusical pour utiliser ses méthodes
        #de calcul des statistiques du Wrapped. 
        self.bilan = BilanMusical(collection)

        #Crée un objet ClassementUtilisateurs pour utiliser ses méthodes
        self.classement = ClassementUtilisateurs(collection)

        self.utilisateur = None
        self.annee = None
        self.mois = None
        self.type_bilan = "Mensuel"
        self.ecoutes = []
        self.creer_interface()

    #Crée les éléments visuels de la page Wrapped.
    def creer_interface(self):

        #Crée une zone scrolable.
        self.zone = ctk.CTkScrollableFrame(self) 
        self.zone.pack(fill="both", expand=True)

        #Crée le titre de la page.
        self.titre = ctk.CTkLabel(self.zone, text="MusicStats Wrapped", font=("Arial", 30, "bold"))
        self.titre.pack(pady=20)

        #Crée un sous-titre pour afficher la période du bilan.
        self.sous_titre = ctk.CTkLabel(self.zone, text="Sélectionnez un utilisateur et une période pour afficher le bilan.", font=("Arial", 15), text_color="#555555")
        self.sous_titre.pack(pady=(0, 10))

        #Crée un sélecteur pour choisir un bilan mesnsuel ou annuel.
        self.menu_type = ctk.CTkSegmentedButton(self.zone, values=["Mensuel", "Annuel"], command=self.changer_type_bilan, border_width=0, width=200, height=40, fg_color="#9b9b9b")
        self.menu_type.pack(pady=(0, 10))
        self.menu_type.set("Mensuel") #Sélectionne le type de bilan mensuel par défaut. 

        #Crée un cadre pour placer tous les boutons sur la meme ligne.
        self.cadre_boutons = ctk.CTkFrame(self.zone)
        self.cadre_boutons.pack(fill="x", padx=20, pady=10)

        #Crée un bouton pour exporter les stats du Wrapped.
        self.bouton_export = ctk.CTkButton(self.cadre_boutons, text="Exporter les statistiques", width=170, height=45, command=self.exporter_csv, state="disabled")
        self.bouton_export.pack(side="right", padx=10, pady=10)

        #Crée le cadre de recherche.
        self.cadre_recherche = ctk.CTkFrame(self.cadre_boutons, fg_color="transparent") #fg_color transparent pour que le cadre ne soit pas visible.
        self.cadre_recherche.pack(side="left", pady=10, padx=5)

        #Crée le champ de recherche.
        self.champ_recherche = ctk.CTkEntry(self.cadre_recherche, placeholder_text="Nom de l'utilisateur", width=200, height=45)
        self.champ_recherche.pack(side="left", padx=5)

        #Crée le bouton de recherche.
        self.bouton_recherche = ctk.CTkButton(self.cadre_recherche, text="Rechercher", width=140, height = 45, command=self.rechercher_utilisateur)
        self.bouton_recherche.pack(side="left", padx=5)

        #Crée une étiquette pour les messages d'erreurs de recherche.
        self.label_message = ctk.CTkLabel(self.zone, text="")
        self.label_message.pack()

        #Crée une liste pour afficher les suggestions d'utilisateurs pendant la recherche.
        self.liste_suggestions = tk.Listbox( self.zone,
            width=30,
            height=5,
            font=("Arial", 13),
            bg="#e3edf8", #Définit la couleur de fond de la liste.
            fg="#202c3a", #Définit la couleur du texte des utilisateurs.
            selectbackground="#3b8ed0", #Définit la couleur de fond de la suggestion sélectionnée.
            selectforeground="white", #Définit la couleur du texte de la suggestion sélectionnée.
            relief="flat", #Enlève l'effet de relief autour de la liste.
            bd=0, #Définit l'épaisseur de la bordure de la liste à 0.
            activestyle="none", #Enlève l'effet visuel supplémentaire sur l'élément actif.
            highlightthickness=0 #Enlève la bordure bleue autour de la liste quand elle est sélectionnée.
            )

        #Détecte quand le user écrit dans la recherche.
        #La méthode bind() de Tkinter surveille un événement et exécute la méthode associée lorsqu'il se produit.
        #KeyRelease est un type d'événement qui détecte le relâchement d'une touche du clavier.
        self.champ_recherche.bind("<KeyRelease>", self.actualiser_suggestions)

        #Détecte quand une seggestion est sélectionné.
        self.liste_suggestions.bind("<<ListboxSelect>>", self.selectionner_suggestion)

        #Crée le cadre des sélecteurs de la période.
        self.cadre_periode = ctk.CTkFrame(self.cadre_boutons, fg_color="transparent") #fg_color transparent pour que le cadre ne soit pas visible.
        self.cadre_periode.pack(side="left", pady=10, padx=5) #Fill"x" etire horizontalement.
        
        #Affiche le titre du sélecteur d'année.
        label_annee = ctk.CTkLabel(self.cadre_periode, text="Année :")
        label_annee.pack(side="left", padx=5, pady=10)

        #Crée le menu déroulant des années.
        self.menu_annee = ctk.CTkOptionMenu(self.cadre_periode, values=["-"], width=130, height=45, state="disabled", command=self.changer_annee)
        self.menu_annee.pack(side="left", padx=5)

        #Affiche le titre du sélecteur de mois.
        label_mois = ctk.CTkLabel(self.cadre_periode, text="Mois :")
        label_mois.pack(side="left", padx=5)

        #Crée le menu déroulant des mois.
        self.menu_mois = ctk.CTkOptionMenu(self.cadre_periode, values=["-"], width=130, height=45, state="disabled", command=self.changer_mois)
        self.menu_mois.pack(side="left", padx=5)

        #Crée le cadre contenant les 4 cases de stats.
        self.cadre_statistiques = ctk.CTkFrame(self.zone, fg_color="transparent")
        self.cadre_statistiques.pack(pady=10, padx=20, fill="x")

        #Permet aux 2 colonne d'avoir meme largeur.
        self.cadre_statistiques.grid_columnconfigure(0, weight=1)
        self.cadre_statistiques.grid_columnconfigure(1, weight=1)

        #Crée la case du nb écoutes.
        self.label_ecoutes = self.creer_case_statistiques("Nombre d'écoutes", 0, 0)

        #Crée la case du nb minutes.
        self.label_minutes = self.creer_case_statistiques("Nombre de minutes", 0, 1)

        #Crée la case du nb artistes.
        self.label_artistes = self.creer_case_statistiques("Nombre d'artistes différents", 1, 0)

        #Crée la case du nb chansons.
        self.label_chansons = self.creer_case_statistiques("Nombre de chansons différentes", 1, 1)

        #Crée un cadre dans la zone scrolable pour afficher les
        #2 graphs de Wrapped.
        self.cadre_graphiques = ctk.CTkFrame(self.zone, fg_color="transparent") #fg_color transparent pour que le cadre ne soit pas visible.
        self.cadre_graphiques.pack(pady=10, padx=10, fill="x")

        #Permet aux 2 colonnes des graph d'avoir meme largeur.
        self.cadre_graphiques.grid_columnconfigure(0, weight=1)
        self.cadre_graphiques.grid_columnconfigure(1, weight=1)

        #Crée le cadre du graph des artistes à gauche.
        self.cadre_graph_artistes = ctk.CTkFrame(self.cadre_graphiques, fg_color="transparent") #fg_color transparent pour que le cadre ne soit pas visible.
        self.cadre_graph_artistes.grid(row=0, column=0, padx=5, pady=10, sticky="nsew") #sticky="nsew" permet au cadre de s'étirer dans les 4 directions pour remplir sa case.

        #Crée le cadre du graph des chansons à droite.
        self.cadre_graph_chansons = ctk.CTkFrame(self.cadre_graphiques, fg_color="transparent") #fg_color transparent pour que le cadre ne soit pas visible.
        self.cadre_graph_chansons.grid(row=0, column=1, padx=5, pady=10, sticky="nsew") #sticky="nsew" permet au cadre de s'étirer dans les 4 directions pour remplir sa case.

        #Crée un cadre pour afficher  les 3 classements sous les graphiques.
        self.cadre_classements = ctk.CTkFrame(self.zone, fg_color="transparent") #fg_color transparent pour que le cadre ne soit pas visible.
        self.cadre_classements.pack(pady=(5, 20), padx=10, fill="x")

        #Permet aux 3 colonnes d'avoir la meme largeur.
        for colonne in range(3):
            self.cadre_classements.grid_columnconfigure(colonne, weight=1)

        #Crée la case du classement de la chanson préféré.
        #Récupère les deux labels retournés par creer_case_classement() pour pouvoir modifier leur texte plus tard.
        self.label_top_chanson, self.label_details_chanson = self.creer_case_classement("Chanson préférée", 0)

        #Crée la case du classement de l'artiste préféré.
        #Récupère les deux labels retournés par creer_case_classement() pour pouvoir modifier leur texte plus tard.
        self.label_top_artiste, self.label_details_artiste = self.creer_case_classement("Artiste préféré", 1)

        #Crée la case du classement des écoutes.
        #Récupère les deux labels retournés par creer_case_classement() pour pouvoir modifier leur texte plus tard.
        self.label_top_minutes, self.label_details_minutes = self.creer_case_classement("Minutes d'écoute", 2)


    #Crée une case pour afficher le titre et la valeur d'une stats.
    def creer_case_statistiques(self, titre, ligne , colonne):

        #Crée le cadre de la stats.
        cadre = ctk.CTkFrame(self.cadre_statistiques)
        cadre.grid(row=ligne, column=colonne, padx=10, pady=10, sticky="nsew")

        #Affiche le titre de la statistique.
        label_titre = ctk.CTkLabel(cadre, text=titre)
        label_titre.pack(pady=(10, 0))

        #Crée une étiquette pour afficher la valeur de la statistique.
        #Son texte sera modifié plus tard dans afficher_bilan() avec configure().
        label_valeur = ctk.CTkLabel(cadre, text="-", font=("Arial", 30, "bold"))
        label_valeur.pack(pady=10)

        #Retourne l'étiquette pour pouboir modifier la valeur.
        return label_valeur

    #Crée une case pour afficher le classement d'un utilisateur.
    def creer_case_classement(self, titre, colonne):

        #Crée le cadre de la case.
        cadre = ctk.CTkFrame(self.cadre_classements)
        cadre.grid(row=0, column=colonne, padx=10, pady=10, sticky="nsew")

        #Affiche le titre du classement.
        label_titre = ctk.CTkLabel(cadre, text=titre, font=("Arial", 15, "bold"))
        label_titre.pack(pady=(15, 0))

        #Crée le label pour afficher le pourcentage.
        label_top = ctk.CTkLabel(cadre, text="-", font=("Arial", 30, "bold"))
        label_top.pack(pady=5)

        #Crée le label pour afficher le nom et la position.
        label_details = ctk.CTkLabel(cadre, text="-", font=("Arial", 13), wraplength=200, justify="center")
        label_details.pack(pady=(0, 15), padx=10)

        #Retourne les 2 labels pour pouvoir modifier leurs texte.
        return label_top, label_details

    #Réinitialise les sélections et stats afficher.
    def mettre_a_jour_bilan(self):

        self.utilisateur = None
        self.annee = None
        self.mois = None
        self.ecoutes = []

        #Réinitialise le menu de années.
        self.menu_annee.configure(values=["-"], state="disabled")
        self.menu_annee.set("-")

        #Réinitialise le menu des mois.
        self.menu_mois.configure(values=["-"], state="disabled")
        self.menu_mois.set("-")

        #Réinitialise le titre.
        self.titre.configure(text="MusicStats Wrapped")

        #Réinitialise le sous-titre.
        self.sous_titre.configure(text="Sélectionnez un utilisateur et une période pour afficher le bilan.")

        #Efface les stats afficher.
        self.label_ecoutes.configure(text="-")
        self.label_minutes.configure(text="-")
        self.label_artistes.configure(text="-")
        self.label_chansons.configure(text="-")

        #Réinitialise les 3 pourcentages.
        self.label_top_chanson.configure(text="-")
        self.label_top_artiste.configure(text="-")
        self.label_top_minutes.configure(text="-")

        #Efface les détails des anciens classements.
        self.label_details_chanson.configure(text="-")
        self.label_details_artiste.configure(text="-")
        self.label_details_minutes.configure(text="-")

        # winfo_children() retourne la liste des éléments contenus dans le cadre.
        # Parcourt cette liste et supprime chaque élément avec destroy(). 
        for graph in self.cadre_graph_artistes.winfo_children():
            graph.destroy()

        for graph in self.cadre_graph_chansons.winfo_children():
            graph.destroy()

        #Désactive le bouton pour exporter quand on réinitialise le bilan.
        self.bouton_export.configure(state="disabled")

    #Change le type de bilan entre mensuel et annuel.
    def changer_type_bilan(self, type_bilan):

        #Enregistre le type de bilan sélectionné.
        self.type_bilan = type_bilan

        #Vérifie si un utilisateur et une année sont sélectionnés.
        if self.utilisateur is None or self.annee is None:
            return

        #Met à jour le bilan selon le type choisi.
        self.changer_annee(str(self.annee))

    #Met à jour le bilan quand le user change de mois.
    def changer_mois(self, mois):

        #Change le mois sélevtionné en un nombre entier pour
        # pouvoir l'utiliser dans les calculs.
        self.mois = int(mois)

        #Met à jour les stats.
        self.afficher_bilan()

    #Met à jour les mois disponibles pour l'année sélectionné.
    def changer_annee(self, annee):

        #Change l'année sélectionné en nombre entier.
        self.annee = int(annee)

        #Vérifie si l'utilisateur veut un bilan annuel.
        if self.type_bilan == "Annuel":

            #Aucun mois pour un bilan annuel.
            self.mois = None

            #Désactive le menu des mois.
            self.menu_mois.configure(state="disabled")

            #Affiche "Toute l'année" sur le bouton.
            self.menu_mois.set("Toute l'année")

            #Affiche le bilan annuel.
            self.afficher_bilan()
            return

        #Récupère les mois disponibles pour cette année.
        mois = self.bilan.mois_disponibles(self.utilisateur, self.annee)

        valeurs = []

        #Convertit les numéros de mois en chaine de catactères.
        for numero in mois:
            valeurs.append(str(numero))

        #Met à jour le menu des mois.
        self.menu_mois.configure(values=valeurs, state="normal")

        #Sélectionne le premier mois dispo.
        self.menu_mois.set(valeurs[0])

        #Met à jour le bilan.
        self.changer_mois(valeurs[0])

    #Affiche les users correspondant au texte recherché.
    #Le paramètre evenement est nécessaire car bind() transmet automatiquement
    #un événement à la méthode, même si on ne l'utilise pas.
    def actualiser_suggestions(self, evenement):

        #Effaceles anciennes suggestions du premier element au denier "end".
        self.liste_suggestions.delete(0, "end")

        #Récupère le texte écrit dans la recherche.
        texte = self.champ_recherche.get().strip().lower() #strip() retire les espaces au début et à la fin du nom.

        #Cache la liste si le champ est vide.
        if texte == "":
            self.liste_suggestions.pack_forget() #"Pack_forget()"Cache la liste des suggestions sans la supprimer de l'interface.
            return

        nombre = 0

        #Parcourt tous les utilisateurs de la collection.
        for utilisateur in self.collection.utilisateurs.values():

            #Vérifie si le nom de l'utilisateur contient le texte recherché.
            if texte in utilisateur.nom.lower():

                #Ajoute le nom de l'utilisateur à la liste des suggestions.
                self.liste_suggestions.insert("end", utilisateur.nom)

                nombre += 1

                #Limite le nombre de suggestions à 5.
                if nombre >= 5:
                    break

        if nombre > 0:

            #Ajuste la hauteur de la liste selon le nombre de suggestions.
            self.liste_suggestions.configure(height=nombre)
            self.liste_suggestions.pack(before=self.label_message, anchor="w", padx=45, pady=(0, 5)) #"Before"Place la liste des suggestions avant self.label_message verticalement donc plus haut ds la page.
        else:
            self.liste_suggestions.pack_forget() #Cache la liste si aucune suggestion n'est trouvée.

    #Sélectionne un user parmi les suggestions.
    #Le paramètre evenement est nécessaire car bind() transmet automatiquement
    #un événement quand une suggestion est sélectionnée, même si on ne l'utilise pas.
    def selectionner_suggestion(self, evenement):

        #Récupère la position de la suggestion sélectionnée.
        #curselection() récupère l'indice de l'élément sélectionné dans la Listbox
        #sous forme de tuple avec seulement un element ds le tuple. Tkinter sait 
        #quel élément a été sélectionné après le clic, c'est grader en memoire par Tkinter.
        selection = self.liste_suggestions.curselection() 

        if len(selection) == 0:
            return

        #Récupère le nom de l'utilisateur sélectionné.
        nom = self.liste_suggestions.get(selection[0]) #curselection() retourne un tuple contenant les indices sélectionnés.si un seul élément est sélectionné, le tuple contient un seul indice, par exemple (1,).

        #Remplace le texte de la recherche par le nom sélectionné.
        self.champ_recherche.delete(0, "end")
        self.champ_recherche.insert(0, nom) #0 est la position ou on insert le nom.

        #Cache les suggestions.
        self.liste_suggestions.pack_forget()

        #Recherche automatiquement ce user.
        self.rechercher_utilisateur()

    #Rechercher un utilisateur et préparation de ses périodes dispo.
    def rechercher_utilisateur(self):

        #Récupère le nom écrit dans le champ de recherche.
        nom = self.champ_recherche.get().strip() #strip() retire les espaces au début et à la fin du nom.

        #Cache les suggestions lorsque une recherche est faite.
        self.liste_suggestions.pack_forget()

        #Réinitialise le bilan.
        self.mettre_a_jour_bilan()

        #Recherche l'utilisateur sans tenir compte des majuscules.
        for utilisateur in self.collection.utilisateurs.values():
            if utilisateur.nom.lower() == nom.lower():
                self.utilisateur = utilisateur
                break

        #Vérifie si un utilisateur a été trouvé.
        if self.utilisateur is None:
            self.label_message.configure(text="Utilisateur introuvable.", text_color="red")
            return

        #Récupère les années dispo.
        annees = self.bilan.annees_disponibles(self.utilisateur)

        if len(annees) == 0:
            self.label_message.configure(text="Aucune écoute disponible pour cet utilisateur.", text_color="red")
            return

        valeurs = []

        #Convertit les années en chaine de caracteres.
        for annee in annees:
            valeurs.append(str(annee))

        #Met à jour le menu des années.
        self.menu_annee.configure(values=valeurs, state="normal")

        #Sélectionne la première année dispo.
        self.menu_annee.set(valeurs[0])

        #Efface le message d'erreur.
        self.label_message.configure(text="", text_color="black")

        #Affiche le bilan de la première période dispo.
        self.changer_annee(valeurs[0])

    #Calcul et affcihe les stats de la période sélectionné.
    def afficher_bilan(self):

        #Vérifie si un user est sélectionné.
        if self.utilisateur is None:
            return

        #Affiche le nom de l'utilisateur dans le titre.
        self.titre.configure(text="MusicStats Wrapped de " + self.utilisateur.nom)

        #Récupère les écoutes de la période sélectionné.
        self.ecoutes = self.bilan.filtrer_ecoutes(self.utilisateur, self.annee, self.mois)
        
        #Récupère le dictionnaire des stats.
        statistiques = self.bilan.calculer_statistiques(self.ecoutes)
        
        #Affiche le nombre d'écoutes.
        self.label_ecoutes.configure(text=str(statistiques["nombre_ecoutes"]))

        #Affiche le nom de la période dans le sous-titre.
        if self.type_bilan == "Annuel":
            self.sous_titre.configure(text="Bilan annuel - " + str(self.annee))
        else:
            self.sous_titre.configure(text="Bilan mensuel - " + str(self.annee) + " / " + str(self.mois))

        #Affiche le nombre de minutes avec 2 décimales.
        self.label_minutes.configure(text=str(round(statistiques["nombre_minutes"], 2)))

        #Affiche le nombre d'artistes différents.
        self.label_artistes.configure(text=str(statistiques["nombre_artistes"]))
        
        #Affiche les nombre de chansons différentes.
        self.label_chansons.configure(text=str(statistiques["nombre_chansons"]))

        #Met à jour les graph de la période.
        self.afficher_graphiques()

        #Met à jour les 3 classements de la période.
        self.afficher_classements()

        #Active le bouton pour exporter si la période contient des écoutes.
        if len(self.ecoutes) > 0:
            self.bouton_export.configure(state="normal")
        else:
            self.bouton_export.configure(state="disabled")

    #Affiche les graphiques des artistes et chansons préférés.
    def afficher_graphiques(self):

        #Suprime les anciens graph qui sont ds le cadre.
        for graph in self.cadre_graph_artistes.winfo_children(): # winfo_children() retourne la liste des éléments contenus dans le cadre.
            graph.destroy()

        for graph in self.cadre_graph_chansons.winfo_children(): # winfo_children() retourne la liste des éléments contenus dans le cadre.
            graph.destroy()

        #Vérifie si la période contient des écoutes.
        if len(self.ecoutes) == 0:

            message = ctk.CTkLabel(self.cadre_graph_artistes, text="Aucune écoute disponible pour cette période.")
            message.pack(pady=20)
            return

        #Récupère un dictionnaire contenant la liste des noms des artistes
        #et la liste de leurs nombres d'écoutes pour créer le graphique circulaire.
        repartition = self.bilan.repartition_artistes(self.ecoutes)

        #Crée le graph circulaire des artistes.
        graph_artistes = self.graphiques.graphique_repartition_artistes_wrapped(repartition)

        #Met le graph ds le cadre de Wrapped.
        self.canvas_artistes = FigureCanvasTkAgg(graph_artistes, master=self.cadre_graph_artistes) #master indique dans quel cadre mettre l'objet donner a FigureCanvas.

        #Dessine et affiche le graph.
        self.canvas_artistes.draw()
        self.canvas_artistes.get_tk_widget().pack(pady=10) # get_tk_widget() récupère le widget Tkinter associé au graphique pour pouvoir l'afficher dans le cadre avec pack().

        #Ferme la figure Matplotlib.
        plt.close(graph_artistes)

        #Récupère le top 5 des chansons de la période.
        classement = self.bilan.top_chansons(self.ecoutes)

        #Crée le graph des chansons à barre.
        graph_chansons = self.graphiques.graphique_top_chansons_wrapped(classement)

        #Met le graph ds le cadre de Wrapped.
        self.canvas_chansons = FigureCanvasTkAgg(graph_chansons, master=self.cadre_graph_chansons)

        #Dessine et affiche le graph.
        self.canvas_chansons.draw()
        self.canvas_chansons.get_tk_widget().pack(pady=10)

        #Ferme la figure Matplotlib.
        plt.close(graph_chansons)

    #Calcul et affiche les 3 classements du user.
    def afficher_classements(self):

        #Vérifie si le user possède des écoutes pour cette période.
        if len(self.ecoutes) == 0:

            #Efface les anciens pourcentages.
            self.label_top_chanson.configure(text="-")
            self.label_top_artiste.configure(text="-")
            self.label_top_minutes.configure(text="-")

            #Efface les anciens détails.
            self.label_details_chanson.configure(text="-")
            self.label_details_artiste.configure(text="-")
            self.label_details_minutes.configure(text="-")

            return

        #Récupère la chanson la plus écouté pendant la période.
        classement_chansons = self.bilan.top_chansons(self.ecoutes, 1) #1 pour récupérer seulement la première chanson.
        chanson = classement_chansons[0][0] #Récupère l'objet Chanson de la première position. Premier 0 pour premier tuple et deuxieme 0 pour premier element du tuple donc la chanson (le deuxieme element du tuple est nb ecoute de la chanson).

        #Calcul la position parmi les user qui ont écouté la chanson.
        resultat_chanson = self.classement.classement_chanson(self.utilisateur, chanson, self.annee, self.mois)

        #Affiche un message si l'utilisateur est le seul auditeur.
        if resultat_chanson["total"] == 1:
            self.label_top_chanson.configure(text="Seul auditeur")

        else:
            #Affiche le pourcentage du classement si plus de un utilisateur.
            self.label_top_chanson.configure(text="Top " + str(resultat_chanson["pourcentage"]) + "%")

        #Affiche le nom de la chanson et la position de l'utilisateur.
        self.label_details_chanson.configure(text=chanson.titre + " - " + chanson.artiste.nom + "\nRang : " + str(resultat_chanson["position"]) + " sur " + str(resultat_chanson["total"]) + " utilisateurs")

        #Récupère l'artiste le plus écouté pendant la période.
        classement_artistes = self.bilan.top_artistes(self.ecoutes, 1) #1 pour récupérer seulement le premier artiste.
        artiste = classement_artistes[0][0] #Récupère l'objet Artiste de la première position.

        #Calcul la position parmi les user qui ont écouté l'artiste.
        resultat_artiste = self.classement.classement_artiste(self.utilisateur, artiste, self.annee, self.mois)

        #Affiche un message si l'utilisateur est le seul auditeur.
        if resultat_artiste["total"] == 1:
            self.label_top_artiste.configure(text="Seul auditeur")

        else:
            #Affiche le pourcentage du classement de l'artiste si au moins 2 auditeurs.
            self.label_top_artiste.configure(text="Top " + str(resultat_artiste["pourcentage"]) + "%")

        #Affiche le nom de l'artiste et la position de l'utilisateur.
        self.label_details_artiste.configure(text=artiste.nom + "\nRang : " + str(resultat_artiste["position"]) + " sur " + str(resultat_artiste["total"]) + " utilisateurs")

        #Calcul le classement du user selon ses minutes d'écoutes.
        resultat_minutes = self.classement.classement_minutes(self.utilisateur, self.annee, self.mois)

        #Vérifie si des durées sont dispo pour la période.
        if resultat_minutes is None:
            self.label_top_minutes.configure(text="-")
            self.label_details_minutes.configure(text="Aucune durée disponible pour cette période.")

        else:

            #Récupère les minutes d'écoute du user.
            minutes = round(self.bilan.nombre_minutes(self.ecoutes), 1)

            #Affiche le pourcentage du classement des minutes.
            self.label_top_minutes.configure(text="Top " + str(resultat_minutes["pourcentage"]) + "%")

            #Affiche les minutes et la position parmi tous les useer.
            self.label_details_minutes.configure(text=str(minutes) + " minutes " + "\nRang : " + str(resultat_minutes["position"]) + " sur " + str(resultat_minutes["total"]) + " utilisateurs")

    #Prépare les stats et les classements du Wrapped pour le CSV.
    #Utilise une liste de dictionnaires plutôt qu'une liste de listes
    #pour que Pandas utilise directement les clés des dictionnaires
    #comme noms de colonnes lors de la création du DataFrame.
    def preparer_donnees_export(self):

        #Crée une liste pour enregistrer chaque ligne du CSV.
        lignes = []

        #Récupère les 4 stats de la période.
        statistiques = self.bilan.calculer_statistiques(self.ecoutes)

        #Regroupe les noms et les valeurs stats.
        donnees = [
            ("Nombre d'écoutes", statistiques["nombre_ecoutes"]),
            ("Minutes", round(statistiques["nombre_minutes"], 2)),
            ("Artistes différents", statistiques["nombre_artistes"]),
            ("Chansons différentes", statistiques["nombre_chansons"])
        ]

        #Ajoute les stats générales.
        for nom, valeur in donnees:

            lignes.append({
                "utilisateur": self.utilisateur.nom,
                "annee": self.annee,
                "mois": self.mois,
                "type_bilan": self.type_bilan,
                "catégorie": "Statistiques",
                "nom": nom,
                "valeur": valeur
            })

        #Récupère le top 5 des artistes.
        classement_artistes = self.bilan.top_artistes(self.ecoutes)

        position = 1

        #Ajoute chaque artistes et son nombre d'écoutes.
        for artiste, nombre in classement_artistes:

            lignes.append({
                "utilisateur": self.utilisateur.nom,
                "annee": self.annee,
                "mois": self.mois,
                "type_bilan": self.type_bilan,
                "catégorie": "Top Artistes",
                "nom": artiste.nom,
                "valeur": nombre,
                "position": position
            })

            position += 1

        #Récupère le top 5 des chansons.
        classement_chansons = self.bilan.top_chansons(self.ecoutes)

        position = 1

        #Ajoute chaque chanson et son nombre d'écoutes.
        for chanson, nombre in classement_chansons:

            lignes.append({
                "utilisateur": self.utilisateur.nom,
                "annee": self.annee,
                "mois": self.mois,
                "type_bilan": self.type_bilan,
                "catégorie": "Top Chansons",
                "nom": chanson.titre + " - " + chanson.artiste.nom, #pour eviter de se melanger entre 2 chansons du meme titre.
                "valeur": nombre,
                "position": position
            })

            position += 1

        #Retourne les lignes qui seront enregistrés ds le CSV.
        return lignes

    #Exporte automatiquement le Wrapped dans un CSV enregistré
    #dans le meme dossier que le programme.
    def exporter_csv(self):

        #Vérifie si un utilisateur est sélectionné.
        if self.utilisateur is None:
            return

        #Détermine le nom de la période.
        periode = str(self.mois)

        if self.type_bilan == "Annuel":
            periode = "annuel"

        #Crée le nom du fichier CSV.
        nom_fichier = ("wrapped_" + self.utilisateur.nom + "_" + str(self.annee) + "_" + periode + ".csv")

        #Prépare les données à exporter.
        donnees = self.preparer_donnees_export()

        #Enregistre le fichier CSV.
        gestionnaire = GestionnaireCSV()
        reussi = gestionnaire.exporter_statistiques(nom_fichier, donnees)

        #Affiche un message selon resultat.
        if reussi:
            self.label_message.configure(text="Stats exportées dans " + nom_fichier, text_color="green")
        else:
            self.label_message.configure(text="Erreur lors de l'exportation.", text_color="red")