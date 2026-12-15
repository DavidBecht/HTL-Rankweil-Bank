from ._anvil_designer import UsersTemplate
from anvil import *
import anvil.server
from anvil_extras import routing


@routing.default_template
@routing.route("users", url_keys=["username", "accountno"])
class Users(UsersTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    url = routing.get_url_dict()
    self.username = url.get('username')
    self.accountno = url.get('accountno')
    self._logout_button_anlegen()

    if not self.username or self.accountno in (None, '', 'None'):
      # Kontonummer fehlt: Hinweis aus dem Designer bleibt sichtbar.
      self.text_area_2.visible = True
      return

    self.text_area_2.visible = False
    self.textbox_welcome.text = f"Willkommen Herr/Frau: '{self.username}'"
    self._kontostand_anzeigen()
    self._admin_pruefen()
    self._suche_anlegen()

  # --- Kontostand (Query-Parameter accountno aus der URL) ----------------------
  def _kontostand_anzeigen(self):
    ok, err, rows, query = anvil.server.call("get_balance", self.accountno)
    self.textarea_error.text = f"Query:\n{query}\n\nResult:\n{rows}\n\nError:\n{err}"
    if rows is not None and len(rows) == 1 and len(rows[0]) == 1:
      balance = rows[0][0]
    elif rows is not None:
      balance = [r[0] if len(r) == 1 else r for r in rows]
    else:
      balance = None
    row = DataRowPanel(item={'username': self.username, 'accountno': self.accountno, 'balance': balance})
    self.data_grid_balance.add_component(row)

  # --- Erfolgsmeldung nur für den regulär angemeldeten Admin -------------------
  def _admin_pruefen(self):
    if anvil.server.call("get_session_role") == "admin":
      meldung = Label(
        text="Glückwunsch! Du bist als Admin eingeloggt - ohne Injection, mit dem echten Passwort.",
        bold=True, font_size=18, foreground="#1b7a1b")
      self.content_panel.add_component(meldung)

  # --- Suche im Kontoauszug (Text-Eingabe) --------------------------------------
  def _suche_anlegen(self):
    self.content_panel.add_component(Label(text="Kontoauszug durchsuchen", bold=True, font_size=18))
    self.textbox_suche = TextBox(placeholder="Verwendungszweck enthält ...")
    self.content_panel.add_component(self.textbox_suche)
    button = Button(text="Suchen", role="outlined-button")
    button.set_event_handler('click', self.suche_click)
    self.content_panel.add_component(button)
    self.textarea_suche = TextArea(enabled=False, height=180)
    self.content_panel.add_component(self.textarea_suche)

  def suche_click(self, **event_args):
    ok, err, rows, query = anvil.server.call("search_transactions", self.accountno, self.textbox_suche.text)
    self.textarea_suche.text = f"Query:\n{query}\n\nResult:\n{rows}\n\nError:\n{err}"

  # --- Logout --------------------------------------------------------------------
  def _logout_button_anlegen(self):
    button = Button(text="Logout", role="outlined-button")
    button.set_event_handler('click', self.logout_click)
    self.navbar_links.add_component(button)

  def logout_click(self, **event_args):
    anvil.server.call("logout")
    routing.set_url_hash('')
