# Build-Log

## 2026-12-23 — docs(readme): myWebLib live, link all public repos
**Was:** Der Hinweis „coming soon/folgt“ bei myWebLib ist raus, darunter steht eine Zeile mit allen weiteren public Repos (EN und DE). Alle 14 Links per curl geprüft: 13× 200, myWebLib bis zum Push 404.
**Nicht gebaut:** keine Beschreibungen für die Nebenrepos, nur Links.

## 2026-12-22 — fix(hours): count commits by login and noreply address
**Was:** Nach dem Neuaufbau fand `author=Saos-EBB` in den frisch gepushten Repos 0 Commits, `author=Saos-EBB@users.noreply.github.com` dagegen alle. Commit-Stunden und „last 365 days“ zeigten deshalb fast nichts. Jetzt wird mit beidem gesucht, doppelte SHAs zählen einmal.
**Nicht gebaut:** keine Konfiguration für weitere Adressen.

## 2026-12-22 — docs(readme): profile intro, pinned projects, no name
**Was:** Profil-README mit kurzem Intro in Ich-Form, Tabelle der 6 Pins und deutscher Fassung zum Aufklappen. Name und Mail sind aus Tree und Historie raus, Kontakt läuft nur über die Website.
**Nicht gebaut:** Panel, Songs der Stunde und Spiele bleiben unverändert; keine Badges.
