"""SQLite storage. One server instance; every state change uses BEGIN IMMEDIATE."""
import contextlib
import json
import os
import re
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT UNIQUE NOT NULL,name TEXT NOT NULL,password_hash TEXT NOT NULL,role TEXT NOT NULL,branch_ids TEXT NOT NULL,active INTEGER NOT NULL DEFAULT 1,marketing_consent INTEGER NOT NULL DEFAULT 0,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(token_hash TEXT PRIMARY KEY,user_id TEXT REFERENCES users(id),csrf TEXT NOT NULL,expires_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS attempts(key TEXT PRIMARY KEY,count INTEGER NOT NULL,started REAL NOT NULL);
CREATE TABLE IF NOT EXISTS branches(id TEXT PRIMARY KEY,data TEXT NOT NULL,version INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS categories(id TEXT PRIMARY KEY,data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS products(id TEXT PRIMARY KEY,data TEXT NOT NULL,version INTEGER NOT NULL DEFAULT 1,archived INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS offers(branch_id TEXT REFERENCES branches(id),product_id TEXT REFERENCES products(id),price_cents INTEGER NOT NULL CHECK(price_cents>=0),available INTEGER NOT NULL,stock INTEGER CHECK(stock IS NULL OR stock>=0),price_verified INTEGER NOT NULL DEFAULT 0,version INTEGER NOT NULL DEFAULT 1,PRIMARY KEY(branch_id,product_id));
CREATE TABLE IF NOT EXISTS quotes(id TEXT PRIMARY KEY,owner TEXT NOT NULL,user_id TEXT,branch_id TEXT NOT NULL,data TEXT NOT NULL,expires_at REAL NOT NULL,used_order_id TEXT);
CREATE TABLE IF NOT EXISTS orders(id TEXT PRIMARY KEY,number TEXT UNIQUE NOT NULL,token TEXT UNIQUE NOT NULL,user_id TEXT REFERENCES users(id),owner TEXT NOT NULL,branch_id TEXT REFERENCES branches(id),modality TEXT NOT NULL,status TEXT NOT NULL,payment_status TEXT NOT NULL,payment_method TEXT NOT NULL,total_cents INTEGER NOT NULL,paid_cents INTEGER NOT NULL DEFAULT 0,refunded_cents INTEGER NOT NULL DEFAULT 0,earned_points INTEGER NOT NULL DEFAULT 0,reversed_points INTEGER NOT NULL DEFAULT 0,redeemed_points INTEGER NOT NULL DEFAULT 0,returned_points INTEGER NOT NULL DEFAULT 0,stock_released INTEGER NOT NULL DEFAULT 0,reservation_expires_at REAL,slot_id TEXT NOT NULL,driver_id TEXT REFERENCES users(id),snapshot TEXT NOT NULL,customer TEXT NOT NULL,notes TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL,idempotency_scope TEXT NOT NULL,idempotency_key TEXT NOT NULL,payload_hash TEXT NOT NULL,stripe_checkout_id TEXT UNIQUE,stripe_payment_intent TEXT UNIQUE,payment_url TEXT,UNIQUE(idempotency_scope,idempotency_key));
CREATE INDEX IF NOT EXISTS orders_branch_created ON orders(branch_id,created_at);
CREATE TABLE IF NOT EXISTS timeline(id INTEGER PRIMARY KEY AUTOINCREMENT,order_id TEXT REFERENCES orders(id),status TEXT NOT NULL,at TEXT NOT NULL,note TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS payments(id TEXT PRIMARY KEY,order_id TEXT REFERENCES orders(id),amount_cents INTEGER NOT NULL,method TEXT NOT NULL,idempotency_key TEXT NOT NULL,payload_hash TEXT NOT NULL,created_at TEXT NOT NULL,UNIQUE(order_id,idempotency_key));
CREATE TABLE IF NOT EXISTS refunds(id TEXT PRIMARY KEY,order_id TEXT REFERENCES orders(id),amount_cents INTEGER NOT NULL,status TEXT NOT NULL,reason TEXT NOT NULL,idempotency_key TEXT NOT NULL,payload_hash TEXT NOT NULL,provider_id TEXT UNIQUE,created_at TEXT NOT NULL,updated_at TEXT NOT NULL,UNIQUE(order_id,idempotency_key));
CREATE TABLE IF NOT EXISTS webhook_events(id TEXT PRIMARY KEY,event_type TEXT NOT NULL,payload_hash TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS ledger(id TEXT PRIMARY KEY,user_id TEXT REFERENCES users(id),branch_id TEXT REFERENCES branches(id),order_id TEXT REFERENCES orders(id),points INTEGER NOT NULL,kind TEXT NOT NULL,event_key TEXT UNIQUE NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS surveys(id TEXT PRIMARY KEY,order_id TEXT UNIQUE REFERENCES orders(id),branch_id TEXT NOT NULL,nps INTEGER NOT NULL,csat INTEGER NOT NULL,comment TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT,actor_id TEXT,branch_id TEXT,action TEXT NOT NULL,entity_id TEXT,details TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS authorizations(id TEXT PRIMARY KEY,action TEXT NOT NULL,destination TEXT NOT NULL,granted_by TEXT NOT NULL,actor_id TEXT,note TEXT NOT NULL DEFAULT '',created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS authorization_uses(id INTEGER PRIMARY KEY AUTOINCREMENT,authorization_id TEXT NOT NULL,action TEXT NOT NULL,destination TEXT NOT NULL,actor_id TEXT,result TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,name TEXT NOT NULL,branch_id TEXT,order_id TEXT,modality TEXT,channel TEXT,campaign TEXT,properties TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS cms(scope TEXT NOT NULL,lang TEXT NOT NULL,draft_id TEXT,version INTEGER NOT NULL DEFAULT 0,published_id TEXT,PRIMARY KEY(scope,lang));
CREATE TABLE IF NOT EXISTS content_versions(id TEXT PRIMARY KEY,scope TEXT NOT NULL,lang TEXT NOT NULL,version INTEGER NOT NULL,data TEXT NOT NULL,status TEXT NOT NULL,created_by TEXT,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS media(id TEXT PRIMARY KEY,type TEXT NOT NULL,path TEXT NOT NULL,thumbnail_path TEXT,alt TEXT NOT NULL,tags TEXT NOT NULL,branch_ids TEXT NOT NULL,rights_status TEXT NOT NULL,rights_note TEXT NOT NULL DEFAULT '',source_url TEXT NOT NULL DEFAULT '',author TEXT NOT NULL DEFAULT '',mime TEXT NOT NULL,sha256 TEXT,origin TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS briefs(id TEXT PRIMARY KEY,title TEXT NOT NULL,channel TEXT NOT NULL,branch_id TEXT,status TEXT NOT NULL,scheduled_for TEXT,body TEXT NOT NULL,asset_id TEXT REFERENCES media(id),created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS license_leads(id TEXT PRIMARY KEY,owner TEXT NOT NULL,data TEXT NOT NULL,status TEXT NOT NULL,version INTEGER NOT NULL DEFAULT 1,idempotency_key TEXT NOT NULL,payload_hash TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL,UNIQUE(owner,idempotency_key));
"""

def dumps(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), sort_keys=True)

def loads(value):
    return json.loads(value) if value else None

class Database:
    def __init__(self, directory, filename='restaurant.sqlite3'):
        self.directory = Path(directory).resolve()
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(self.directory, 0o700)
        if not isinstance(filename, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,79}', filename) or '..' in filename:
            raise ValueError('Nombre de base inválido.')
        self.path = self.directory / filename
        with contextlib.closing(self.connect()) as db:
            db.executescript(SCHEMA)
        os.chmod(self.path, 0o600)

    def connect(self):
        connection = sqlite3.connect(self.path, timeout=15, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute('PRAGMA foreign_keys=ON')
        connection.execute('PRAGMA journal_mode=WAL')
        connection.execute('PRAGMA busy_timeout=15000')
        return connection

    @contextlib.contextmanager
    def transaction(self):
        connection = self.connect()
        try:
            connection.execute('BEGIN IMMEDIATE')
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()
