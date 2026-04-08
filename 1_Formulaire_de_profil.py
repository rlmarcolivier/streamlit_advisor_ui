import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Profil Investisseur", layout="wide")
st.title("📊 Questionnaire – Profil d'investisseur")

# ==================== INFORMATIONS CLIENT ====================
st.header("Informations du client")

omni_checkbox = st.checkbox("Omniresponsable", value=False)
cb1 = "Oui" if omni_checkbox else "Non"

def verif_montant(v):
    if v:
        try:
            valeur = float(v.replace(",", ""))
            if valeur > 0:
                st.success(f"Montant valide : {valeur:.2f} $")
            else:
                st.error("Doit être positif.")
        except ValueError:
            st.error("Format invalide.")

valeur_net = st.text_input("Valeur nette du client ($) :")
verif_montant(valeur_net)

rev_fam = st.text_input("Revenu net du couple ($) :")
verif_montant(rev_fam)

rev_ann = st.text_input(
    "Revenu annuel approximatif avant impôts, provenant de toutes les sources pertinentes ($) :"
)
verif_montant(rev_ann)

q1 = st.selectbox(
    "1. Question 1", ["", "Rouge", "Bleu", "Vert", "Jaune"]
)

st.divider()

# ==================== PROFIL D'INVESTISSEUR ====================
types_comptes = [
    "Non enregistré", "CELI", "CELIAPP", "REER", "REER conjoint",
    "FERR", "CRI", "REEE No 1", "REEE No 2", "RVER", "Autre"
]

# Question 2
connaissance = st.selectbox(
    "2. Connaissances en placement",
    ["", "Faibles", "Moyennes", "Bonnes", "Élevées"]
)

st.divider()

# Création des onglets pour chaque type de compte
tabs = st.tabs(types_comptes)
rows = []

# Données Q6
df_tableau = pd.DataFrame({
    "Portefeuille": ["Portefeuille 1", "Portefeuille 2", "Portefeuille 3",
                     "Portefeuille 4", "Portefeuille 5", "Portefeuille 6"],
    "Pire rendement ($)": [100000, 92400, 90500, 84800, 80800, 76600],
    "Résultat attendu ($)": [102000, 103200, 104100, 105000, 105900, 106800],
    "Meilleur rendement ($)": [103000, 112200, 115300, 119300, 123700, 128200],
    "Pire (%)": [0.0, -7.6, -9.5, -15.2, -19.2, -23.4],
    "Attendu (%)": [2.0, 3.2, 4.1, 5.0, 5.9, 6.8],
    "Meilleur (%)": [3.0, 12.2, 15.3, 19.3, 23.7, 28.2]
})

for i, compte in enumerate(types_comptes):
    with tabs[i]:
        st.subheader(f"📁 {compte}")

        # ===== Q3-4 sur la même ligne, Q5 seul =====
        col1, col2 = st.columns(2)
        with col1:
            horizon = st.selectbox(
                "3. Quand prévoyez-vous commencer à retirer des sommes de vos placements ?",
                ["", "<3 ans", "3-5 ans", "5-10 ans", "10-15 ans", "15+ ans"],
                key=f"h_{i}"
            )
        with col2:
            periode = st.selectbox(
                "4. Sur quelle période prévoyez-vous effectuer les retraits de vos placements ?",
                ["", "Unique", "<3 ans", "3-5 ans", "5-9 ans", "10+ ans"],
                key=f"p_{i}"
            )

        risque = st.selectbox(
            "5. Tolérance au risque",
            ["", "Éviter pertes", "Inflation", "Battre inflation", "Croissance", "Risque élevé", "Max"],
            key=f"r_{i}"
        )

        st.divider()

        # ===== Q6 avec tableau + Altair + choix =====
        st.markdown("""
        **6. Portefeuille préféré**

        Le tableau ci-dessous présente des hypothèses de perte maximale, de résultat attendu et de gain maximal pour six portefeuilles hypothétiques sur une période d’un an.  
        En supposant un investissement initial de 100 000 $, quel portefeuille préféreriez-vous détenir ?
        """)

        # Affichage tableau avec montants
        st.table(df_tableau[["Portefeuille", "Pire rendement ($)", "Résultat attendu ($)", "Meilleur rendement ($)"]])

        col_gauche, col_droite = st.columns([3, 2])  # graphique moins large, choix plus large

        with col_gauche:
            st.markdown("### 📊 Graphique des portefeuilles")
            df_melt = df_tableau.melt(
                id_vars="Portefeuille",
                value_vars=["Pire (%)", "Attendu (%)", "Meilleur (%)"],
                var_name="Type",
                value_name="Rendement"
            )

            chart = alt.Chart(df_melt).mark_bar().encode(
                x=alt.X("Portefeuille:N", title="Portefeuille"),
                y=alt.Y("Rendement:Q", title="Rendement (%)"),
                color=alt.Color(
                    "Type:N",
                    scale=alt.Scale(
                        domain=["Pire (%)", "Attendu (%)", "Meilleur (%)"],
                        range=["red", "orange", "green"]
                    ),
                    legend=alt.Legend(title="Type de rendement")
                ),
                tooltip=["Portefeuille", "Type", "Rendement"]
            ).properties(height=250, width=500)

            st.altair_chart(chart, use_container_width=False)

        with col_droite:
            st.markdown("### Choix")
            options_portefeuilles = [""]  # pour selectbox
            for idx, row in df_tableau.iterrows():
                label = (
                    f"{row['Portefeuille']} | "
                    f"Pire: {row['Pire rendement ($)']:,.0f}$ | "
                    f"Attendu: {row['Résultat attendu ($)']:,.0f}$ | "
                    f"Meilleur: {row['Meilleur rendement ($)']:,.0f}$"
                )
                options_portefeuilles.append(label)

            selection = st.selectbox("Sélectionnez votre portefeuille :", options_portefeuilles, key=f"port_{i}")
            portefeuille = selection.split(" | ")[0] if selection != "" else ""

        st.divider()

        # ===== Q7-8 en 2 colonnes =====
        col7, col8 = st.columns(2)
        with col7:
            reaction = st.selectbox(
                "7. Réaction face à une forte baisse du marché",
                ["", "Tout vendre", "Partiel", "Attendre", "Rien faire", "Réinvestir"],
                key=f"react_{i}"
            )
        with col8:
            objectif = st.selectbox(
                "8. Objectif de placement",
                ["", "Sécurité", "Stabilité", "Croissance", "Élevée", "Max"],
                key=f"obj_{i}"
            )

        # ===== Stockage des réponses =====
        rows.append({
            "Compte": compte,
            "Connaissances": connaissance,
            "Horizon": horizon,
            "Periode": periode,
            "Risque": risque,
            "Portefeuille": portefeuille,
            "Reaction": reaction,
            "Objectif": objectif
        })

st.divider()

# ===== Affichage et export du DataFrame final =====
if st.button("Soumettre"):
    st.success("Formulaire soumis !")

    df = pd.DataFrame(rows)
    df_clean = df[(df.drop(columns=["Compte", "Connaissances"]) != "").any(axis=1)]

    # Ajouter les infos clients et Q1
    df_clean["Omniresponsable"] = cb1
    df_clean["Valeur nette ($)"] = valeur_net
    df_clean["Revenu couple ($)"] = rev_fam
    df_clean["Revenu annuel ($)"] = rev_ann
    df_clean["Q1"] = q1

    st.write("### 📋 DataFrame final")
    st.dataframe(df_clean, use_container_width=True)

    # Export CSV
    csv = df_clean.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Télécharger CSV", csv, "profil.csv", "text/csv")