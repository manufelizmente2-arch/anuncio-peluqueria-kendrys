#!/usr/bin/env python3
"""Sube un vídeo a YouTube usando la YouTube Data API v3 (OAuth 2.0)."""

import argparse
import os
import pickle

import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.errors
import googleapiclient.http
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
API_SERVICE_NAME = "youtube"
API_VERSION = "v3"

CLIENT_SECRETS_FILE = "client_secret.json"
TOKEN_FILE = "token.pickle"


def get_authenticated_service():
    credentials = None

    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "rb") as f:
            credentials = pickle.load(f)

    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
        else:
            if not os.path.exists(CLIENT_SECRETS_FILE):
                raise FileNotFoundError(
                    f"No se encontró '{CLIENT_SECRETS_FILE}' en esta carpeta. "
                    "Descárgalo desde Google Cloud Console (APIs y servicios > Credenciales)."
                )
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRETS_FILE, SCOPES
            )
            credentials = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "wb") as f:
            pickle.dump(credentials, f)

    return googleapiclient.discovery.build(
        API_SERVICE_NAME, API_VERSION, credentials=credentials
    )


def upload_video(youtube, file_path, title, description, tags, category, privacy):
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags.split(",") if tags else [],
            "categoryId": category,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = googleapiclient.http.MediaFileUpload(
        file_path, chunksize=-1, resumable=True
    )

    request = youtube.videos().insert(
        part=",".join(body.keys()), body=body, media_body=media
    )

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Subiendo... {int(status.progress() * 100)}%")

    print(f"Subida completa. Video ID: {response['id']}")
    print(f"URL: https://youtu.be/{response['id']}")
    return response


def main():
    parser = argparse.ArgumentParser(description="Sube un vídeo a YouTube.")
    parser.add_argument("--file", required=True, help="Ruta del archivo de vídeo")
    parser.add_argument("--title", required=True, help="Título del vídeo")
    parser.add_argument("--description", default="", help="Descripción del vídeo")
    parser.add_argument("--tags", default="", help="Etiquetas separadas por comas")
    parser.add_argument("--category", default="22", help="ID de categoría de YouTube (22 = People & Blogs)")
    parser.add_argument(
        "--privacy",
        default="private",
        choices=["private", "unlisted", "public"],
        help="Estado de privacidad del vídeo (por defecto: private)",
    )
    args = parser.parse_args()

    if not os.path.exists(args.file):
        raise FileNotFoundError(f"No se encontró el archivo de vídeo: {args.file}")

    try:
        youtube = get_authenticated_service()
        upload_video(
            youtube,
            args.file,
            args.title,
            args.description,
            args.tags,
            args.category,
            args.privacy,
        )
    except googleapiclient.errors.HttpError as e:
        print(f"Error de la API de YouTube: {e}")
        print(
            "Revisa: cuota diaria excedida (quotaExceeded), scope no autorizado, "
            "o que el vídeo cumpla las políticas de YouTube."
        )
        raise
    except FileNotFoundError as e:
        print(str(e))
        raise


if __name__ == "__main__":
    main()
