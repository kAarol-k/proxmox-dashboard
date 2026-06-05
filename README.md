# Proxmox Dashboard

Webowy dashboard do monitorowania Proxmox VE — węzły, VM/LXC, storage, sieć, usługi, backupy, zadania i wykresy historyczne.

**Stack:** Python · FastAPI · Chart.js · Docker

![screenshot](https://img.shields.io/badge/PVE-9.x-orange) ![python](https://img.shields.io/badge/Python-3.12-blue) ![license](https://img.shields.io/badge/license-MIT-green)

---

## Wymagania

- Proxmox VE 7+ 
- Docker + Docker Compose **lub** Python 3.10+

---

## Uruchomienie przez Docker (zalecane)

### 1. Sklonuj repozytorium

```bash
git clone https://github.com/kAarol-k/proxmox-dashboard.git
cd proxmox-dashboard
```

### 2. Utwórz plik `.env`

```bash
cp .env.example .env
```

Edytuj `.env` i uzupełnij dane swojego serwera Proxmox:

```env
PROXMOX_HOST=192.168.1.99
PROXMOX_USER=root@pam
PROXMOX_PASS=twoje_haslo
PROXMOX_TOKEN_NAME=
PROXMOX_TOKEN_VALUE=
```

### 3. Uruchom

```bash
docker-compose up -d
```

Dashboard dostępny pod: **http://localhost:8765**

---

## Uruchomienie bez Dockera

### 1. Sklonuj i wejdź do katalogu

```bash
git clone https://github.com/kAarol-k/proxmox-dashboard.git
cd proxmox-dashboard
```

### 2. Zainstaluj zależności

```bash
pip install proxmoxer fastapi uvicorn requests python-dotenv
```

### 3. Utwórz plik `.env`

```bash
cp .env.example .env
# edytuj .env i uzupełnij dane
```

### 4. Uruchom serwer

```bash
uvicorn main:app --host 0.0.0.0 --port 8765
```

Dashboard dostępny pod: **http://localhost:8765**

---

## Logowanie przez API Token (zamiast hasła)

Bezpieczniejsza alternatywa dla hasła:

1. W panelu Proxmox: **Datacenter → Permissions → API Tokens → Add**
   - User: `root@pam`
   - Token ID: `dashboard`
   - Odznacz _Privilege Separation_

2. Skopiuj wygenerowany token i uzupełnij `.env`:

```env
PROXMOX_USER=root@pam
PROXMOX_PASS=
PROXMOX_TOKEN_NAME=dashboard
PROXMOX_TOKEN_VALUE=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

---

## Zmienne środowiskowe

| Zmienna | Opis | Wymagana |
|---|---|---|
| `PROXMOX_HOST` | IP lub hostname serwera Proxmox | ✅ |
| `PROXMOX_USER` | Użytkownik, np. `root@pam` lub `user@pve` | ✅ |
| `PROXMOX_PASS` | Hasło użytkownika | jeśli brak tokena |
| `PROXMOX_TOKEN_NAME` | Nazwa API tokena | opcjonalnie |
| `PROXMOX_TOKEN_VALUE` | Wartość API tokena | opcjonalnie |

---

## Funkcje

| Zakładka | Co pokazuje |
|---|---|
| **Przegląd** | KPI klastra, karty węzłów, top VM wg CPU |
| **Węzły** | CPU, RAM, SWAP, dysk, load avg, kernel, uptime |
| **VM / LXC** | Tabela wszystkich maszyn z metrykami, tagi, filtrowanie |
| **Storage** | Pule dyskowe z wykorzystaniem |
| **Sieć** | Interfejsy sieciowe węzłów (IP, bridge, status) |
| **Usługi** | Status usług systemd Proxmoxa |
| **Backupy** | Lista backupów z rozmiarem i datą |
| **Zadania** | Historia zadań z filtrowaniem po typie i statusie |
| **Wykresy** | CPU, RAM, SWAP, Load, Sieć — dla węzła lub per VM/LXC z date-range pickerem |

---

## Aktualizacja

```bash
git pull
docker-compose up -d --build
```
