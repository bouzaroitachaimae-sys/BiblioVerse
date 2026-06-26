# 📚 BiblioVerse

**BiblioVerse** est une application web de gestion de bibliothèque développée avec Django. Elle permet aux utilisateurs de consulter un catalogue de livres, de les emprunter, et aux administrateurs de gérer l'ensemble du système (utilisateurs, livres, emprunts).

## ✨ Fonctionnalités

- 👤 **Gestion des comptes** : inscription, connexion, profils utilisateurs, réinitialisation de mot de passe, notifications
- 📖 **Catalogue de livres** : consultation, recherche, fiches détaillées avec couvertures
- 🔄 **Gestion des emprunts** : réservation, emprunt, retour de livres
- 🛠️ **Interface d'administration** : gestion des utilisateurs, des livres et des emprunts
- 🔌 **API REST** : endpoints disponibles pour les comptes, livres et emprunts

## 🏗️ Architecture

Le projet est structuré en trois applications Django principales :

| Application | Description |
|---|---|
| `accounts` | Gestion des utilisateurs, authentification, profils et notifications |
| `books` | Gestion du catalogue de livres (CRUD, recherche, médias) |
| `rentals` | Gestion des emprunts et réservations de livres |

## 🛠️ Stack technique

- **Backend** : Django (Python)
- **Base de données** : SQLite
- **Frontend** : Templates Django (HTML/CSS)
- **API** : Django REST Framework

## 🚀 Installation

### Prérequis
- Python 3.x installé

### Étapes

1. **Cloner le dépôt**
