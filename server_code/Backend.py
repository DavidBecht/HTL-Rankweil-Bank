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
def login(username, password):
  """Login der Bank (UNSICHER: Eingaben stehen direkt im SQL-Text).

  Rückgabe: (ok, meldung, user) mit user = {'username': ..., 'accountno': ...}
  """
  query = (f"SELECT username, accountno FROM Users "
           f"WHERE username = '{username}' AND password = '{password}' AND isActive=1")
  ok, err, row = _lesen(query, alle=False)
  if not ok:
    return False, f"Login failed!\n\nQuery:\n{query}\n\nError:\n{err}", None
  if row is None:
    return False, f"Login Failed!\n\nQuery:\n{query}", None

  # Für die Admin-Erfolgsmeldung zählt nur ein ECHTER Login. Diese Prüfung ist
  # bewusst sicher (Platzhalter ?), damit eine Injection allein nicht genügt.
  conn = _verbinden()
  try:
    echt = conn.execute("SELECT 1 FROM Users WHERE username = ? AND password = ? AND isActive = 1",
                        (username, password)).fetchone()
  finally:
    conn.close()
  anvil.server.session["verified_user"] = username if echt else None

  return True, "Login Successfull", {"username": row[0], "accountno": row[1]}


@anvil.server.callable
def get_session_role():
  """Rolle des echt angemeldeten Benutzers ('admin', 'user' oder None)."""
  username = _angemeldeter_user()
  if not username:
    return None
  conn = _verbinden()
  try:
    row = conn.execute("SELECT role FROM Users WHERE username = ?", (username,)).fetchone()
  finally:
    conn.close()
  return row[0] if row else None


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
