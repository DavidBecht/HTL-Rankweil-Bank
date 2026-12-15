from ._anvil_designer import LoginTemplate
from anvil import *
import anvil.server
from anvil_extras import routing


@routing.default_template
@routing.route('login', url_keys=['username'])
class Login(LoginTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)
    username = routing.get_url_dict().get('username')
    if not username:
      # Seite ohne Parameter aufgerufen -> zurück zur Startseite
      routing.set_url_hash('')
      return
    self.textbox_welcome.text = f"Willkommen Herr/Frau: '{username}'"
    self.textbox_username.text = username

  def login_button_click(self, **event_args):
    username = self.textbox_username.text
    passwort = self.textbox_passwort.text

    ok, msg, user = anvil.server.call("get_user_simple_2", username, passwort)
    if not ok or not user or user.get('username') is None:
      self.textarea_error.text = msg
      return

    accountno = anvil.server.call("get_accountno", username)
    routing.set_url_hash(url_pattern="users", url_dict={'username': username, 'accountno': accountno})
