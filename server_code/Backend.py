import anvil.server
from anvil.files import data_files
import sqlite3

# ---------------------------------------------------------------------------
# ACHTUNG: Dieses Modul ist ABSICHTLICH unsicher (Lernbeispiel SQL-Injection).
# Alle Abfragen werden per f-String zusammengebaut. Nicht als Vorlage für
# echte Anwendungen verwenden!
#
# Aufgabe 3 der Übung: Mache alle Funktionen unten sicher (Prepared Statements)
# und halte dabei Namen, Parameter und Rückgabewerte gleich, damit der
# Client-Code unverändert weiterläuft.
# ---------------------------------------------------------------------------


def _verbinden():
  return sqlite3.connect(data_files["database.db"])


def _angemeldeter_user():
  """Benutzer des exakten Logins (anvil.server.session kennt nur [] und in)."""
  if "verified_user" in anvil.server.session:
    return anvil.server.session["verified_user"]
  return None


def _lesen(query, alle=True):
  """Führt eine Abfrage aus. Rückgabe: (ok, fehlertext, zeilen)."""
  conn = _verbinden()
  try:
    rows = conn.execute(query).fetchall() if alle else conn.execute(query).fetchone()
  except Exception as e:
    return False, str(e), None
  finally:
    conn.close()
  if rows is None:
    return True, None, None
  return True, None, [list(r) for r in rows] if alle else list(rows)


# --- Login ------------------------------------------------------------------

@anvil.server.callable
def get_user_simple(username, password):
  """Login der Startseite (prüft nur Username und Passwort)."""
  query = f"SELECT username FROM Users WHERE username = '{username}' AND password = '{password}'"
  ok, err, row = _lesen(query, alle=False)
  if not ok:
    return False, f"Login failed!\n\nQuery:\n{query}\n\nError:\n{err}", None
  if row is None:
    return False, f"Login Failed!\n\nQuery:\n{query}", None
  return True, "Login Successfull", {"username": row[0]}


@anvil.server.callable
def get_user_simple_2(username, password):
  """Login der zweiten Seite (prüft zusätzlich, ob der Account aktiv ist)."""
  query = f"SELECT username FROM Users WHERE username = '{username}' AND password = '{password}' AND isActive=1"
  ok, err, row = _lesen(query, alle=False)
  if not ok:
    return False, f"Login failed!\n\nQuery:\n{query}\n\nError:\n{err}", None
  if row is None:
    return False, f"Login Failed!\n\nQuery:\n{query}", None
  return True, "Login Successfull", {"username": row[0]}


@anvil.server.callable
def check_exact_login(username, password):
  """Prüft, ob die Eingaben exakt zu einem Datensatz passen.

  Fängt einfache Injections ab: Eine echte Anmeldung liefert genau den
  eingegebenen Usernamen und das eingegebene Passwort zurück.
  Merkt sich bei Erfolg den Benutzer in der Session.
  """
  ok_u, _, row_u = _lesen(f"SELECT username FROM Users WHERE username = '{username}'", alle=False)
  ok_p, _, row_p = _lesen(f"SELECT password FROM Users WHERE password = '{password}'", alle=False)
  exakt = bool(ok_u and ok_p and row_u and row_p and row_u[0] == username and row_p[0] == password)
  if exakt:
    anvil.server.session["verified_user"] = username
  else:
    anvil.server.session["verified_user"] = None
  return exakt


@anvil.server.callable
def get_accountno(username):
  """Kontonummer zu einem Usernamen (oder None)."""
  ok, _, row = _lesen(f"SELECT accountno FROM Users WHERE username = '{username}'", alle=False)
  return row[0] if ok and row else None


@anvil.server.callable
def get_session_role():
  """Rolle des exakt angemeldeten Benutzers ('admin', 'user' oder None).

  Wird nur gesetzt, wenn check_exact_login() erfolgreich war - mit einer
  Injection allein kommt man hier also nicht zum Admin.
  """
  username = _angemeldeter_user()
  if not username:
    return None
  ok, _, row = _lesen(f"SELECT role FROM Users WHERE username = '{username}'", alle=False)
  return row[0] if ok and row else None


@anvil.server.callable
def logout():
  anvil.server.session["verified_user"] = None


# --- Kontoseite ---------------------------------------------------------------

@anvil.server.callable
def get_balance(accountno):
  """Kontostand zur Kontonummer (accountno kommt aus der URL!).

  Rückgabe: (ok, fehlertext, zeilen, query) - die Query wird zur Anzeige
  im Lernbeispiel mit zurückgegeben.
  """
  query = f"SELECT balance FROM Balances WHERE accountno = {accountno}"
  ok, err, rows = _lesen(query)
  return ok, err, rows, query


@anvil.server.callable
def search_transactions(accountno, term):
  """Sucht im Kontoauszug nach dem Verwendungszweck."""
  query = (f"SELECT verwendungszweck FROM Transactions "
           f"WHERE accountno = {accountno} AND verwendungszweck LIKE '%{term}%'")
  ok, err, rows = _lesen(query)
  return ok, err, rows, query
