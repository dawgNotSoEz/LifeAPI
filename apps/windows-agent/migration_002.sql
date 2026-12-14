BEGIN IMMEDIATE;
ALTER TABLE outbox ADD COLUMN acknowledged_at INTEGER;
CREATE INDEX acknowledged ON outbox(acknowledged_at);
UPDATE outbox SET acknowledged_at=unixepoch() WHERE sent=1;
PRAGMA user_version=2;
COMMIT;
