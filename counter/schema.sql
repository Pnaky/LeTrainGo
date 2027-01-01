-- One row per day and thing, for example 2027-01-05 | start country | CZ | 12
CREATE TABLE IF NOT EXISTS counts (
  day TEXT NOT NULL,
  what TEXT NOT NULL,
  detail TEXT NOT NULL,
  n INTEGER NOT NULL,
  PRIMARY KEY (day, what, detail)
) WITHOUT ROWID;

-- Connection logs people sent from the settings, deleted after 90 days
CREATE TABLE IF NOT EXISTS logs (
  code TEXT PRIMARY KEY,
  day TEXT NOT NULL,
  version TEXT NOT NULL,
  text TEXT NOT NULL
);
