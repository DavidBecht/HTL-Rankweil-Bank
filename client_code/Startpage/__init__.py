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

    ok, msg, user = anvil.server.call("login", username, password)
    if not ok or not user:
      self.textarea_error.text = msg
      return

    routing.set_url_hash(url_pattern="users",
                         url_dict={'username': user['username'], 'accountno': user['accountno']})
