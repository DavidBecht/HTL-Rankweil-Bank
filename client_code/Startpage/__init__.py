from ._anvil_designer import StartpageTemplate
from anvil import *
import anvil.server
from anvil_extras import routing


@routing.default_template
@routing.route('')
class Startpage(StartpageTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

  def login_button_click(self, **event_args):
    username = self.textbox_username.text
    password = self.textbox_passwort.text

    ok, msg, user = anvil.server.call("get_user_simple", username, password)
    if not ok or not user or user.get("username") is None:
      self.textarea_error.text = msg
      return

    # Der Server prüft zusätzlich, ob die Eingaben exakt zu einem Datensatz passen.
    if anvil.server.call("check_exact_login", username, password):
      accountno = anvil.server.call("get_accountno", username)
      routing.set_url_hash(url_pattern="users", url_dict={'username': username, 'accountno': accountno})
    else:
      # Verdächtig: zweite Anmeldung auf einer weiteren Seite verlangen.
      routing.set_url_hash(url_pattern='login', url_dict={'username': username})
