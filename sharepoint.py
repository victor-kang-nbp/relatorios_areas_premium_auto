import requests
from msal import ConfidentialClientApplication
from dotenv import load_dotenv
import os
import base64
from io import BytesIO
import pandas as pd

def sharepoint_header():

    load_dotenv('config.env')

    # === CONFIGURAÇÕES DO APLICATIVO ===
    client_id = os.getenv('client_id_sharepoint')
    client_secret = os.getenv('client_secret_sharepoint')
    tenant_id = os.getenv('tenant_id_sharepoint')
    authority = f'https://login.microsoftonline.com/{tenant_id}'
    scope = ['https://graph.microsoft.com/.default']

    # === AUTENTICAÇÃO ===
    app = ConfidentialClientApplication(
        client_id,
        authority=authority,
        client_credential=client_secret
    )

    token_response = app.acquire_token_for_client(scopes=scope)

    if "access_token" not in token_response:
        raise Exception(f"Erro ao obter token: {token_response}")

    access_token = token_response["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    return headers

def sharepoint_link(link,headers):

    # A Graph API exige o link codificado em base64 neste formato
    codificado = "u!" + base64.urlsafe_b64encode(link.encode()).decode().rstrip("=")

    r = requests.get(f"https://graph.microsoft.com/v1.0/shares/{codificado}/driveItem", headers=headers)
    r.raise_for_status()
    item = r.json()

    drive_id = item["parentReference"]["driveId"]
    item_id = item["id"]
    url =f"https://graph.microsoft.com/v1.0/drives/{drive_id}/items/{item_id}/content"

    return url

def sharepoint_request(url, headers, sheet):

    r = requests.get(url=url, headers=headers)
    r.raise_for_status()
    excel_data = BytesIO(r.content)
    df = pd.read_excel(excel_data, engine='openpyxl', sheet_name=sheet)
    return df

