# 🎙️ Voice-to-Text - Mode Push-to-Talk

## 🚀 Utilisation Ultra-Rapide

### Scripts Disponibles dans Raycast

1. **PTT Voice Raw** 🎤 - Transcription brute
2. **PTT Email** ✉️ - Email professionnel formaté
3. **PTT Slack** 💬 - Message Slack concis
4. **PTT AI Prompt** 🤖 - Prompt structuré pour IA
5. **PTT Document** 📄 - Document avec structure Minto

---

## 🎮 Comment Utiliser

### Workflow Simple

```
1. Lancez un script PTT dans Raycast (ex: "PTT Email")

2. Vous voyez :
   🎙️  PUSH-TO-TALK MODE
   ==================================================
   
   ⬇️  HOLD SPACE BAR to record
   ⬆️  RELEASE SPACE BAR to stop

3. MAINTENEZ la barre d'ESPACE enfoncée

4. PARLEZ (vous voyez "🔴 RECORDING IN PROGRESS...")

5. RELÂCHEZ la barre d'ESPACE quand vous avez fini

6. Le résultat s'affiche dans Raycast :
   ============================================================
   📋 RESULT (copied to clipboard)
   ============================================================

   [Votre texte formaté ici]

   ============================================================

7. Le texte est automatiquement copié → Collez avec ⌘+V
```

---

## ⚡ Raccourcis Clavier Recommandés

Configurez des hotkeys dans Raycast pour un accès instantané :

| Script | Hotkey Suggérée | Usage |
|--------|----------------|-------|
| PTT Voice Raw | ⌘ + ⇧ + R | Transcription rapide |
| PTT Email | ⌘ + ⇧ + E | Dicter un email |
| PTT Slack | ⌘ + ⇧ + S | Message Slack |
| PTT AI Prompt | ⌘ + ⇧ + P | Créer un prompt IA |
| PTT Document | ⌘ + ⇧ + D | Note structurée |

### Comment Configurer

1. Raycast → Script Commands
2. Clic droit sur le script
3. "Record Hotkey"
4. Appuyez sur votre combinaison

---

## 📝 Exemples d'Utilisation

### Email Professionnel

```
⌘ + ⇧ + E → Hold SPACE → "Je voudrais proposer une réunion 
pour discuter du projet X la semaine prochaine" → Release

Résultat :
---
Objet : Proposition de réunion - Projet X

Bonjour,

Je souhaite organiser une réunion la semaine prochaine pour 
échanger sur le projet X...
---
```

### Message Slack

```
⌘ + ⇧ + S → Hold SPACE → "Le déploiement est terminé, 
tout fonctionne correctement" → Release

Résultat :
---
**Déploiement terminé** ✅

Tout fonctionne correctement.
---
```

---

## ⚙️ Permissions Requises

- **Microphone** : Pour Sox (enregistrement audio)
- **Accessibilité** : Pour pynput (détection barre d'espace)

Raycast demandera automatiquement les permissions au premier lancement.

---

## 💡 Astuces

1. **Parlez naturellement** - L'IA reformule selon votre style
2. **Contexte automatique** - Choisissez le bon script selon votre besoin
3. **Vocabulaire personnalisé** — la liste `CUSTOM_VOCAB` dans `voice_ptt.py` guide la transcription
4. **Fichiers sauvegardés** - Tout est dans `~/Documents/VoiceNotes/`

---

## 🎯 Workflow Optimal

**Avant** : Taper un email = 3-5 minutes

**Maintenant** : 
- ⌘ + ⇧ + E (1 sec)
- Hold SPACE + parler (10-30 sec)
- Release (1 sec)
- ⌘ + V pour coller (1 sec)

**Total : ~15-35 secondes** 🚀

---

Décembre 2025
