-- One row per day and thing, for example 2027-01-05 | start country | CZ | 12
CREATE TABLE IF NOT EXISTS counts (
  day TEXT NOT NULL,
  what TEXT NOT NULL,
  detail TEXT NOT NULL,
  n INTEGER NOT NULL,
  PRIMARY KEY (day, what, detail)
) WITHOUT ROWID;
