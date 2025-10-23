import datetime
import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


''' IMPORTANT!!!
If you get this error: google.auth.exceptions.RefreshError: ('invalid_grant: Bad Request', {'error': 'invalid_grant', 'error_description': 'Bad Request'})
delete the token.json file from the folder and run script again
because probably the permissions have been removed and you need to reauthenticate
'''

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/calendar"]


def get_creds():
  """ Get credentials  """
  creds = None
  # The file token.json stores the user's access and refresh tokens, and is
  # created automatically when the authorization flow completes for the first
  # time.
  if os.path.exists("token.json"):
    creds = Credentials.from_authorized_user_file("token.json", SCOPES)
  # If there are no (valid) credentials available, let the user log in.
  if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
      creds.refresh(Request())
    else:
      flow = InstalledAppFlow.from_client_secrets_file(
          "credentials.json", SCOPES
      )
      creds = flow.run_local_server(port=0)
    # Save the credentials for the next run
    with open("token.json", "w") as token:
      token.write(creds.to_json())
  return creds

def retrieve_events():
  """Retrieve and print events"""
  creds = get_creds()
  try:
    service = build("calendar", "v3", credentials=creds)

    # Call the Calendar API
    now = datetime.datetime.now(tz=datetime.timezone.utc).isoformat()
    print("Getting the upcoming 12 events")
    events_result = (
        service.events()
        .list(
            calendarId="2715fec557fa667ee550e3ae53b045a611a163c2d72b0d4d2b17aeebb896ac94@group.calendar.google.com",
            timeMin=now,
            maxResults=3,
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )
    events = events_result.get("items", [])

    if not events:
      print("No upcoming events found.")
      return

    # Prints the start and name of the next 10 events
    for event in events:
      start = event["start"].get("dateTime", event["start"].get("date"))
      try:
        print(start, " ", event["summary"], "\t", event["description"])
      except KeyError:
        print(start, " ", event["summary"])
 
  except HttpError as error:
    print(f"An error occurred: {error}")


def write_events():
  """Retrieve and print events"""
  creds = get_creds()

  try:
    service = build("calendar", "v3", credentials=creds)

    event = {'summary':'testwrite', 'start':{
        'dateTime': '2025-10-25T09:00:00+02:00',
      },
      'end': {
        'dateTime': '2025-10-25T17:00:00+02:00',
      }
    }
    event = service.events().insert(calendarId='2715fec557fa667ee550e3ae53b045a611a163c2d72b0d4d2b17aeebb896ac94@group.calendar.google.com', body=event).execute()
    print ('Event created: %s' % (event.get('htmlLink')))

 
  except HttpError as error:
    print(f"An error occurred: {error}")




if __name__ == "__main__":
  # retrieve_events()
  write_events()