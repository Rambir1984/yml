import csv
import sys
import os

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
except ImportError:
    print("Installing required google libraries...")
    os.system("pip install google-api-python-client google-auth-oauthlib google-auth-httplib2")
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/contacts']

def main():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('client_secret.json'):
                print("Error: client_secret.json not found.")
                print("To use automated API import, download client_secret.json from Google Cloud Console (People API).")
                print("Or simply use 1-click web import at https://contacts.google.com/import")
                return
            flow = InstalledAppFlow.from_client_secrets_file('client_secret.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    service = build('people', 'v1', credentials=creds)

    print("Reading google_contacts_import.csv...")
    contacts = []
    with open('google_contacts_import.csv', mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            body = {
                "names": [{"givenName": row["Given Name"], "familyName": row["Family Name"]}],
            }
            if row["Phone 1 - Value"]:
                body["phoneNumbers"] = [{"value": row["Phone 1 - Value"], "type": "mobile"}]
                if row["Phone 2 - Value"]:
                    body["phoneNumbers"].append({"value": row["Phone 2 - Value"], "type": "mobile"})
            if row["E-mail 1 - Value"]:
                body["emailAddresses"] = [{"value": row["E-mail 1 - Value"], "type": "work"}]
            if row["Organization 1 - Name"]:
                body["organizations"] = [{"name": row["Organization 1 - Name"], "title": row["Organization 1 - Title"]}]

            contacts.append(body)

    print(f"Uploading {len(contacts)} contacts to Google Account...")
    success = 0
    for idx, c in enumerate(contacts, 1):
        try:
            service.people().createContact(body=c).execute()
            success += 1
            print(f"[{idx}/{len(contacts)}] Created contact: {c['names'][0]['givenName']}")
        except Exception as e:
            print(f"[{idx}/{len(contacts)}] Failed to create: {e}")

    print(f"\nCompleted! Successfully uploaded {success} contacts to Google Account.")

if __name__ == '__main__':
    main()
