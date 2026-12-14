PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS companies (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, website TEXT, payload_url TEXT UNIQUE,
 description TEXT NOT NULL DEFAULT '', sector TEXT, country TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS monitor_targets (
 id INTEGER PRIMARY KEY, company_id INTEGER NOT NULL REFERENCES companies(id),
 url TEXT NOT NULL, category TEXT NOT NULL CHECK(category IN ('website','product','docs','careers','news','relationships')),
 enabled INTEGER NOT NULL DEFAULT 1 CHECK(enabled IN (0,1)), UNIQUE(company_id,url)
);
CREATE TABLE IF NOT EXISTS signals (
 id INTEGER PRIMARY KEY, target_id INTEGER NOT NULL REFERENCES monitor_targets(id),
 page_url TEXT NOT NULL, kind TEXT NOT NULL CHECK(kind IN ('added','changed','removed','formatting')),
 observed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, fingerprint TEXT NOT NULL,
 review_status TEXT NOT NULL DEFAULT 'pending' CHECK(review_status IN ('pending','reviewed','dismissed')),
 UNIQUE(target_id,page_url,kind,fingerprint)
);
CREATE TABLE IF NOT EXISTS contacts (
 id INTEGER PRIMARY KEY, company_id INTEGER NOT NULL REFERENCES companies(id),
 name TEXT NOT NULL, role TEXT, email TEXT, linkedin_url TEXT
);
CREATE TABLE IF NOT EXISTS opportunities (
 id INTEGER PRIMARY KEY, company_id INTEGER NOT NULL REFERENCES companies(id),
 signal_id INTEGER REFERENCES signals(id), title TEXT NOT NULL,
 stage TEXT NOT NULL DEFAULT 'new', notes TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS outreach (
 id INTEGER PRIMARY KEY, opportunity_id INTEGER NOT NULL REFERENCES opportunities(id),
 contact_id INTEGER REFERENCES contacts(id), channel TEXT NOT NULL,
 body TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'draft' CHECK(status IN ('draft','sent','replied','cancelled')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS signals_review_idx ON signals(review_status,observed_at);
