"""Local-only company directory prototype. Run with python -m intelligence.app."""
import os
from pathlib import Path
from flask import Flask, g, request, redirect, url_for, render_template, abort, session
import secrets
from .store import connect, add_company, add_target

def create_app(db_path):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=secrets.token_hex(32), SESSION_COOKIE_HTTPONLY=True,
                      SESSION_COOKIE_SAMESITE="Strict", MAX_CONTENT_LENGTH=65536)
    def db():
        if "db" not in g:
            g.db=connect(db_path)
        return g.db
    @app.teardown_appcontext
    def close(_error):
        if "db" in g:
            g.db.close()
    @app.before_request
    def protect():
        if request.host not in ("127.0.0.1:5050","localhost:5050"):
            abort(403)
        if "csrf" not in session:
            session["csrf"]=secrets.token_hex(32)
        if request.method=="POST" and not secrets.compare_digest(request.form.get("csrf",""),session["csrf"]):
            abort(403)
    @app.get("/")
    def index():
        q=request.args.get("q","").strip()
        rows=db().execute("SELECT * FROM companies WHERE name LIKE ? ORDER BY name",("%"+q+"%",)).fetchall()
        return render_template("index.html",companies=rows,q=q)
    @app.post("/companies")
    def create():
        name=request.form.get("name","").strip()
        if not name or len(name)>250:
            abort(400)
        cid=add_company(db(),name,request.form.get("website","").strip() or None)
        return redirect(url_for("profile",cid=cid))
    @app.route("/companies/<int:cid>",methods=["GET","POST"])
    def profile(cid):
        row=db().execute("SELECT * FROM companies WHERE id=?",(cid,)).fetchone()
        if row is None:
            abort(404)
        if request.method=="POST":
            name=request.form.get("name","").strip()
            if not name or len(name)>250:
                abort(400)
            with db():
                db().execute("UPDATE companies SET name=?,website=?,description=?,sector=?,country=? WHERE id=?",
                    (name,request.form.get("website",""),request.form.get("description",""),
                     request.form.get("sector",""),request.form.get("country",""),cid))
            return redirect(url_for("profile",cid=cid))
        targets=db().execute("SELECT * FROM monitor_targets WHERE company_id=? ORDER BY id",(cid,)).fetchall()
        return render_template("profile.html",company=row,targets=targets)
    @app.post("/companies/<int:cid>/targets")
    def target(cid):
        from urllib.parse import urlsplit
        url=request.form.get("url","").strip()
        category=request.form.get("category","")
        try:
            parsed=urlsplit(url)
            if parsed.scheme not in ("http","https") or not parsed.hostname or parsed.username or parsed.password:
                abort(400)
        except ValueError:
            abort(400)
        if category not in ("website","product","docs","careers","news","relationships"):
            abort(400)
        if not db().execute("SELECT 1 FROM companies WHERE id=?",(cid,)).fetchone():
            abort(404)
        import sqlite3
        try:
            add_target(db(),cid,url,category)
        except sqlite3.IntegrityError:
            abort(409)
        return redirect(url_for("profile",cid=cid))
    return app

if __name__=="__main__":
    os.umask(0o077)
    directory=Path.home()/".difflynx"
    directory.mkdir(mode=0o700,exist_ok=True)
    create_app(directory/"intelligence.sqlite3").run(host="127.0.0.1",port=5050,debug=False)
