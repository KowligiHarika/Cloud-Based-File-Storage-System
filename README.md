# Cloud-Based File Storage System

**Live demo:** https://cloud-file-storage-demo.onrender.com

A beginner-friendly Flask file manager with two modes:
- **Local demo mode** (default): stores files on your computer; no Azure account needed.
- **Azure mode**: stores files in Azure Blob Storage.

## Features
- Upload, list, download and delete files.
- File extension allow-list and 5 MB upload limit.
- Unique stored names to avoid accidental overwrites.
- Azure Blob Storage integration through environment variables.

## Run locally
1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Run `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and set a secret key.
5. Run `python app.py`.
6. Open `http://127.0.0.1:5000`.

The app defaults to local demo mode. For a real deployment, turn off Flask debug mode, use a strong secret, add authentication/authorization, configure HTTPS, and review Azure storage access policies.

## Enable Azure Blob Storage
1. Create an Azure Storage Account and a private Blob container.
2. Copy the storage connection string from the Azure portal.
3. Set `STORAGE_MODE=azure`, `AZURE_STORAGE_CONNECTION_STRING`, and optionally `AZURE_STORAGE_CONTAINER`.
4. Install dependencies and run the app again.

**Cost and security:** Azure resources can incur charges. Check current pricing, budgets and free-account limits before creating resources. Never commit `.env` or connection strings to GitHub. This starter does not include user authentication, so do not expose it publicly as-is.
