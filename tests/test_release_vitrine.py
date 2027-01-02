#!/usr/bin/env python3
"""Offline unit regression checks for independent candidate/export guard."""
from datetime import date
import importlib.util
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("release_vitrine", Path(__file__).resolve().parents[1]/"scripts/release_vitrine.py")
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)

class Guard(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def put(self,name,value):
        path=self.root/name;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(value,encoding="utf-8");return path
    def catalog(self,eligible=True):
        return self.put("catalog.json",json.dumps({"schema":1,"articles":[{"slug":"bauwens","kind":"article","published":"2026-12-04","mirror_source":eligible},*[{"slug":f"thing-{i}","kind":"institutional" if i==0 else "article","published":"2026-11-05","mirror_source":True} for i in range(6)]]}))
    def files(self,*paths):return {p.relative_to(self.root).as_posix():p for p in paths}
    def manifest(self,files):return self.put("SHA256SUMS","".join(f"{R.sha(p)}  {n}\n" for n,p in sorted(files.items())))
    def test_calendar_boundary(self):
        c=self.catalog()
        self.assertFalse(R.mirror_policy(c,date(2027,1,3))["bauwens"])
        self.assertTrue(R.mirror_policy(c,date(2027,1,4))["bauwens"])
        self.assertFalse(R.mirror_policy(c,date(2027,1,4))["thing-0"])
        self.assertTrue(R.mirror_policy(c,date(2027,1,4))["thing-1"])
        self.assertFalse(R.mirror_policy(self.catalog(False),date(2027,1,4))["bauwens"])
        self.assertEqual(R.month_after(date(2027,1,31)),date(2027,2,28))
    def test_payload_names(self):
        source=self.root/"source"; self.put("source/assets/vendor/SHA256SUMS","")
        policy=R.mirror_policy(self.catalog(),date(2027,1,3))
        for name in ("grc20-these-mael-rolland-v115.json","assets/MD/00_introduction.md","assets/pdf/CV_Mael_Rolland.pdf","random.zip","carnet-bauwens.html","assets/MD/carnet/carnet-bauwens-fr.md","assets/img/carnet/bauwens-thumb.webp","assets/MD/carnet-source/catalog.json"):
            with self.subTest(name=name), self.assertRaises(R.ReleaseError):R.validate_file_names({name:self.put(name,"x")},policy,source)
    def test_manifest(self):
        f=self.put("safe.txt","one");files=self.files(f);m=self.manifest(files);files["SHA256SUMS"]=m
        self.assertEqual(set(R.checksum_manifest(files)),{"safe.txt"})
        f.write_text("two")
        with self.assertRaisesRegex(R.ReleaseError,"Checksum mismatch"):R.checksum_manifest(files)
        f.write_text("one")
        files["hidden.txt"]=self.put("hidden.txt","secret")
        with self.assertRaisesRegex(R.ReleaseError,"inventory mismatch"):R.checksum_manifest(files)
    def test_symlink_hidden(self):
        d=self.root/"build";d.mkdir();self.put("build/SHA256SUMS","")
        self.put("build/.git/config","not publishable")
        with self.assertRaisesRegex(R.ReleaseError,"Hidden source"):R.inventory(d)
        (d/".git/config").unlink();(d/".git").rmdir()
        (d/"escape").symlink_to(self.put("outside","not for publication"))
        with self.assertRaisesRegex(R.ReleaseError,"Symlink"):R.inventory(d)
    def test_projection(self):
        data={"projectionFormat":"consultation-projection-v1","version":"v115","nodes":[["abc","Concept","Test","terme-localise",[],None],["def","SourceQuote","Repère PDF · p. 20","page-localisee",[],20]],"links":[[0,1,"cites"]],"anchors":[],"reviewOmitted":42,"supplementOmitted":0,"policyOmitted":0,"collapsedRelations":0}
        p=self.put("graph.js","window.grapheIndex = "+json.dumps(data,ensure_ascii=False)+";\n")
        self.assertEqual(R.projection(p),{"nodes":2,"links":1,"reviewed_links":0})
        data["nodes"][1][2]="Private quote"
        p.write_text("window.grapheIndex = "+json.dumps(data,ensure_ascii=False)+";\n")
        with self.assertRaisesRegex(R.ReleaseError,"Quote marker"):R.projection(p)
    def test_explicit_actor_evidence(self):
        data={"projectionFormat":"consultation-projection-v2","version":"v115","nodes":[["abc","Person","Public Actor","acteur-public-revu",[],20],["def","Concept","Test","terme-localise",[],None]],"links":[[0,1,"participates in"]],"reviewedLinks":[[0,1,"participates in",[20,21]]],"anchors":[],"reviewOmitted":42,"supplementOmitted":0,"policyOmitted":0,"collapsedRelations":0}
        p=self.put("graph.js","window.grapheIndex = "+json.dumps(data,ensure_ascii=False)+";\n")
        self.assertEqual(R.projection(p),{"nodes":2,"links":1,"reviewed_links":1})
        data["reviewedLinks"]=[]
        p.write_text("window.grapheIndex = "+json.dumps(data,ensure_ascii=False)+";\n")
        with self.assertRaisesRegex(R.ReleaseError,"actor relation lacks"):R.projection(p)
    def test_consent_links(self):
        base="https://example.org/ipfs/site/"
        html='<html><head><link rel="canonical" href="'+base+'index.html"></head><body><details data-vitrine-consent><template><iframe src="https://www.youtube-nocookie.com/embed/TEST"></iframe></template></details><a href="index.html">Home</a></body></html>'
        p=self.put("index.html",html); files=self.files(p,self.put("robots.txt","User-agent: *\nDisallow:\n"))
        R.validate_links(files,base.rstrip('/'))
        for invalid in (html.replace("<details data-vitrine-consent>","<details>"),html.replace('<template>','').replace('</template>',''),html.replace('href="index.html"','href="/index.html"'),html.replace('href="index.html"','href="carnet-bauwens.html"'),html.replace('Home','grc20-these-mael-rolland-v115.json')):
            p.write_text(invalid)
            with self.assertRaises(R.ReleaseError):R.validate_links(files,base.rstrip('/'))
    def test_research_csp(self):
        base="https://example.org/ipfs/site"
        policy="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'"
        html='<html><head><meta name="robots" content="noindex"><meta http-equiv="Content-Security-Policy" content="'+policy+'"></head><body></body></html>'
        for name in ("observatoire-recherche.html", "graphe-observatoire.html"):
            p=self.put(name,html);files=self.files(p,self.put("robots.txt","User-agent: *\nDisallow:\n"))
            R.validate_links(files,base)
            for unsafe in (html.replace(policy,""), html.replace("script-src 'self'","script-src 'self' 'unsafe-inline'"), html.replace("base-uri 'none'","base-uri *")):
                p.write_text(unsafe)
                with self.assertRaisesRegex(R.ReleaseError,"research CSP"):R.validate_links(files,base)
    def test_archive_reproducibility(self):
        files=self.files(self.put("index.html","test"),self.put("nested/file.txt","two"));m=self.manifest(files);files["SHA256SUMS"]=m
        rows=R.checksum_manifest(files)
        a=self.root/"a.tar.gz";b=self.root/"b.tar.gz"
        self.assertEqual(R.archive(a,files,rows),R.archive(b,files,rows))
        with tarfile.open(a,"r:gz") as f:self.assertEqual(f.getnames(),sorted(files))
        files["index.html"].write_text("altered")
        c=self.root/"c.tar.gz"
        with self.assertRaises(R.ReleaseError):R.archive(c,files,rows)
        self.assertFalse(c.exists())

if __name__ == "__main__": unittest.main(verbosity=2)
