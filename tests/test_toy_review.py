"""A toy review with mistakes planted on purpose. Every checker must catch its own. No internet is used: OpenAlex is replaced by a small fake.

python tests/test_toy_review.py
"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

S = Path(__file__).resolve().parent.parent / "literature-review" / "scripts"; sys.path.insert(0, str(S)); sys.dont_write_bytecode = True
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"}
WORDS = "robot grasp contact force model learned from data under uncertainty with a policy that adapts online while the object slips and the sensor reports pressure at each finger".split()
prose = lambda k, n=140: " ".join(WORDS[(j * (k + 2) + k * j * j) % len(WORDS)] for j in range(n))
REFS = "\n\n".join(f"[{k}] A. Author and B. Writer. A study of something number {k}. In Proc. ICRA, pp. {k}-{k + 7}, 20{10 + k % 14}." for k in range(1, 30))


class Toy(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.tmp = tempfile.TemporaryDirectory(); c.f = Path(c.tmp.name) / "rev ñ"; c.run_("init_review.py", "--title", "Toy <review> & test")
        (c.f / "criteria.md").write_text("# Criteria\n- **C1** a robot grasps\n- **X1** C1 not met\n", encoding="utf-8")

    @classmethod
    def tearDownClass(c): c.tmp.cleanup()

    @classmethod
    def run_(c, script, *a, code=0):
        p = subprocess.run([sys.executable, str(S / script), str(c.f), *map(str, a)], capture_output=True, text=True, encoding="utf-8", env=ENV)
        assert p.returncode == code, f"{script} ended with {p.returncode}, expected {code}\n{p.stdout}\n{p.stderr}"
        return p.stdout + p.stderr

    def records(self): return [json.loads(l) for l in (self.f / "records/records.jsonl").read_text(encoding="utf-8").split("\n") if l]
    def put(self, path, text): p = self.f / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding="utf-8"); return p

    def test_1_import(self):
        self.assertIn("already a review", self.run_("init_review.py", "--title", "again", code=1))
        c = self.put("records/exports/scopus.csv", "Title,Abstract,DOI,Year,Authors\n" + "\n".join(f'"Learning to grasp object number {k} with touch","We learn a grasp policy number {k} from data.",10.1/a{k},20{10 + k},Doe J.' for k in range(1, 9)) + '\n"Survey","[No abstract available]",,2020,Roe R.\n')
        self.assertIn("expected 12", self.run_("import_records.py", c, "--source", "Scopus", "--expected", 12, code=1)); self.assertFalse((self.f / "records/records.jsonl").exists())
        self.run_("import_records.py", c, "--source", "Scopus", "--query", "Q1", "--expected", 9)
        self.assertIn("already imported", self.run_("import_records.py", c, "--source", "Scopus", code=1))
        r = self.put("records/exports/wos.ris", "TY  - JOUR\nTI  - Learning to Grasp Object Number 1\n      with Touch\nAU  - Doe, J\nAU  - Poe, E\nPY  - 2011\nDO  - https://doi.org/10.1/A1\nER  - \n\nTY  - JOUR\nTI  - Survey\nPY  - 1999\nER  - \n")
        b = self.put("records/exports/x.bib", '@article{k1, title={A {B}ayesian view of the slipping finger}, year=2021, abstract="Fingers slip.", eprint={2101.01234}}\n@misc{k2, title = "Planning a grasp for soft hands without a model", doi={10.48550/arXiv.2202.00001}, year={2022}}')
        self.run_("import_records.py", r, "--source", "WoS"); self.run_("import_records.py", b, "--source", "arXiv")
        R = self.records(); self.assertEqual(len(R), 12)                               # 9 + the other 'Survey' + 2 from BibTeX
        self.assertEqual([s[0] for s in R[0]["sources"]], ["Scopus", "WoS"]); self.assertEqual(sum(x["title"] == "Survey" for x in R), 2)
        self.assertEqual(next(x for x in R if x["title"].startswith("Planning"))["arxiv"], "2202.00001"); self.assertEqual(R[8]["abstract"], ""); self.assertIn("no abstract", R[8]["flags"])

    def test_2_screening(self):
        self.run_("make_batches.py", "--size", 6); self.assertIn("No new records", self.run_("make_batches.py", code=1)); M = json.loads((self.f / "screening/batches_main.json").read_text(encoding="utf-8")); T = {r["id"]: r for r in self.records()}
        t = "".join(p.read_text(encoding="utf-8") for p in (self.f / "screening/blind").rglob("*.*")); self.assertNotIn("Scopus", t); self.assertNotIn("sources", t)
        def answer(reader, out, spoil=None):
            for b, ids in M.items():
                A = [{"id": i, "decision": "exclude" if i in out else "no_abstract" if not T[i]["abstract"] else "include", "reason": "X1" if i in out else "", "evidence": T[i]["title"][:40] if i in out else ""} for i in ids]
                if spoil and b == "B001": spoil(A)
                self.put(f"screening/answers/{reader}/main_{b}.jsonl", "\n".join(map(json.dumps, A)))
        def spoil(A): A[0].update(decision="exclude", reason="X7", evidence="words that nobody wrote here"); A.pop(1); A[1]["decision"] = "maybe"; A.append(dict(A[2]))
        answer("bad", [], spoil); o = self.run_("check_answers.py", "--reader", "bad", code=1)
        for s in ("missing", "answered 2 times", "not allowed", "not in the list", "evidence is not in"): self.assertIn(s, o)
        answer("one", ["R00002", "R00003"]); answer("two", ["R00003", "R00004"]); self.run_("check_answers.py", "--reader", "one"); o = self.run_("compare_readers.py", "--a", "one", "--b", "two", "--tiebreak"); C = json.loads((self.f / "screening/compare_main_one_two.json").read_text(encoding="utf-8"))
        self.assertEqual((C["exclude"], sorted(C["disputed"]), len(C["pass"]), sorted(C["no_abstract"])), (["R00003"], ["R00002", "R00004"], 6, ["R00009", "R00010", "R00012"])); self.assertAlmostEqual(C["exclude_or_not"]["kappa"], .4, 2)
        t = "".join(p.read_text(encoding="utf-8") for p in (self.f / "screening/tiebreak").rglob("*.md")); self.assertNotIn("one", t.split()); self.assertNotIn("two:", t)
        self.run_("apply_decisions.py", "screening/agreed_main_one_two.csv", "--stage", "screening", "--who", "one + two")
        x = self.put("tie.csv", "id,decision,reason\nR00002,pass,\nR00004,exclude,X1\n"); self.run_("apply_decisions.py", x, "--stage", "screening", "--who", "three")
        self.assertIn("Nothing was recorded", self.run_("apply_decisions.py", self.put("x.csv", "id,decision,reason\nR99999,pass,\nR00001,exclude,\n"), "--stage", "screening", "--who", "x", code=1))

    def test_3_text(self):
        app = "\n\n".join(prose(k, 60) for k in range(40, 44)); P = [f"# Title\n\n{prose(1)}", f"{prose(2)}\n\nThe finger slips when\nthe pressure drops below half.", f"{prose(3)}\n\n## References\n\n{REFS}", REFS, f"{REFS}\n\nTable 4: results of every finger\n\n| a | b |\n|---|---|\n{prose(30, 40)}", app]
        self.put("texts/md/R00001.md", "".join(f"<!-- page {n} -->\n\n{c}\n\n" for n, c in enumerate(P, 1))); self.put("texts/md/R00005.md", "No marks here."); self.put("texts/md/R00006.md", "".join(f"<!-- page {n} -->\n\nReferences\n\n{c}\n\n" if n == 1 else f"<!-- page {n} -->\n\n{c}\n\n" for n, c in enumerate([prose(7), prose(8), "Downloaded from Some University\n\n" + prose(9)], 1)))
        o = self.run_("prepare_text.py", "R00001", "R00005", "R00006", "--strip", "Downloaded from .*", "--tokens", 400); self.assertIn("no '<!-- page N -->' marks", o); B = lambda i: "".join(p.read_text(encoding="utf-8") for p in sorted((self.f / "reading/blind" / i).glob("b*.md")))
        t = B("R00001"); self.assertNotIn("[7] A. Author and B. Writer", t.split("<!-- page 5 -->")[0]); self.assertIn("Table 4", t); self.assertIn(app[:80], t); self.assertNotIn("<!-- page 4 -->", t)     # the appendix and the table after the list stay
        self.assertEqual(sorted({int(n) for n in __import__("re").findall(r"page (\d+)", t)}), [1, 2, 3, 5, 6]); self.assertIn("[7]", (self.f / "texts/removed/R00001.md").read_text(encoding="utf-8"))
        t = B("R00006"); self.assertNotIn("Some University", t); self.assertIn(prose(7)[:60], t)                                                                          # 'References' in a table of contents removes nothing
        A = {"id": "R00001", "fields": {"a": {"value": 1, "page": 2, "quote": "slips when the pressure drops"}, "b": {"value": "not_reported", "page": "", "quote": ""}}}; g = self.put("reading/answers/m/good.json", json.dumps(A)); self.run_("check_quotes.py", g)
        A["fields"] |= {"c": {"value": 2, "page": 5, "quote": "slips when the pressure drops"}, "d": {"value": 3, "page": 1, "quote": "a sentence that was invented by the reader"}, "e": {"value": 4, "page": 1, "quote": ""}}; o = self.run_("check_quotes.py", self.put("reading/answers/m/bad.json", json.dumps(A)), code=1)
        for s in ("should be [2]", "not in the text", "no quote"): self.assertIn(s, o)

    def test_4_repeats(self):
        long = [" ".join(f"w{chr(97 + (k * 7 + j) % 26)}{chr(97 + (j * j + k) % 26)}{chr(97 + (j // 26) % 26)}" for j in range(400)) for k in (1, 5)]
        for i, t in (("R00007", long[0]), ("R00008", "A new title. " + long[0]), ("R00009", long[1])): self.put(f"texts/md/{i}.md", f"<!-- page 1 -->\n\n{t}\n")
        o = self.run_("find_repeats.py"); self.assertIn("R00007", o); self.assertRegex(o, r"R00007 .*~.*R00008"); self.assertNotRegex(o, r"R00009 .*~|~.*R00009")

    def test_5_citations(self):
        import snowball
        W = {f"W{k}": {"id": f"https://openalex.org/W{k}", "title": f"Learning to grasp object number {k} with touch" if k < 9 else f"Work number {k} about grasping things", "doi": f"https://doi.org/10.1/a{k}" if k < 9 else f"https://doi.org/10.2/n{k}", "publication_date": f"{2010 + k if k < 9 else 2015}-01-01", "publication_year": 2010 + k if k < 9 else 2015, "type": "article", "abstract_inverted_index": {"We": [0], "grasp": [1]}, "authorships": [{"author": {"display_name": "Doe"}}], "referenced_works": [f"https://openalex.org/W{q}" for q in ([k - 1, k + 20] if 1 < k < 9 else [])]} for k in range(1, 40)}
        W["W22"]["publication_date"] = "2030-01-01"; calls = {"n": 0, "die": 6}
        def fake(route, **q):
            calls["n"] += 1
            if calls["die"] and calls["n"] > calls["die"]: raise snowball.NoAnswer("OpenAlex does not answer (HTTP 429).")
            if route.startswith("works/doi:"): d = route[10:]; return next(({"id": w["id"]} for w in W.values() if w["doi"].endswith("/" + d) or w["doi"].endswith(d)), None)
            if route.startswith("works/W"): w = W[route[6:]]; return {**w, "cited_by_count": sum(w["id"] in v["referenced_works"] for v in W.values())}
            k, v = q["filter"].split(":", 1); ok = (lambda w: f"https://openalex.org/{v}" in w["referenced_works"]) if k == "cites" else (lambda w: w["id"].split("/")[-1] in v.split("|"))
            return {"results": [w for w in W.values() if ok(w) and not (k == "openalex" and w is W["W27"] and calls.get("hide"))], "meta": {"next_cursor": None}}
        read = self.put("read.csv", "id,decision,reason\n" + "".join(f"R0000{k},include,\n" for k in (1, 2, 5, 6, 7)) + "R00008,exclude,X1\n"); self.run_("apply_decisions.py", read, "--stage", "reading", "--who", "person")
        d = json.loads((self.f / "review.json").read_text(encoding="utf-8")); d["cutoff"] = "2026-12-31"; (self.f / "review.json").write_text(json.dumps(d), encoding="utf-8"); snowball.get = fake; sys.argv = ["snowball.py", str(self.f), "--round", "1"]; out = io.StringIO()
        with contextlib.redirect_stdout(out): self.assertEqual(snowball.main(), 2)
        self.assertIn("NOT FINISHED", out.getvalue()); done = json.loads((self.f / "citations/tracked.json").read_text(encoding="utf-8")); self.assertTrue(0 < len(done) < 5)      # an outage is not 'no citations'
        calls.update(die=0, hide=True)
        with contextlib.redirect_stdout(out): self.assertEqual(snowball.main(), 0)
        self.assertIn("details of 1 works did not arrive", out.getvalue()); self.assertEqual((self.f / "citations/round1/not_received.txt").read_text(encoding="utf-8").split(), ["W27"]); calls["hide"] = False
        with contextlib.redirect_stdout(out): self.assertEqual(snowball.main(), 0)
        self.assertEqual((self.f / "citations/round1/not_received.txt").read_text(encoding="utf-8"), "")
        found = {json.loads(l)["openalex"] for l in (self.f / "citations/round1/found.jsonl").read_text(encoding="utf-8").splitlines()}; self.assertEqual(found, {"W3", "W4", "W8", "W25", "W26", "W27"}); self.assertIn("W22", (self.f / "citations/round1/set_aside.jsonl").read_text(encoding="utf-8"))
        import common; rel = common.read_csv(self.f / "citations/relations.csv"); self.assertEqual(len(rel), len({(x["from"], x["to"]) for x in rel}))
        self.run_("import_records.py", self.f / "citations/round1/found.jsonl", "--source", "OpenAlex", "--round", 1); R = self.records(); self.assertEqual(sum(r["round"] == 1 for r in R), 3)          # the others were already known
        o = self.run_("citation_map.py", "--smallest", 2); self.assertIn("5 studies, 3 links", o); h = (self.f / "citations/map.html").read_text(encoding="utf-8"); self.assertIn("Toy &lt;review&gt;", h); self.assertNotIn("__D__", h)
        js = h.split("<script>")[1].split("</script>")[0]; self.assertNotRegex(js, r"\b(let|const|var)\s(?:[^;=]*,)?\s*(top|parent|self|name|status|origin)\s*=")      # 'let top' once left the page blank
        if shutil.which("node"): self.assertEqual(subprocess.run(["node", "--check", str(self.put("map.js", js))], capture_output=True).returncode, 0)

    def test_6_funnel(self):
        o = self.run_("funnel.py"); self.assertIn("Included: 5", o); J = json.loads((self.f / "counts/funnel.json").read_text(encoding="utf-8")); w = J["ways"][0]; self.assertEqual((w["rows"], w["duplicates"], w["records"], w["screening"]["excluded"]), (13, 1, 12, 2)); import xml.dom.minidom as x; x.parse(str(self.f / "counts/flow.svg"))
        self.assertEqual(J["ways"][1]["screening"]["pending"], 3); before = (self.f / "counts/funnel.json").read_bytes(); self.run_("apply_decisions.py", self.put("y.csv", "id,decision,reason\nR00003,include,\n"), "--stage", "reading", "--who", "slip")
        self.assertIn("did not let it pass", self.run_("funnel.py", code=1)); self.assertEqual(before, (self.f / "counts/funnel.json").read_bytes())

    def test_7_pdf(self):
        try: import pymupdf
        except ImportError: self.skipTest("PyMuPDF is not installed")
        d = pymupdf.open(); [d.new_page().insert_textbox((50, 50, 540, 780), f"Page {n}. " + prose(n, 200)) for n in (1, 2)]; p = self.f / "texts/pdf/R00010.pdf"; p.parent.mkdir(exist_ok=True); d.save(p); q = p.with_name("R00011.pdf"); q.write_text("<html>Log in</html>")
        self.assertIn("not a PDF", self.run_("pdf_to_text.py", p, q, code=1)); self.assertIn("<!-- page 2 -->", (self.f / "texts/md/R00010.md").read_text(encoding="utf-8"))


class Planted(unittest.TestCase):
    """Faults that an independent reader found in the first version, one test each."""
    run_ = Toy.__dict__["run_"]; records = Toy.records; put = Toy.put

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); type(self).f = self.f = Path(self.tmp.name) / "r"; self.run_("init_review.py", "--title", "t"); (self.f / "criteria.md").write_text("# Criteria v1\n", encoding="utf-8")

    def tearDown(self): self.tmp.cleanup()

    def add(self, n=6):
        self.put("e.csv", "Title,Abstract,DOI,Year\n" + "".join(f"A study of the slipping finger number {k},We study finger {k}.,10.1/a{k},2020\n" for k in range(1, n + 1))); self.run_("import_records.py", "e.csv", "--source", "S")

    def test_conflicting_records_stay(self):
        p = self.put("e.csv", "Title,Abstract,DOI,Year\n" + "\n".join(["Control of a soft robot finger with touch,first,10.1/a,2020", "Control of a soft robot finger with touch,second,10.1/b,2021", "Something else entirely about bridges,third,10.1/a,2020", "Control of a soft robot finger with touch,again,10.1/b,2021"]) + "\n")
        o = self.run_("import_records.py", p, "--source", "S"); R = self.records(); self.assertEqual(len(R), 3); self.assertEqual({r["abstract"] for r in R}, {"first", "second", "third"}); self.assertTrue(all(any("duplicate" in q for q in r["flags"]) for r in R)); self.assertIn("different title", (self.f / "records/to_check.csv").read_text(encoding="utf-8")); self.assertIn("kept apart", o)

    def test_formats(self):
        med = "".join(f"PMID- {k}\nTI  - A trial of finger\n      pressure number {k}\nAB  - Text {k}.\nFAU - Doe, J\nDP  - 2020 Jan\nLID - 10.9/m{k} [doi]\nJT  - Hands\n\n" for k in (1, 2, 3)); wos = "FN Clarivate Analytics Web of Science\nVR 1.0\n" + "".join(f"PT J\nAU Doe, J\n   Roe, R\nTI Measuring slip in\n   gripper number {k}\nAB Text.\nPY 2021\nDI 10.8/w{k}\nER\n\n" for k in (1, 2)) + "EF\n"
        self.run_("import_records.py", self.put("m.txt", med), "--source", "PubMed", "--expected", 3); self.run_("import_records.py", self.put("w.txt", wos), "--source", "WoS", "--expected", 2); R = self.records(); self.assertEqual(len(R), 5); self.assertEqual((R[0]["title"], R[0]["doi"], R[0]["year"], R[3]["authors"]), ("A trial of finger pressure number 1", "10.9/m1", 2020, "Doe, J; Roe, R"))
        self.run_("import_records.py", self.put("a.bib", '@article{a key 1, title = "Schr{\\"o}dinger and the {F}inger", author = "M{\\\'e}ndez, A. and Roe, R.", year = 2020, month = jan # "~1"}\n@inproceedings{k2,\n title={On \\v{C}ech grasps},\n year={2019}\n}\n'), "--source", "B", "--expected", 2); T = [r["title"] for r in self.records()]; self.assertIn("Schrödinger and the Finger", T); self.assertIn("On Čech grasps", T)
        self.assertIn("cannot be read", self.run_("import_records.py", self.put("b.bib", "@article{x, title={Never closed, year=2020}\n"), "--source", "B", code=1)); self.assertIn("not recognised", self.run_("import_records.py", self.put("c.txt", "Some notes\nabout papers\n"), "--source", "B", code=1)); self.assertIn("no title column", self.run_("import_records.py", self.put("d.csv", "Titel,DOI\nx,y\n"), "--source", "B", code=1)); self.assertIn("looks cut", self.run_("import_records.py", self.put("e.ris", "TY  - JOUR\nTI  - A\nER  - \n\nTY  - JOUR\nTI  - B\n"), "--source", "B", code=1))

    def test_rows_are_counted_once(self):
        X = [json.dumps({"openalex": f"W{k}", "title": f"Work number {k} about grasping things", "venue": "A\u2028B"}, ensure_ascii=False) for k in range(5)]; self.run_("import_records.py", self.put("f.jsonl", "\n".join(X[:3])), "--source", "O", "--round", 1); self.run_("import_records.py", self.put("f.jsonl", "\n".join(X)), "--source", "O", "--round", 1)
        self.run_("import_records.py", self.put("abs.csv", "id,title,abstract\nC1_00001,Work number 0 about grasping things,Found later.\nC1_00002,A quite different paper on bridges,Wrong one.\n"), "--fill"); R = self.records(); self.assertEqual((R[0]["abstract"], R[1]["abstract"]), ("Found later.", "")); self.run_("funnel.py"); w = json.loads((self.f / "counts/funnel.json").read_text(encoding="utf-8"))["ways"][1]; self.assertEqual((w["rows"], w["duplicates"], w["records"]), (5, 0, 5))

    def test_second_reader_on_exclusions(self):
        self.add(20); self.run_("make_batches.py", "--size", 20); ids = json.loads((self.f / "screening/batches_main.json").read_text(encoding="utf-8"))["B001"]; out = ids[:6]
        A = lambda r, s, b, D: self.put(f"screening/answers/{r}/{s}_{b}.jsonl", "\n".join(json.dumps({"id": i, "decision": d, "reason": "X1" if d == "exclude" else "", "evidence": ""}) for i, d in D.items()))
        A("one", "main", "B001", {i: "exclude" if i in out else "include" for i in ids}); o = self.run_("make_batches.py", "--set", "second", "--after", "one"); self.assertIn("6 exclusions of one and 2 decoys", o); M = json.loads((self.f / "screening/batches_second.json").read_text(encoding="utf-8")); self.assertEqual(len(M["B001"]), 8); self.assertNotIn("decoy", (self.f / "screening/blind/second/B001/README.txt").read_text(encoding="utf-8"))
        A("two", "second", "B001", {i: "exclude" if i in out[:4] else "include" for i in M["B001"]}); self.run_("compare_readers.py", "--a", "one", "--b", "two", "--set-b", "second", "--serial"); C = json.loads((self.f / "screening/compare_main_one_two.json").read_text(encoding="utf-8")); self.assertEqual((sorted(C["exclude"]), len(C["pass"]), C["exclusions_confirmed"]), (sorted(out[:4]), 16, "4 of 6"))
        A("two", "second", "B001", {i: "Exclude" for i in M["B001"]}); self.assertIn("not allowed", self.run_("compare_readers.py", "--a", "one", "--b", "two", "--set-b", "second", code=1)); self.put("ids.txt", "R00001\nR77777\n"); self.assertIn("R77777", self.run_("make_batches.py", "--set", "t", "--only", "ids.txt", code=1))

    def test_decisions_without_final_newline(self):
        self.add(3); D = self.f / "decisions.csv"; D.write_text("id,stage,decision,reason,who,date\nR00001,screening,pass,,a,2026-01-01", encoding="utf-8"); self.run_("apply_decisions.py", self.put("d.csv", "id,decision,reason\nR00002,pass,\n"), "--stage", "screening", "--who", "b"); self.run_("funnel.py"); self.assertEqual(json.loads((self.f / "counts/funnel.json").read_text(encoding="utf-8"))["ways"][0]["screening"]["decided"], 2)

    def test_versions_count_once(self):
        self.add(4); self.put("versions.csv", "id,version_of,note\nR00002,R00001,preprint\nR00004,R00001,found before screening\n"); self.put("s.csv", "id,decision,reason\n" + "".join(f"R0000{k},pass,\n" for k in (1, 2, 3))); self.run_("apply_decisions.py", "s.csv", "--stage", "screening", "--who", "a"); self.put("q.csv", "id,decision,reason\nR00003,exclude,X1\n"); self.run_("apply_decisions.py", "q.csv", "--stage", "quick", "--who", "a"); self.put("t.csv", "id,decision,reason\nR00001,include,\nR00002,include,\n"); self.run_("apply_decisions.py", "t.csv", "--stage", "reading", "--who", "a")
        self.run_("funnel.py"); w = json.loads((self.f / "counts/funnel.json").read_text(encoding="utf-8"))["ways"][0]; self.assertEqual((w["included"], w["reports_included"], w["records"], w["duplicates"], w["full_text"]["read"], w["full_text"]["excluded_by_reason"]), (1, 2, 3, 1, 3, {"X1": 1}))

    def test_own_text_is_kept(self):
        self.add(2); app = "This part explains how the finger was built and why the sensor was placed near the tip, as Doe et al. (2019) suggested for a similar hand. " * 9; cmp_ = "Table 5 compares our finger with earlier ones.\n\n| Work | Year | Error |\n|---|---|---|\n" + "".join(f"| Author {k} | 20{10 + k} | 0.{k} |\n" for k in range(1, 8)) + "\nThe error of our finger is half of the best earlier one, and it needs no calibration when the surface changes, which none of the others can do."
        P = [prose(1), f"Contents\n\nIntroduction 3\n\nReferences\n\nAppendix 9", prose(3), prose(4), f"{prose(5)}\n\nReferences\n\n{REFS}", REFS, app, cmp_, "Downloaded from the public repository, the data show how the finger behaves in every test and what happens when the pressure changes, which matters because the policy was trained on another hand and had never seen this surface before it was tried."]
        self.put("texts/md/R00001.md", "A title page before the first mark.\n\n" + "".join(f"<!-- page {n} -->\n\n{c}\n\n" for n, c in enumerate(P, 1))); o = self.run_("prepare_text.py", "R00001", "--strip", "Downloaded from"); t = "".join(p.read_text(encoding="utf-8") for p in sorted((self.f / "reading/blind/R00001").glob("b*.md")))
        for s in ("before the first mark", prose(3)[:50], prose(4)[:50], "how the finger was built", "half of the best earlier one", "public repository, the data show"): self.assertIn(s, t)
        self.assertNotIn("<!-- page 6 -->", t); self.assertIn("whole pages: 6", o); self.assertIn("1 long lines", o)

    def test_strict_quotes(self):
        self.add(1); self.put("texts/md/R00001.md", "<!-- page 1 -->\n\nThe error was 1.5 percent of the full range and the offset was -3 mm. This sentence starts here and\n\n<!-- page 2 -->\n\nends on the following page. Nothing else was measured in the second trial.\n")
        def q(page, quote, code): return self.run_("check_quotes.py", self.put("reading/answers/m/a.json", json.dumps({"id": "R00001", "x": {"page": page, "quote": quote}})), code=code)
        q(1, "error was 1.5 percent of the full", 0); q(1, "sentence starts here and ends on the following", 0); self.assertIn("decimal point", q(1, "error was 15 percent of the full", 1)); self.assertIn("decimal point", q(1, "the offset was 3 mm", 1)); self.assertIn("should be [2]", q(1, "Nothing else was measured in the second", 1)); self.put("reading/answers/m/b.json", json.dumps({"id": "R00001"})); self.assertIn("no quotes at all", self.run_("check_quotes.py", "reading/answers/m/b.json", code=1))

    def test_reading_answers(self):
        self.add(3); [self.put(f"texts/md/R0000{k}.md", f"<!-- page 1 -->\n\n{prose(k)}\n\n<!-- page 2 -->\n\n{prose(k + 9)}\n") for k in (1, 2)]; self.run_("prepare_text.py", "R00001", "R00002"); C = {c: {"value": "met", "page": "1", "note": ""} for c in ("C1", "C2", "C3")}
        self.put("reading/answers/m/quick_R00001.json", json.dumps({"id": "R00001", "pages_read": 2, "decision": "pass", "reason": "", "criteria": C, "quotes": []})); self.run_("check_reading.py", "--reader", "m", "--stage", "quick"); self.put("reading/answers/m/quick_R00002.json", json.dumps({"id": "R00002", "pages_read": 1, "decision": "exclude", "reason": "X8", "criteria": C, "quotes": []})); o = self.run_("check_reading.py", "--reader", "m", "--stage", "quick", code=1)
        for s in ("1 pages read", "X8", "without a quote"): self.assertIn(s, o)
        (self.f / "criteria.md").write_text("# Criteria v2\n", encoding="utf-8"); (self.f / "reading/answers/m/quick_R00002.json").unlink(); o = self.run_("update_criteria.py"); self.assertIn("1 unread folders updated. 1 already read", o); self.assertIn("v1", (self.f / "reading/blind/R00001/criteria.md").read_text(encoding="utf-8")); self.assertIn("v2", (self.f / "reading/blind/R00002/criteria.md").read_text(encoding="utf-8"))

    def test_readme_of_the_folder(self):
        import re; t = (self.f / "README.md").read_text(encoding="utf-8"); names = [x for x in re.findall(r"`([^`]+)`", t) if not x.startswith("R0")]
        self.assertGreater(len(names), 8); self.assertEqual([x for x in names if not (self.f / x).exists()], []); self.assertEqual([p.name for p in self.f.iterdir() if p.name not in t and p.name not in ("README.md", ".gitignore", "texts")], [])

    def test_seeds_and_search(self):
        self.put("seeds.csv", "title,doi,arxiv,origin,held_back,verified_on\nA study of the slipping finger number 1,10.1/a1,,me,,\nA study of the slipping finger number 2,10.1/a2,,me,yes,\nAn invented paper about fingers,10.1/zz,,me,yes,\n"); self.add(1); self.run_("import_records.py", "seeds.csv", "--source", "Known papers"); o = self.run_("seeds.py", "--recall"); self.assertIn("tuning: 1 of 1", o); self.assertIn("held back: 0 of 2", o); self.assertIn("No seed has been verified", o)
        t = self.f / "seeds.csv"; t.write_text(t.read_text(encoding="utf-8").replace("me,,\n", "me,,2026-01-01\n").replace("number 2,10.1/a2,,me,yes,", "number 2,10.1/a2,,me,yes,2026-01-01"), encoding="utf-8"); o = self.run_("seeds.py", "--recall"); self.assertIn("held back: 0 of 1", o); self.assertIn("Left out, because --verify did not confirm that they exist: An invented paper", o); self.assertIn("no wildcards", self.run_("search_openalex.py", "--query", "slip*", code=1))

    def test_seed_verification(self):
        import runpy, snowball
        W = lambda t, a, d: {"id": "https://openalex.org/W1", "title": t, "doi": "https://doi.org/" + d, "publication_year": 2020, "authorships": [{"author": {"display_name": x}} for x in a]}
        real = [W("A study of the slipping finger", ["Ana M\u00e9ndez", "R. Roe"], "10.1/a1"), W("Pressure at the edge of a soft finger", ["L. Poe"], "10.1/a2")]
        self.put("seeds.csv", "title,authors,doi,arxiv,origin,held_back,verified_on\nA study of the slipping finger,Mendez and Roe,,,me,,\nPressure at the edge of a soft finger,\"Moreau, Castellanos\",,,me,,\nAn invented paper about fingers,Nobody,,,me,,\n"); old, argv, out = snowball.get, sys.argv, io.StringIO()
        snowball.get = lambda route, **q: {"results": [x for x in real if x["title"].split()[1] in q["filter"]]}; sys.argv = ["seeds.py", str(self.f), "--verify"]
        try:
            with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as e: runpy.run_path(str(S / "seeds.py"), run_name="__main__")
        finally: snowball.get, sys.argv = old, argv
        o = out.getvalue(); self.assertEqual(e.exception.code, 1); self.assertIn("ok         A study", o); self.assertIn("OTHER AUTHORS  Pressure", o); self.assertIn("NOT FOUND  An invented", o)
        rows = (self.f / "seeds.csv").read_text(encoding="utf-8").split("\n"); self.assertIn("10.1/a1", rows[1]); self.assertNotIn("10.1/a2", rows[2])

    def test_long_lists(self):
        import runpy, snowball
        W = [{"id": f"https://openalex.org/W{k}", "title": f"Work {k}", "doi": "", "publication_year": 2020, "authorships": []} for k in range(450)]; old, argv, seen = (snowball.get, snowball.KEY), sys.argv, []
        def fake(route, **q):          # like OpenAlex since 2026: a cursor needs a key, a page does not
            seen.append(q)
            if "cursor" in q and not snowball.KEY: raise snowball.NoAnswer("OpenAlex refused the request (401).")
            n = int(q.get("page", 1)) - 1 if "cursor" not in q else int(q["cursor"].strip("*") or 0); z = q["per-page"]; return {"results": W[n * z:(n + 1) * z], "meta": {"count": fake.count, "next_cursor": str(n + 1) if (n + 1) * z < len(W) else None}}
        fake.count = len(W); snowball.get = fake
        try:
            for key in ("", "a-key"):
                snowball.KEY = key; self.assertEqual(len({x["id"] for x in snowball.every(filter="cites:W1")}), 450)
            snowball.KEY = ""; sys.argv = ["search_openalex.py", str(self.f), "--query", "slip", "--name", "L"]
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as e: runpy.run_path(str(S / "search_openalex.py"), run_name="__main__")
            self.assertEqual(e.exception.code, 0); self.assertEqual(len((self.f / "records/exports/openalex_L.jsonl").read_text(encoding="utf-8").splitlines()), 450)
            fake.count = 10001
            with self.assertRaises(snowball.NoAnswer): list(snowball.every(filter="cites:W1"))
        finally: (snowball.get, snowball.KEY), sys.argv = old, argv


if __name__ == "__main__": unittest.main(verbosity=1)
