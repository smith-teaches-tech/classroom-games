#!/usr/bin/env python3
# Run from anywhere:  python3 extended-essay/_build/build_steps.py   (rewrites every step page listed in STEPS). The leading underscore keeps this folder off GitHub Pages.
"""Builds extended-essay/students/step-N/index.html for the live steps.
Content lives in STEPS below. Output is plain HTML that can also be edited by hand."""
import os, json, html

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "students")

ASD_SUBJECTS = ["Language A", "Language B", "Visual Arts", "Biology", "Chemistry", "Physics",
                "Business Management", "Global Politics", "Psychology", "Mathematics"]

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{page_title} | EE for Students</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="../../shared/ee.css">
<link rel="stylesheet" href="../../shared/steps.css">
</head>
<body data-step="{n}">
<script src="../../shared/site-nav.js"></script>
<div class="shell narrow">
  <header class="hero">
    <p class="stepno" id="stepno"></p>
    <h1>{title}</h1>
    <p class="lede">{lede}</p>
  </header>

  <main class="step-body">
{body}

    <div data-tool="step-{n}"></div>

    <nav class="stepnav" id="stepnav" aria-label="Steps"></nav>
  </main>

</div>

<script src="../../data/steps.js"></script>
<script src="../../shared/step-nav.js"></script>
<script src="../../shared/thinking-tools.js"></script>
<script>
{script}
EETools.define({tool});
</script>
</body>
</html>
"""

def tool_js(d):
    # json for data; functions (prefill) are injected as raw JS via placeholders
    s = json.dumps(d, ensure_ascii=False, indent=1)
    for k, v in PREFILLS.items():
        s = s.replace('"%s"' % k, v)
    return s

PREFILLS = {
    "__PREFILL_SUBJECT__": 'function(){ var p=EETools.read("step-1","pathway"); if(p==="Interdisciplinary (two subjects)"){ var a=EETools.read("step-1","sub1")||"", b=EETools.read("step-1","sub2")||""; return (a||b)?"Interdisciplinary: "+[a,b].filter(Boolean).join(" + "):"Interdisciplinary"; } if(p==="Subject-focused (one subject)"){ return EETools.read("step-1","subject")||""; } return ""; }',
    "__PREFILL_STYLE__": 'function(){ return EETools.read("step-2","style")||""; }',
    "__PREFILL_TOPIC__": 'function(){ return EETools.read("step-1","chosen")||""; }',
    "__PREFILL_BQ__": 'function(){ return EETools.read("step-8","bq")||""; }',
    "__PREFILL_GAP__": 'function(){ return EETools.read("step-9","gap")||""; }',
}

# Source targets by subject group (decided 25 Oct 2026). Based on the bibliographies of the IB sample
# essays that earned a B or higher in each subject group. Shown in steps 7 and 9; the step 7 counter uses __TARGET_COLLECT__.
SOURCE_GROUPS = [
 # (data-group, subjects, collect, annotate, what counts)
 ("big",  "Biology, Chemistry, Physics, Business Management, Global Politics, Psychology, interdisciplinary essays", 25, 12, "Scholarly articles, books, reports and data."),
 ("va",   "Visual Arts", 22, 10, "Includes the 3 or 4 artworks your essay analyses (your primary sources)."),
 ("lang", "Language A, Language B", 18, 8, "Includes your primary text or texts: the novel, play, poems, films or songs you analyse."),
 ("math", "Mathematics", 12, 6, "Textbooks, papers and reliable mathematical references."),
]
# Source plan (14 Dec 2026): collect more now, keep fewer later. Background, Current, Methods, Primary add up to the
# collect target. Background sources are archived before annotating, so Current + Methods cover the annotate target.
# Historical sources (step 5) are optional and have no target.
SOURCE_PLAN = {
 "big":  dict(background=8, current=13, methods=4, primary=0),
 "va":   dict(background=8, current=7,  methods=3, primary=4),
 "lang": dict(background=8, current=6,  methods=2, primary=2),
 "math": dict(background=5, current=4,  methods=3, primary=0),
}
for _g, _s, _c, _a, _w in SOURCE_GROUPS:
    _p = SOURCE_PLAN[_g]
    assert _p["background"] + _p["current"] + _p["methods"] + _p["primary"] == _c, _g
    assert _p["current"] + _p["methods"] >= _a, _g
# Which source group the student is in, from their step 1 answers ("" = not chosen yet).
GROUP_FN = ('function(){ var p=EETools.read("step-1","pathway")||""; if(p==="Interdisciplinary (two subjects)") return "big"; '
            'if(p!=="Subject-focused (one subject)") return ""; var s=EETools.read("step-1","subject")||""; if(!s) return ""; '
            'if(s==="Language A"||s==="Language B") return "lang"; if(s==="Visual Arts") return "va"; if(s==="Mathematics") return "math"; return "big"; }')
# Step 7 counter target for the student's group (0 = no target shown until a subject is chosen in step 1).
PREFILLS["__TARGET_COLLECT__"] = 'function(){ var t=%s; return t[(%s)()]||0; }' % (json.dumps({g:c for g,_,c,_,_ in SOURCE_GROUPS}), GROUP_FN)
# Highlights the student's row in the targets table (steps 7 and 9).
GROUP_SCRIPT = """/* highlight the source target for the subject chosen in step 1 */
(function(){
  var g = (%s)();
  if(!g) return;
  document.querySelectorAll('table.targets tr[data-group="'+g+'"]').forEach(function(r){ r.classList.add("mine"); });
  document.querySelectorAll(".targets-note").forEach(function(x){ x.hidden=false; });
  var plan = %s[g];
  document.querySelectorAll(".srcn[data-src]").forEach(function(x){ var v = plan[x.getAttribute("data-src")]; if(v) x.textContent = v; });
})();""" % (GROUP_FN, json.dumps({g: dict(SOURCE_PLAN[g], collect=c, annotate=a) for g,_,c,a,_ in SOURCE_GROUPS}))

def targets_table():
    rows = "\n".join('        <tr data-group="%s"><th>%s</th><td>%d</td><td>%d</td><td>%s</td></tr>' % (g, html.escape(s), c, a, html.escape(w)) for g,s,c,a,w in SOURCE_GROUPS)
    return """    <div class="tablewrap"><table class="info targets">
      <thead><tr><th>Subject</th><th>Collect (step 7)</th><th>Annotate (step 9)</th><th>What counts</th></tr></thead>
      <tbody>
%s
      </tbody></table></div>
    <p class="small muted targets-note" hidden>Your subject from step 1 is highlighted.</p>""" % rows

def source_chart():
    def n(v): return str(v) if v else "&ndash;"
    rows = "\n".join('        <tr data-group="%s"><th>%s</th><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td><b>%d</b></td><td><b>%d</b></td></tr>' % (
        g, html.escape(s), n(SOURCE_PLAN[g]["background"]), n(SOURCE_PLAN[g]["current"]), n(SOURCE_PLAN[g]["methods"]),
        n(SOURCE_PLAN[g]["primary"]), c, a) for g,s,c,a,_ in SOURCE_GROUPS)
    return """    <div class="tablewrap"><table class="info targets">
      <thead><tr><th>Subject</th><th>Background (step 3)</th><th>Current (step 4)</th><th>Methods (step 6)</th><th>Primary texts or artworks</th><th>Collect (step 7)</th><th>Keep and annotate (step 9)</th></tr></thead>
      <tbody>
%s
      </tbody></table></div>
    <p class="small muted targets-note" hidden>Your subject from step 1 is highlighted.</p>""" % rows

def checklist(items):
    return {"heading": "Before you move on", "prompts": [{"id": "done", "type": "checklist", "label": "Tick each one when it is true.", "items": items}]}

STEPS = []

# ───────────────────────── STEP 0 ─────────────────────────
STEPS.append(dict(
 n=0, crumb="Start here", title="Start here",
 desc="What the IB Extended Essay is, how the steps on this site work, and how to set up your RRS (your EE notebook).",
 lede="What the extended essay is, how this site works, and the one document you need before you begin.",
 body="""
    <h2>What the extended essay is</h2>
    <p class="why">The extended essay (EE) is an independent research project on a question you choose. You investigate your question, then write up what you find as a formal academic essay.</p>
    <div class="kv">
      <div class="panel"><h3>4,000 words maximum</h3><p>Examiners stop reading at 4,000 words. Anything after that point isn't marked.</p></div>
      <div class="panel"><h3>One subject or two</h3><p>A subject-focused essay uses one DP (Diploma Programme) subject. An interdisciplinary essay combines two DP subjects through one of five frameworks.</p></div>
      <div class="panel"><h3>Three reflection sessions</h3><p>You meet your supervisor three times: a first session, an interim (middle) session, and a final session called the viva voce.</p></div>
      <div class="panel"><h3>A 500-word reflective statement</h3><p>You write it after the viva voce, on the Reflection and Progress Form (RPF). It's marked under Criterion E.</p></div>
    </div>
    <p>IB examiners mark the essay out of 30 across five criteria (A Framework for the essay, B Knowledge and understanding, C Analysis and line of argument, D Discussion and evaluation, E Reflection). The mark becomes a grade from A to E. Your EE grade and your TOK grade together can earn up to three points towards your diploma. A grade E in the EE is a failing condition: you won't be awarded the diploma.</p>

    <h2>How the core fits together</h2>
    <div class="kv">
      <div class="panel"><h3>CAS</h3><p>Shows you what you care about. What you care about is often the best place to find an EE topic.</p></div>
      <div class="panel"><h3>TOK</h3><p>Teaches you to ask questions: what counts as evidence in a subject, and which methods the subject trusts.</p></div>
      <div class="panel"><h3>Your subjects</h3><p>Give you the knowledge, concepts and terms.</p></div>
      <div class="panel"><h3>The EE</h3><p>Is where you put all three together, on your own question.</p></div>
    </div>

    <h2>How this site works</h2>
    <p>There are 19 steps in four stages: Explore, Narrow, Research and write, and After submission. Do them in order. Each step page has:</p>
    <ul>
      <li><b>A short guide:</b> why the step matters and what to do.</li>
      <li><b>A thinking tool:</b> questions that help you brainstorm. Nothing is submitted or graded. You keep your answers in your RRS (see below).</li>
      <li><b>Before you move on:</b> a short checklist at the end of the thinking tool.</li>
    </ul>
    <p>The bar at the top of every page takes you to the steps, subject guides, sample essays, criteria, academic integrity and the official IB guide. If you leave a step to read a subject guide or a sample essay, use the "Back to Step" link under the bar to return to your step.</p>
    <p>Your extended essay is your own independent work. The thinking tools only ask questions. They never write anything for you.</p>

    <h2>Set up your RRS before anything else</h2>
    <p>The IB strongly recommends that every EE student keeps a <b>researcher's reflection space (RRS)</b>. Your RRS is your own EE notebook. In it you record what you read, what you think, the questions that come up and the decisions you make. You'll use your RRS to prepare for each reflection session. It's also the best source for your reflective statement at the end.</p>
    <p>Your teacher will tell you which kind of RRS to keep:</p>
    <div class="kv">
      <div class="panel"><h3>A paper notebook</h3><p>Write your answers to each thinking tool by hand in your EE notebook. Then take a photo of the pages and add the photo to your RRS in Folio.</p></div>
      <div class="panel"><h3>A Google Doc</h3><p>Make a Google Doc called <b>EE RRS: your name</b>. Use the <b>Copy for Google Docs</b> button to copy each thinking tool into your doc.</p></div>
    </div>
    <ol class="do">
      <li>Start each entry with today's date and the name of the step.</li>
      <li>Answer the thinking tool below in your RRS. You can type your answers on this page first, or write straight into your notebook.</li>
      <li>Do the same at every step. Add your own notes in between: reactions to sources, new questions, and things you changed your mind about.</li>
    </ol>
    <p>Your dated entries show how your ideas grew over time. They're also evidence that your essay is your own work.</p>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Reflection and the extended essay" and "Assessment".</p>
""",
 tool=dict(id="step-0", stepLabel="Start here", title="Who are you as a researcher?",
  intro="Answer quickly and honestly. You're looking for patterns in what already interests you. Your EE topic is often hiding in your answers.",
  sections=[
   {"heading":"You as a thinker","prompts":[
     {"id":"questions","type":"long","label":"What questions do you keep coming back to, in class, online or with friends?","rows":3},
     {"id":"argue","type":"long","label":"What have you argued about this year? What side were you on, and why?","rows":3},
     {"id":"flow","type":"text","label":"In which class do you lose track of time?"}]},
   {"heading":"You as a doer","prompts":[
     {"id":"cas","type":"long","label":"Which CAS experiences mattered most to you? What did they make you curious about?","rows":3},
     {"id":"hobby","type":"long","label":"What do you make, fix, play, collect, follow or practise outside school?","rows":3}]},
   {"heading":"You as a researcher","prompts":[
     {"id":"lookedup","type":"long","label":"What have you looked up recently just because you wanted to know?","rows":3},
     {"id":"subjects","type":"multi","label":"Which of these DP subjects do you study?","options":ASD_SUBJECTS},
     {"id":"pattern","type":"long","label":"Look back over your answers. What pattern do you notice? Write two or three possible areas you could research.","rows":3}]},
   checklist(["I know the EE has a 4,000-word limit and three reflection sessions.",
              "I know whether my RRS is a notebook or a Google Doc.",
              "My answers to this thinking tool are in my RRS."])
  ])
))

# ───────────────────────── STEP 1 ─────────────────────────
STEPS.append(dict(
 n=1, crumb="Step 1", title="Choose a subject and a broad topic",
 desc="Choose a broad EE topic, pick the subject-focused or interdisciplinary pathway, and check that your subject fits.",
 lede="Start with something you care about. Then decide which subject (or which two subjects) you'll use to study it.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">You'll work on this topic for more than a year. The IB guide calls choosing a topic "arguably the most important stage" of the extended essay. Your topic shapes everything that follows.</p>
    <p>For now you only need a <b>broad topic</b>: an area such as "sport and national identity" or "water use in desert cities". You'll narrow your broad topic into a research question later, in steps 8 to 10.</p>

    <h2>One topic, several subjects</h2>
    <p>The same broad topic can become very different essays, depending on which subject you use to study it. The IB guide uses sport as an example:</p>
    <div class="tablewrap"><table class="info">
      <thead><tr><th>Subject</th><th>How that subject might approach sport</th></tr></thead>
      <tbody>
        <tr><th>Global Politics</th><td>Explore global discourses (the ways people talk and write) about women in sport, and how these discourses influence political decisions about gender rights.</td></tr>
        <tr><th>Business Management</th><td>Analyse a case study of a brand sponsoring a football club.</td></tr>
      </tbody></table></div>
    <p>An essay belongs to a subject when you use that subject's <b>concepts, methods and theories</b> to investigate the topic.</p>

    <h2>Choose your pathway</h2>
    <div class="kv">
      <div class="panel"><h3>Subject-focused pathway</h3><p>One DP subject. The IB strongly recommends a subject you already study in the DP, so you can build on concepts and methods you know.</p></div>
      <div class="panel"><h3>Interdisciplinary pathway</h3><p>Two DP subjects combined, placed within one of the five interdisciplinary frameworks (broad themes set by the IB). The IB strongly recommends that you study at least one of the two subjects.</p></div>
    </div>
    <p><b>The five interdisciplinary frameworks</b>, with some of the IB's suggested topic areas:</p>
    <ul>
      <li><b>Power, equality, justice:</b> health, education, racism, gender, poverty, fairness, conflict.</li>
      <li><b>Culture, identity, expression:</b> belief systems, the politics of identity, sporting competitions, art and science, music, protests, cultural heritage, gaming.</li>
      <li><b>Movement, time, space:</b> migration, refugees, virtual communities, astronomy, urbanism, social media, globalization, museums.</li>
      <li><b>Evidence, measurement, innovation:</b> art and science, literature and science, mathematics in science, gaming, social media.</li>
      <li><b>Sustainability, development, change:</b> environmental, social and economic sustainability; economic and social development; food; health; poverty.</li>
    </ul>
    <p>Your topic only needs to fit one framework broadly. It doesn't need to cover every word in the framework's name. The two subjects don't need an even 50/50 balance. The balance depends on your research question.</p>
    <div class="note warn"><p style="margin:0"><b>Rule:</b> Environmental Systems and Societies (ESS) and Literature and Performance are "cross-disciplinary" subjects. You can write a subject-focused essay in either subject. You can't use either one in the interdisciplinary pathway.</p></div>

    <h2>Rules to know for your subject</h2>
    <p>Before you hand in your subject choice, read the <a href="../../subjects/">subject guide</a> for your first-choice subject <b>and</b> your backup subject. Each subject guide explains what the IB expects in that subject. It also has example research questions and a thinking tool to test your idea.</p>
    <ul>
      <li><b>Language A:</b> the essay must be based on one or more clearly defined texts. At least one text must have been originally written in the language of your essay. You can't base the essay on a text you studied in your language and literature course. Avoid biographical, historical or sociological topics: the focus must be literary or language analysis.</li>
      <li><b>Language B:</b> you can't write a Language B essay in a language you study as Language A. Every text you analyse must have been originally written or spoken in the target language (the language you're learning). Translations are not accepted.</li>
      <li><b>Visual Arts:</b> the essay must stay focused on artistic meaning and analysis. Don't drift into psychology, history or sociology, and don't treat artworks as documentary evidence (records of what happened).</li>
      <li><b>Psychology:</b> the essay must be based on secondary sources only. You can't collect primary data, such as your own experiments, surveys or interviews.</li>
      <li><b>Mathematics:</b> the essay can be theoretical (mathematics beyond the syllabus) or practical (using mathematics to investigate an issue or data). A review of the literature (what has already been written on your topic) is always required.</li>
      <li><b>Every subject:</b> your EE must not repeat any other work you submit for the diploma, such as an internal assessment (IA).</li>
    </ul>

    <h2>Check: is this really your subject?</h2>
    <p>Before you go further, make sure your topic belongs to the subject you're choosing. Ask yourself which concepts, theories and methods from that subject you would use. If you can't name any, your topic may belong to a different subject. Changing subject later costs you time and may involve a fee. Talk to the EE coordinator if you're unsure.</p>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Overview of extended essay pathways", "Generic guidance" and "Subject-specific guidance".</p>
""",
 tool=dict(id="step-1", stepLabel="Step 1 · Choose a subject and a broad topic", title="Take your idea for a walk",
  intro="Brainstorm widely first, then choose. If you completed Start here, use your answers from that page.",
  sections=[
   {"heading":"Three possible broad topics","prompts":[
     {"id":"topics","type":"table","label":"List three broad topics you could research.","columns":["Broad topic","Why I care about it","Which subject(s) could study it","What would that subject ask about the topic?"],"rows":3,"max":6}]},
   {"heading":"Your choice","prompts":[
     {"id":"chosen","type":"text","label":"The broad topic I'll explore first:"},
     {"id":"q1","type":"long","label":"What aspect or issue within this broad topic really interests me?","rows":3},
     {"id":"pathway","type":"choice","label":"Which pathway fits this topic best right now?","options":["Subject-focused (one subject)","Interdisciplinary (two subjects)","Not sure yet"]},
     {"id":"subject","type":"choice","label":"Which subject?","options":ASD_SUBJECTS+["Another subject"],"showIf":{"id":"pathway","equals":"Subject-focused (one subject)"}},
     {"id":"whysf","type":"long","label":"Why does a subject-focused approach suit my topic?","rows":3,"showIf":{"id":"pathway","equals":"Subject-focused (one subject)"}},
     {"id":"sub1","type":"text","label":"First subject:","showIf":{"id":"pathway","equals":"Interdisciplinary (two subjects)"}},
     {"id":"sub2","type":"text","label":"Second subject:","showIf":{"id":"pathway","equals":"Interdisciplinary (two subjects)"}},
     {"id":"framework","type":"choice","label":"Which framework best suits my topic?","options":["Power, equality, justice","Culture, identity, expression","Movement, time, space","Evidence, measurement, innovation","Sustainability, development, change"],"showIf":{"id":"pathway","equals":"Interdisciplinary (two subjects)"}},
     {"id":"whyid","type":"long","label":"Why does my topic need both subjects? What would each one add that the other can't?","rows":3,"showIf":{"id":"pathway","equals":"Interdisciplinary (two subjects)"}},
     {"id":"stretch","type":"long","label":"How can I challenge myself and go beyond what we've covered in class?","rows":3}]},
   {"heading":"Is this really my subject?","prompts":[
     {"id":"concepts","type":"long","label":"Name two or three concepts, theories or methods from my subject that I could use on this topic.","hint":"If you can't name any yet, look through your subject notes or textbook, or ask your subject teacher.","rows":3},
     {"id":"worry","type":"long","label":"What worries me about this topic? (Too broad? Not enough sources? Too close to my IA?)","rows":2}]},
   checklist(["I have one broad topic to explore.",
              "I have chosen a pathway and a subject (or two subjects and a framework), or I know what I need to find out to decide.",
              "I have checked the rules for my subject on this page.",
              "My answers to this thinking tool are in my RRS."])
  ])
))
# ───────────────────────── STEP 2 ─────────────────────────
STEPS.append(dict(
 n=2, crumb="Step 2", title="Choose your citation style: APA or MLA",
 desc="Choose APA or MLA for your extended essay before you collect any sources, and set up SourceBook.",
 lede="Decide now how you'll cite sources, before you collect a single one. Then you'll never have to redo your records.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">From step 3 onward you'll collect between 10 and 25 sources, depending on your subject (step 7 gives the number for your subject). If you record each source in your chosen style as you find it, your works cited list at step 17 will be almost finished. If you switch styles halfway, you'll have to redo every entry.</p>
    <p>The IB doesn't require one particular style. It does require you to acknowledge (give credit to) every source using a standard referencing style, and to use that style consistently throughout the essay. At ASD you'll use APA or MLA.</p>

    <h2>Which style for which subject?</h2>
    <div class="tablewrap"><table class="info">
      <thead><tr><th>Style</th><th>Usually used in</th><th>In-text citation looks like</th></tr></thead>
      <tbody>
        <tr><th>MLA</th><td>Language A, Language B, Visual Arts</td><td>(Orwell 112)</td></tr>
        <tr><th>APA</th><td>Biology, Chemistry, Physics, Business Management, Global Politics, Psychology, Mathematics</td><td>(Smith &amp; Lee, 2021, p. 4)</td></tr>
      </tbody></table></div>
    <p>The table shows the usual choice for each subject. Confirm your style with your supervisor, then use it for the whole essay. For an interdisciplinary essay, choose the style that suits the subject doing most of the work, and agree on it with your supervisor.</p>
    <p>Use the current edition of your style. At the time of writing, that's the MLA Handbook (9th edition) and the APA Publication Manual (7th edition). The Purdue Online Writing Lab (Purdue OWL) has clear guides to both: <a href="https://owl.purdue.edu/owl/research_and_citation/mla_style/mla_formatting_and_style_guide/mla_general_format.html" target="_blank" rel="noopener">MLA guide</a> · <a href="https://owl.purdue.edu/owl/research_and_citation/apa_style/apa_formatting_and_style_guide/general_format.html" target="_blank" rel="noopener">APA guide</a>.</p>

    <h2>Works cited, reference list and bibliography</h2>
    <ul>
      <li>A <b>reference list</b> (APA) includes only the sources you cite in the body of your essay. In MLA, the same list is called <b>works cited</b>.</li>
      <li>A <b>bibliography</b> lists every source you read or used during your research, including the ones you didn't cite.</li>
    </ul>

    <h2>What to record for every source</h2>
    <p>Whatever style you choose, write down these details as soon as you find a source. They're much harder to find again later:</p>
    <ul>
      <li>Author(s) or organisation</li>
      <li>Title of the work (and the journal, book or website it appears in)</li>
      <li>Date of publication</li>
      <li>Publisher</li>
      <li>URL or DOI, and the date you accessed it</li>
      <li>Page numbers for anything you might quote</li>
    </ul>

    <h2>Set up SourceBook</h2>
    <p>You'll save your sources in SourceBook, a Chrome extension. When you find a useful passage on a web page or online PDF, select it, right-click and choose <b>Save to SourceBook</b>. SourceBook keeps the quote with its citation and a link back to where you found it.</p>
    <ol class="do">
      <li>Add the <a href="https://chromewebstore.google.com/detail/papertrail-sourcebook/dkehcgadjoopjgknfcepakemkjalneca" target="_blank" rel="noopener">PaperTrail SourceBook extension</a> to Chrome. Watch the short <a href="https://www.youtube.com/watch?v=yvbWgz_-iiM" target="_blank" rel="noopener">how-to video</a> to see how it works.</li>
      <li>Log in to SourceBook and create a project for your extended essay.</li>
      <li>Set the citation style to the style you have chosen (APA 7 or MLA 9).</li>
      <li>Every time you save a source from step 3 onward, check the citation SourceBook fills in. Automatic citations often miss authors, dates or page numbers. Fix any mistakes straight away.</li>
    </ol>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Writing your extended essay" (reference list and bibliography; citation and referencing) and "The ethical researcher".</p>
""",
 tool=dict(id="step-2", stepLabel="Step 2 · Choose your citation style", title="My citation style",
  sections=[
   {"heading":"Decide","prompts":[
     {"id":"subjectnow","type":"text","label":"My subject (from step 1):","prefill":"__PREFILL_SUBJECT__"},
     {"id":"style","type":"choice","label":"The citation style I will use:","options":["APA","MLA"]},
     {"id":"why","type":"long","label":"Why this style suits my subject:","rows":2},
     {"id":"confirmed","type":"choice","label":"Has my supervisor confirmed this style?","options":["Yes","Not yet: I'll ask at our next meeting"]}]},
   {"heading":"Practise","prompts":[
     {"id":"practice","type":"long","label":"Find any one source on your topic and write its full citation in your chosen style.","hint":"Check it against the Purdue OWL guide for your style before you move on.","rows":3},
     {"id":"intext","type":"text","label":"Now write the in-text citation you would use for that source:"}]},
   checklist(["I have chosen APA or MLA.",
              "I have added the SourceBook extension and set up a SourceBook project for my EE.",
              "I know the difference between a works cited list and a bibliography.",
              "My answers to this thinking tool are in my RRS."])
  ])
))

# ───────────────────────── STEP 3 ─────────────────────────
STEPS.append(dict(
 n=3, crumb="Step 3", title="Open sources: get the background",
 desc="Use encyclopedias, reliable news and organisation websites to learn the background and key terms of your EE topic.",
 lede="Before you read research papers, learn the basics of your topic: the main terms, people, events and debates.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">Scholarly (academic) articles assume you already know the basics. Open sources are free, general and easy to read. They give you the basics quickly, so the harder reading in steps 4 to 6 makes sense.</p>
    <p>Open sources are for <b>orientation</b>: finding your way around your topic. You'll rarely cite open sources much in your final essay. They point you towards the sources you will cite.</p>

    <h2>Your source plan</h2>
    <p>This chart shows how many sources to aim for from now until your annotated bibliography. You collect more now and keep fewer later. Most of your background sources get archived before you annotate in step 9, because they're for learning your topic, not for citing.</p>
""" + source_chart() + """
    <p>Historical sources (step 5) are optional, so they aren't in the chart. If you use them, they count towards your Collect total.</p>

    <h2>Where to look</h2>
    <ul>
      <li><b>Encyclopedias:</b> Encyclopaedia Britannica, subject encyclopedias, the Stanford Encyclopedia of Philosophy for ideas and theories.</li>
      <li><b>Wikipedia:</b> good for an overview. The reference list at the bottom of each Wikipedia article leads you to better sources. Follow those references, but don't cite Wikipedia itself.</li>
      <li><b>Reputable news:</b> BBC, Reuters, The Guardian, The Economist, Al Jazeera English, and newspapers from the country your topic is about.</li>
      <li><b>Organisations:</b> United Nations agencies, the World Health Organization, the World Bank, government statistics offices, museums, professional bodies.</li>
      <li><b>Open-access material:</b> free articles found through Google Scholar, and the free ERIC database for education topics.</li>
    </ul>

    <h2>Judge every source</h2>
    <p>The IB guide points out that you'd judge "a post on Reddit, a sensationalist newspaper article, a blog post by an apparent expert and an article in a reputable academic journal" very differently. For each open source, ask:</p>
    <ul>
      <li><b>Who</b> wrote it, and what makes them qualified?</li>
      <li><b>When</b> was it published? Is it still current?</li>
      <li><b>Why</b> was it written: to inform, persuade or sell?</li>
      <li><b>What evidence</b> does it give? Can you trace that evidence to its source?</li>
    </ul>

    <h2>What to do</h2>
    <ol class="do">
      <li>Read about <span class="srcn" data-src="background">8</span> open sources on your broad topic, or more if you need them. This is the time to read widely. Save each one in SourceBook with its full citation in your chosen style. Put it in a theme called <b>Open / background</b>.</li>
      <li>Make a glossary (a list of terms and their meanings) of the key terms in your topic, in your own words.</li>
      <li>Note the names that keep appearing: people, organisations, places and events.</li>
      <li>Write down the questions that start to form as you read.</li>
    </ol>
    <p class="note">No SourceBook yet? Add the <a href="https://chromewebstore.google.com/detail/papertrail-sourcebook/dkehcgadjoopjgknfcepakemkjalneca" target="_blank" rel="noopener">PaperTrail SourceBook extension</a> to Chrome and watch the short <a href="https://www.youtube.com/watch?v=yvbWgz_-iiM" target="_blank" rel="noopener">how-to video</a>. Step 2 explains how to set up your project.</p>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Researching the extended essay" (preliminary investigation) and "Writing your extended essay" (citation and referencing).</p>
""",
 script=GROUP_SCRIPT,
 tool=dict(id="step-3", stepLabel="Step 3 · Open sources", title="What did the open sources tell me?",
  sections=[
   {"heading":"Key terms","prompts":[
     {"id":"terms","type":"table","label":"My glossary","columns":["Key term","What it means, in my own words","Where I found it"],"rows":5,"max":20}]},
   {"heading":"Who and what keeps appearing","prompts":[
     {"id":"names","type":"long","label":"People, organisations, places and events that come up again and again:","rows":3},
     {"id":"surprise","type":"long","label":"Three things that surprised me:","rows":3}]},
   {"heading":"Judging my sources","prompts":[
     {"id":"best","type":"long","label":"Which open source was most trustworthy, and why? Use who, when, why and what evidence.","rows":3},
     {"id":"worst","type":"long","label":"Which source did I decide not to trust, and why?","rows":2}]},
   {"heading":"Questions forming","prompts":[
     {"id":"questions","type":"long","label":"Questions I now have about my topic. Start them with how, why or to what extent.","rows":4}]},
   checklist(["I have saved my open sources in SourceBook, in the Open / background theme (see the source chart).",
              "Each source has a full citation in my chosen style.",
              "I have a glossary of key terms.",
              "My answers to this thinking tool are in my RRS."])
  ])
))

# ───────────────────────── STEP 4 ─────────────────────────
STEPS.append(dict(
 n=4, crumb="Step 4", title="Current sources: what is being said now",
 desc="Find recent research, reports and data on your EE topic and map the current debate.",
 lede="Find out what researchers, journalists and organisations are saying about your topic right now, and where they disagree.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">Your essay joins a conversation that is already happening. Before you can add anything to that conversation, you need to know who is speaking now, what they agree on, and where they disagree.</p>
    <p>"Current" usually means about the last five years, but this depends on the subject. A fast-moving science topic may need sources from the last two years. A literary topic may still be shaped by criticism from twenty years ago.</p>

    <h2>Where to look</h2>
    <ul>
      <li><b>Google Scholar:</b> search your key terms from step 3. Then use <b>Since</b> in the left-hand menu to show only recent years. Click <b>Cited by</b> under a useful article to find newer work that builds on that article.</li>
      <li><b>School library databases:</b> Gale In Context (Global Issues and Opposing Viewpoints), EBSCOhost and Britannica School. The links are on the <a href="https://sites.google.com/isg.edu.sa/isg-hub/asd-home/library-resources" target="_blank" rel="noopener">ISG Hub library page</a>. The passwords are in the librarian's <a href="https://docs.google.com/document/d/1qMwmeb3joQhAP74R9oA5dcx_HeJO7Hua8b6inY1k7TQ/edit" target="_blank" rel="noopener">ASD Databases Access Information</a> doc (open it with your school account). Use each database's Cite button, and save its permanent link, not the address in your browser bar.</li>
      <li><b>Reports and data:</b> recent reports from organisations such as the World Bank, OECD, United Nations agencies and government departments, and their data portals.</li>
      <li><b>Quality journalism:</b> recent long articles and analysis. These articles often name the researchers involved, so look up those researchers' work.</li>
    </ul>

    <h2>Reading a research article quickly</h2>
    <ol class="do">
      <li>Read the abstract (the short summary at the start). Does the article actually relate to your topic?</li>
      <li>Read the last paragraph of the introduction, which usually states the aim. Then read the conclusion.</li>
      <li>Only then read the method and results, if the article is worth it.</li>
      <li>Look at the reference list for sources you haven't found yet.</li>
    </ol>

    <h2>What to do</h2>
    <ol class="do">
      <li>Find current sources. Aim for <span class="srcn" data-src="current">the number in the source chart (step 3)</span>. Save each in SourceBook with its citation, in a theme called <b>Current</b>.</li>
      <li>For each source, note the position it takes or the finding it reports.</li>
      <li>Map the debate: who agrees with whom, and where do they disagree?</li>
    </ol>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Researching the extended essay" (preliminary investigation: "What has already been written about this topic? Is there a range of views or perspectives?").</p>
""",
 script=GROUP_SCRIPT,
 tool=dict(id="step-4", stepLabel="Step 4 · Current sources", title="Mapping the current debate",
  sections=[
   {"heading":"Positions","prompts":[
     {"id":"positions","type":"table","label":"Current sources and the positions they take","columns":["Source (author, year)","Its main claim or finding","Evidence it uses"],"rows":5,"max":15}]},
   {"heading":"The debate","prompts":[
     {"id":"agree","type":"long","label":"What do most current sources agree on?","rows":3},
     {"id":"disagree","type":"long","label":"Where do they disagree? Name the sources on each side.","rows":3},
     {"id":"new","type":"long","label":"What's new? Look for something that has only been studied or reported recently.","rows":3}]},
   {"heading":"Questions forming","prompts":[
     {"id":"questions","type":"long","label":"Which questions are still unanswered, or argued about, in the current sources?","rows":3}]},
   checklist(["I have saved my current sources in SourceBook, in the Current theme (see the source chart in step 3).",
              "I have used Google Scholar's Since filter and Cited by links.",
              "I can name at least one disagreement in my topic.",
              "My answers to this thinking tool are in my RRS."])
  ])
))

# ───────────────────────── STEP 5 ─────────────────────────
STEPS.append(dict(
 n=5, crumb="Step 5", title="Historical sources: only if you need them",
 desc="Optional: trace the history of thinking on your EE topic, if your topic only makes sense with its history.",
 lede="This step is optional. Use it if your topic only makes sense once you know its history: the foundational (early and important) work, the old debates, and what changed people's minds.",
 body="""
    <p class="note"><b>Do you need this step?</b> Often yes for Global Politics and Business Management (where a theory came from), Language A and Language B (how a text was received) and Visual Arts (the movements behind a work). Often no for Biology, Chemistry, Physics, Psychology and Mathematics: the foundational work usually turns up in your current and method sources anyway. If you don't need it, go straight to step 6.</p>
    <h2>Why this step matters</h2>
    <p class="why">Current research builds on older work. If you know the history of your topic, you can see why today's researchers ask the questions they ask. You can also spot assumptions that nobody has tested for a while.</p>

    <h2>What "historical" means in your subject</h2>
    <ul>
      <li><b>Sciences and Mathematics:</b> the classic experiments, theorems and models your topic rests on, and who first proposed them.</li>
      <li><b>Business Management and Global Politics:</b> the theories you will apply (where they came from, and what they were responding to), and earlier events or cases like yours.</li>
      <li><b>Psychology:</b> the theories behind your topic (who proposed them, and what they were responding to), and the earlier studies that tested those theories.</li>
      <li><b>Language A and Language B:</b> how the text was received when it was published, how critics' readings have changed since, and the context the text was written in.</li>
      <li><b>Visual Arts:</b> the movements, influences and earlier artists behind the work you are studying, and how the work has been interpreted over time.</li>
    </ul>

    <h2>How to find foundational work</h2>
    <ul>
      <li>Notice which older sources are cited again and again in the current sources from step 4. Those are usually the foundational works.</li>
      <li>On Google Scholar, a very high <b>Cited by</b> number on an older article often means the article shaped the field.</li>
      <li>Look for review articles or textbook chapters that summarise how thinking on your topic has developed.</li>
    </ul>

    <h2>What to do</h2>
    <ol class="do">
      <li>Find a few historical sources (3 to 5 is plenty). Save each in SourceBook with its citation, in a theme called <b>Historical</b>. They count towards your Collect total in step 7.</li>
      <li>Build a short timeline of how ideas about your topic changed.</li>
      <li>Note one older idea that current sources now challenge.</li>
    </ol>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Writing your extended essay" (citation and referencing: "They demonstrate whether you know who the most reputable authors are for the topic").</p>
""",
 tool=dict(id="step-5", stepLabel="Step 5 · Historical sources", title="How thinking on my topic has changed",
  sections=[
   {"heading":"Timeline","prompts":[
     {"id":"timeline","type":"table","label":"Key moments in the history of my topic","columns":["Year","Work, idea or event","Why it mattered"],"rows":5,"max":15}]},
   {"heading":"Then and now","prompts":[
     {"id":"then","type":"long","label":"What did people believe about my topic 50 years ago (or when the text or artwork was made)?","rows":3},
     {"id":"changed","type":"long","label":"What changed their minds? New evidence, new methods, new events or new perspectives?","rows":3},
     {"id":"cited","type":"long","label":"Which older authors or works keep being cited by current sources?","rows":2},
     {"id":"challenge","type":"long","label":"One older idea that current sources now challenge:","rows":2}]},
   checklist(["I have saved a few historical sources in SourceBook, in the Historical theme.",
              "I have a timeline of how ideas about my topic developed.",
              "My answers to this thinking tool are in my RRS."])
  ])
))

# ───────────────────────── STEP 6 ─────────────────────────
METHODS_ROWS = [
 ("Language A","Close analysis of your primary text(s): language, structure, literary devices and their effects.","The novels, poems, plays, films (screenplay) or other texts you analyse.","Literary criticism, studies of the author or genre, journal articles, literary theory. A review of existing criticism is required.","A critical lens or approach (for example, feminist or postcolonial criticism), or critics who analyse texts like yours. Your method can stay implied in the essay."),
 ("Language B","Analysis of texts originally written or spoken in the target language. You can study them as literature, as examples of language use, or as cultural artefacts.","Texts or cultural artefacts originally in the target language.","Academic writing about the texts, the language or the culture. A good range of secondary sources is essential.","Work that shows how to analyse your kind of text: literary, linguistic or cultural."),
 ("Visual Arts","Formal analysis of artworks combined with contextual analysis (historical, social, cultural). Mostly qualitative (based on words and interpretation rather than numbers).","Artworks, artists' statements, letters, diaries, interviews.","Art history and criticism, exhibition catalogues, scholarly articles.","Writing on how to analyse art (formal and contextual analysis), artist interviews, exhibition catalogues."),
 ("Biology, Chemistry, Physics","An experiment with controlled variables and a standardized method. Or analysis of secondary data that used similar standardized methods and controls.","Data you collect in the lab or field.","Peer-reviewed publications and databases. ASD expects science EEs to be built on primary (experimental) data. The IB allows science essays based on secondary data, but workshop guidance says these essays rarely reach the top bands.","Published experiments or lab protocols close to the one you plan to run."),
 ("Business Management","A case study of a real organisation, analysed with business tools and concepts.","Interviews and surveys (for example with managers, staff or customers), company documents.","Academic articles, company reports, industry analysis, quality journalism.","The business tool you'll apply (for example, SWOT or Porter's five forces), and where your company data will come from."),
 ("Global Politics","A literature review (a summary of what has been written) on the main political concepts, then analysis of one or more cases.","Speeches, policies, treaties, official documents; your own data where appropriate.","Academic writing on the concepts and cases. Primary data can add to this academic writing.","The theory or concept you'll use as a lens, and where your case data will come from."),
 ("Psychology","A review of literature: an analysis of peer-reviewed research. You operationalise your main idea (give the idea a measurable set of criteria), then weigh studies that support and challenge your argument.","None. Collecting primary data isn't allowed in a Psychology EE.","Peer-reviewed research: studies published in academic journals, linked to psychological theory.","Studies whose methods you'll evaluate, plus review articles or meta-analyses (studies that combine the results of many studies)."),
 ("Mathematics","Theoretical: exploring mathematics beyond the syllabus. Practical: using mathematics to model or analyse an issue or a data set.","Data you collect or obtain (for practical essays).","Mathematical texts and articles. A review of the literature is required.","The textbook chapter or paper that explains the technique you'll use."),
 ("Interdisciplinary","Methods from both of your subjects, chosen so you can combine them.","Whatever counts as primary in each of your two subjects.","Secondary research in both subjects.","At least one method source from each of your two subjects."),
]
rows_html = "\n".join(
  '        <tr data-subject="%s"><th>%s</th><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (html.escape(s), html.escape(s), html.escape(a), html.escape(b), html.escape(c), html.escape(m))
  for s,a,b,c,m in METHODS_ROWS)

STEPS.append(dict(
 n=6, crumb="Step 6", title="Research methods in your subject",
 desc="How researchers in your EE subject answer questions: methods, primary and secondary sources, and examples.",
 lede="Every subject has its own ways of answering questions. Learn the methods your subject trusts before you write your question.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">Criterion A asks whether your research methods give your essay an effective framework. The research question you write in step 10 has to be one that your subject's methods can actually answer.</p>
    <p>Every extended essay must include secondary research: a review of the literature (what other people have already written about your topic). Most subjects also expect primary research (evidence you collect or analyse first-hand). What counts as primary and secondary is different in each subject.</p>

    <h2>Methods by subject</h2>
    <p id="mine-note" class="small muted" hidden></p>
    <div class="tablewrap"><table class="info" id="methods">
      <thead><tr><th>Subject</th><th>Typical approach</th><th>Primary sources</th><th>Secondary sources</th><th>Method sources to look for</th></tr></thead>
      <tbody>
""" + rows_html + """
      </tbody></table></div>
    <p>Psychology is the exception: a Psychology EE must use secondary sources only. Collecting primary data isn't allowed.</p>
    <p>For more on your subject, read your <a href="../../subjects/">subject guide</a>. It includes example research questions from the IB guide and the mistakes to avoid.</p>

    <h2>See methods in action</h2>
    <p>The best way to understand methods in your subject is to see how real essays used those methods. Open two sample essays in your subject. Read the introduction (where the student explains the method) and the examiner's comments on Criterion A.</p>
    <p><a class="btn" id="samples-link" href="../../samples/">Open sample essays</a></p>

    <h2>What to do</h2>
    <ol class="do">
      <li>Read the row for your subject in the table above.</li>
      <li>Read two sample essays in your subject: how did each student answer their question, and what did the examiner say about the method?</li>
      <li>Find method sources: sources that show how your question could be answered in your subject. The last column of the table says what to look for. Aim for <span class="srcn" data-src="methods">the number in the source chart (step 3)</span>. Save them in SourceBook in a theme called <b>Methods</b>.</li>
    </ol>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Generic guidance" (primary and secondary sources) and "Subject-specific guidance" for each subject.</p>
""",
 script=GROUP_SCRIPT + """
/* highlight the subject chosen in step 1 */
(function(){
  var path = EETools.read("step-1","pathway") || "";
  var s = path==="Interdisciplinary (two subjects)" ? "Interdisciplinary (two subjects)" : (path==="Subject-focused (one subject)" ? (EETools.read("step-1","subject")||"") : "");
  if(!s) return;
  var map = {"Biology":"Biology, Chemistry, Physics","Chemistry":"Biology, Chemistry, Physics","Physics":"Biology, Chemistry, Physics","Interdisciplinary (two subjects)":"Interdisciplinary"};
  var key = map[s] || s;
  var row = document.querySelector('#methods tr[data-subject="'+key+'"]');
  if(row){ row.classList.add("mine");
    var n = document.getElementById("mine-note"); n.hidden=false; n.textContent = "Your subject from step 1 is highlighted.";
  }
  var link = document.getElementById("samples-link");
  if(link && s && s!=="Another subject"){
    var subj = s==="Interdisciplinary (two subjects)" ? "Interdisciplinary" : s;
    link.href = "../../samples/?subject="+encodeURIComponent(subj);
    link.textContent = "Open sample essays in "+subj;
  }
})();""",
 tool=dict(id="step-6", stepLabel="Step 6 · Research methods in your subject", title="Methods I could use",
  sections=[
   {"heading":"My subject","prompts":[
     {"id":"subject","type":"text","label":"My subject (from step 1):","prefill":"__PREFILL_SUBJECT__"},
     {"id":"primary","type":"long","label":"In my subject, what counts as a primary source for my topic?","hint":"Psychology students: write \"none\". A Psychology EE uses secondary sources only.","rows":2},
     {"id":"secondary","type":"long","label":"What counts as a secondary source?","rows":2}]},
   {"heading":"Learning from sample essays","prompts":[
     {"id":"samples","type":"table","label":"Two sample essays in my subject","columns":["Sample (subject and letter)","How the student answered the question (method)","What the examiner said about it"],"rows":2,"max":4}]},
   {"heading":"Methods for my topic","prompts":[
     {"id":"methods","type":"long","label":"Two or three methods I could use on my topic, and what each would show me:","rows":4},
     {"id":"practical","type":"long","label":"What would each method need? Think about equipment, access to people, texts, data and time. Is each method realistic at school?","rows":3}]},
   checklist(["I have read the methods row for my subject.",
              "I have read two sample essays in my subject.",
              "I have saved my method sources in SourceBook, in the Methods theme (see the source chart in step 3).",
              "My answers to this thinking tool are in my RRS."])
  ])
))

# ───────────────────────── STEP 7 ─────────────────────────
STEPS.append(dict(
 n=7, crumb="Step 7", title="Collect your sources in SourceBook",
 desc="Collect and sort your EE sources in SourceBook, reach the target for your subject, then look for the patterns that will shape your question.",
 lede="Bring your reading together: enough sources for your subject, organised so you can see what your topic is really about.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">A wide collection of sources shows you the shape of your topic: the themes that keep coming back, the arguments that matter, and the gaps. You'll probably collect more sources than you cite. That's normal. In step 9 you'll choose the most useful sources and annotate them (write a short note that sums up and judges each one).</p>

    <h2>How many sources?</h2>
    <p>The IB doesn't set a number of sources. Different subjects need very different amounts of reading, so the targets below depend on your subject. This is the same source chart as in step 3.</p>
""" + source_chart() + """
    <p>The <b>Keep and annotate</b> numbers come from an analysis of strong EEs in each subject group: the bibliographies of the IB's sample essays that earned a B or higher. You collect more than that now, mostly background reading. Before you annotate in step 9, you'll archive the sources you won't use.</p>
    <ul>
      <li><b>Language A and Language B:</b> your novel, play, poems, films or songs are your primary sources. Reading your primary texts closely, more than once, is the biggest part of your research. That's why you need fewer other sources. Record your primary texts in SourceBook too. They count towards your total.</li>
      <li><b>Visual Arts:</b> the artworks you analyse are your primary sources, and they count towards your total.</li>
      <li><b>More is not better.</b> In the sample essays, the number of sources did not predict the mark. A Physics essay with 30 sources scored 11 out of 30. A Language B essay with about 15 sources scored 23. What matters is how well you use each source.</li>
    </ul>
"""+"""

    <h2>Organise your themes in SourceBook</h2>
    <p>You already have themes from steps 3 to 6: Open / background, Current and Methods, plus Historical if you used step 5. Keep them, and add a new theme for each pattern that appears. Language A, Language B and Visual Arts students: add a fifth theme for the works you'll analyse, called "Primary texts" or "Artworks".</p>
    <div class="kv">
      <div class="panel"><h3>Open / background</h3><p>From step 3. Background and key terms.</p></div>
      <div class="panel"><h3>Current</h3><p>From step 4. Recent research and debate.</p></div>
      <div class="panel"><h3>Historical</h3><p>From step 5, if you used it. Foundational work.</p></div>
      <div class="panel"><h3>Methods</h3><p>From step 6. How your question could be answered.</p></div>
    </div>
    <p>For every source, check that SourceBook has a full citation in your chosen style. Add a one-line note on why the source matters.</p>

    <h2>Check your collection</h2>
    <ul>
      <li><b>Balance:</b> your Current and Methods sources together should outnumber your background sources. Background sources are for learning; most get archived later.</li>
      <li><b>Quality:</b> a good share of your sources should be scholarly: peer-reviewed articles (checked by other experts before publication), academic books, or data from reputable organisations.</li>
      <li><b>Perspectives:</b> do your sources disagree with each other anywhere? If every source says the same thing, look for the other side.</li>
      <li><b>Records:</b> every source has a complete citation in your chosen style.</li>
    </ul>

    <h2>Then step back</h2>
    <p>Read your one-line notes from top to bottom. Which themes keep coming up? Which sources do you keep going back to? Where do you feel most curious? Your answers point to the narrower topic you'll choose in step 8.</p>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Researching the extended essay" (preliminary investigation and changing direction).</p>
""",
 script=GROUP_SCRIPT,
 tool=dict(id="step-7", stepLabel="Step 7 · Collect your sources", title="What my sources are telling me",
  sections=[
   {"heading":"Count","note":"Enter how many sources you have in each SourceBook theme.","prompts":[
     {"id":"n_open","type":"number","label":"Open / background","min":0,"max":99},
     {"id":"n_current","type":"number","label":"Current","min":0,"max":99},
     {"id":"n_hist","type":"number","label":"Historical","min":0,"max":99},
     {"id":"n_methods","type":"number","label":"Methods","min":0,"max":99},
     {"id":"n_primary","type":"number","label":"Primary texts or artworks (Language A, Language B, Visual Arts)","min":0,"max":99},
     {"id":"total","type":"total","label":"Total sources:","of":["n_open","n_current","n_hist","n_methods","n_primary"],"target":"__TARGET_COLLECT__","warnShare":0.6}]},
   {"heading":"Patterns","prompts":[
     {"id":"themes","type":"long","label":"Themes that keep coming up across my sources:","rows":3},
     {"id":"top5","type":"table","label":"The five sources I keep going back to","columns":["Source (author, year)","Why I keep going back to it"],"rows":5,"max":5},
     {"id":"missing","type":"long","label":"What's missing from my collection? A perspective, a type of source, a time period, a place?","rows":3}]},
   {"heading":"What my topic is really about","prompts":[
     {"id":"topicnow","type":"text","label":"My broad topic at step 1 was:","prefill":"__PREFILL_TOPIC__"},
     {"id":"really","type":"long","label":"In one or two sentences: what is my topic really about now?","rows":3}]},
   checklist(["I have reached the source target for my subject in SourceBook (see the table above).",
              "Every source has a full citation in my chosen style and a one-line note.",
              "My Current and Methods sources together outnumber my background sources.",
              "My answers to this thinking tool are in my RRS."])
  ])
))

# ───────────────────────── STEP 8 ─────────────────────────
STEPS.append(dict(
 n=8, crumb="Step 8", title="Narrow your topic and write a broad question",
 desc="Narrow your EE topic from broad to focused, then brainstorm and test questions to find a broad working question.",
 lede="Turn what you learned from your sources into a focused topic, then into a broad question you can test.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">A broad topic leads to a descriptive essay. A descriptive essay informs the reader but never argues anything. The IB guide warns that staying "too broad and general almost inevitably leads to descriptive, superficial writing". Narrowing your topic is how you get to analysis.</p>
    <p>You aren't writing your final research question yet. That comes in step 10. In this step you narrow your topic and write a <b>broad question</b>: a working question that guides which sources you annotate in step 9.</p>

    <h2>The topic funnel</h2>
    <p>Narrow one level at a time. Each level should be a part of the level above it.</p>
    <div class="tablewrap"><table class="info">
      <thead><tr><th>Level</th><th>Example (Economics)</th><th>Example (Language A)</th></tr></thead>
      <tbody>
        <tr><th>Broad topic</th><td>Government intervention in markets</td><td>Dystopian fiction</td></tr>
        <tr><th>Narrower aspect</th><td>Price controls</td><td>How setting creates fear in dystopian novels</td></tr>
        <tr><th>A specific case, text, place or time</th><td>Minimum unit pricing of alcohol in Scotland since 2018</td><td>Setting in an Orwell novel</td></tr>
        <tr><th>Focused topic</th><td>Whether minimum unit pricing reduced alcohol consumption in Scotland</td><td>How Orwell uses setting to show the dangers of a totalitarian society</td></tr>
      </tbody></table></div>
    <p class="small muted">Both examples are based on sample essays in the <a href="../../samples/">sample library</a> (Economics Sample B and Language A Sample B).</p>

    <h2>Check your focused topic</h2>
    <p>The IB guide suggests a preliminary investigation (a first look at what's available) of your focused topic. You've already done most of this investigation in steps 3 to 7. Ask yourself:</p>
    <ul>
      <li>What has already been written about this topic?</li>
      <li>Is it easy to find sources of information?</li>
      <li>Is there a range of different resources available?</li>
      <li>Is there a range of views or perspectives on the topic?</li>
      <li>What interesting questions have started to emerge from my reading?</li>
    </ul>

    <h2>Brainstorm, then evaluate</h2>
    <ol class="do">
      <li>Write at least five open-ended questions (questions with more than one possible answer) about your focused topic. The IB guide recommends starting them with "how", "why" or "to what extent".</li>
      <li>Check each question against three tests from the IB guide. Is it <b>clear</b>? Is it <b>focused</b>? Is it <b>arguable</b> (could reasonable people answer it differently)?</li>
      <li>Choose the strongest question as your broad question. Your broad question is allowed to change, and it probably will.</li>
    </ol>
    <div class="note"><p style="margin:0"><b>Changing direction is normal.</b> The IB guide says a change of topic or question "is completely acceptable and will be supported by your supervisor". Sometimes you only need to change a few words.</p></div>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Generic guidance" (choosing a topic) and "Researching the extended essay" (four steps to developing a research question; changing direction).</p>
""",
 tool=dict(id="step-8", stepLabel="Step 8 · Narrow your topic", title="From broad topic to broad question",
  sections=[
   {"heading":"My funnel","prompts":[
     {"id":"broad","type":"text","label":"Broad topic:","prefill":"__PREFILL_TOPIC__"},
     {"id":"aspect","type":"text","label":"Narrower aspect:"},
     {"id":"specific","type":"text","label":"A specific case, text, place or time:"},
     {"id":"focused","type":"long","label":"My focused topic, in one sentence:","rows":2},
     {"id":"why","type":"long","label":"Which of my sources led me to this focused topic, and why?","rows":3}]},
   {"heading":"Preliminary investigation","prompts":[
     {"id":"range","type":"long","label":"Is there enough to read on this focused topic, from a range of views? What makes me think so?","rows":3}]},
   {"heading":"Emerging questions","prompts":[
     {"id":"qs","type":"table","label":"Brainstorm at least five questions, then test each one.","hint":"Clear: would a stranger understand it? Focused: is it narrow enough for 4,000 words? Arguable: could reasonable people answer it differently?","columns":["Question (how / why / to what extent)","Clear?","Focused?","Arguable?"],"rows":5,"max":10}]},
   {"heading":"My broad question","prompts":[
     {"id":"bq","type":"long","label":"The broad question I will work with for now:","rows":2},
     {"id":"bqwhy","type":"long","label":"Why this question is stronger than the others:","rows":3}]},
   checklist(["I have a focused topic in one sentence.",
              "I have tested at least five questions for clear, focused and arguable.",
              "I have chosen a broad question to guide step 9.",
              "My answers to this thinking tool are in my RRS."])
  ])
))

# ───────────────────────── STEP 9 ─────────────────────────
STEPS.append(dict(
 n=9, crumb="Step 9", title="Annotated bibliography",
 desc="Choose your most useful sources, annotate them in APA or MLA, cover different perspectives, and find the gap in the research.",
 lede="Choose the sources that matter most for your broad question, annotate each one, and find what's missing: the gap your essay can fill.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">An annotated bibliography is a list of sources with a short paragraph about each one. Writing one makes you understand each source well enough to explain and judge it in your own words. Putting your best sources side by side also shows you where the research runs out. That's where your own question belongs.</p>
    <p>The IB's support material says your research question "should be sufficiently original that you are making a genuine contribution to knowledge in that field". It also says gaps in what secondary research can tell you are "often a cue that primary research is needed".</p>

    <h2>First, narrow your collection</h2>
    <p>In SourceBook, archive your background sources and any source you're unlikely to use. <b>Archive them. Don't delete them.</b> Archived sources keep a record of your research, which your supervisor may ask about in your reflection sessions, and they're still there if you need them later.</p>

    <h2>Choose the sources to annotate</h2>
    <p>The number of sources to annotate is in the <b>Keep and annotate</b> column. These numbers come from the same analysis of strong EEs as in step 7:</p>
""" + source_chart() + """
    <p>Language A, Language B and Visual Arts students: annotate <b>secondary</b> sources: criticism, context, theory, interviews. Your primary texts or artworks are what you analyse in the essay itself.</p>
    <p>Go back to SourceBook. Choose the sources that help most with your broad question from step 8. Look for:</p>
    <ul>
      <li><b>Relevance:</b> the source speaks directly to your broad question, not just your broad topic.</li>
      <li><b>Quality:</b> mostly scholarly sources: peer-reviewed articles, academic books, reputable data.</li>
      <li><b>Different perspectives:</b> sources that disagree, and sources from different places, time periods, schools of thought or methods.</li>
      <li><b>Method:</b> at least one method source (from step 6) that shows how you might answer your question.</li>
    </ul>
    <p>Write the annotation for each source you choose in SourceBook's <b>annotated bibliography</b>.</p>

    <h2>What an annotation contains</h2>
    <p>Each entry starts with the full citation in your chosen style (APA or MLA). Then write a paragraph of about 100 to 150 words, in your own words, that covers:</p>
    <ol class="do">
      <li><b>Summary:</b> what the source argues or finds, and how (its method or evidence).</li>
      <li><b>Evaluation:</b> how reliable the source is. Who wrote it, for whom, with what evidence, and what are its limitations?</li>
      <li><b>Connection:</b> how the source relates to your broad question and to your other sources. Does it agree, disagree, or add something new?</li>
    </ol>
    <p>The Purdue OWL has examples of annotated bibliographies in both styles: <a href="https://owl.purdue.edu/owl/general_writing/common_writing_assignments/annotated_bibliographies/annotated_bibliography_samples.html" target="_blank" rel="noopener">annotated bibliography samples</a>.</p>

    <h2>Find the gap</h2>
    <p>Put your annotated sources into a matrix (a table): one row per source, with columns for its position, its method and its main finding. Then read down each column and ask what's missing. A gap might be:</p>
    <ul>
      <li>a <b>place</b> nobody has studied, including your own city or region. "Local" simply means a specific place. Local data can still say something that matters internationally;</li>
      <li>a <b>group</b> of people who haven't been studied in this way;</li>
      <li>a <b>time period</b> that hasn't been examined in this way;</li>
      <li>a <b>text or artwork</b> that hasn't been examined in this way;</li>
      <li>a <b>method</b> that hasn't been applied to this question;</li>
      <li>a <b>disagreement</b> between sources that nobody has tested directly;</li>
      <li>a <b>combination</b> of two things that have only been studied separately.</li>
    </ul>
    <p>Your gap doesn't need to be dramatic. A focused, well-chosen gap that you can actually investigate in 4,000 words is exactly right.</p>
    <p class="note"><b>Literature essays</b> (Language A, and Language B essays on literature) don't need a gap. Find your <b>angle</b> instead: what critics haven't said about your text.</p>
    <p class="src-note">Sources: IB <i>Extended essay support material</i> (2025), "Researching your extended essay" (secondary and primary research); IB <i>Extended essay guide</i> (first assessment 2027), "Writing your extended essay" (citation and referencing).</p>
""",
 script=GROUP_SCRIPT,
 tool=dict(id="step-9", stepLabel="Step 9 · Annotated bibliography", title="Perspectives and the gap",
  intro="Write your full annotations in your RRS or in SourceBook's annotated bibliography. Use this tool to sort your annotated sources and find the gap.",
  sections=[
   {"heading":"My broad question","prompts":[
     {"id":"bq","type":"long","label":"My broad question (from step 8):","rows":2,"prefill":"__PREFILL_BQ__"}]},
   {"heading":"The matrix","prompts":[
     {"id":"matrix","type":"table","label":"Sort your annotated sources","hint":"Short notes are enough here. The full annotation goes in your annotated bibliography.","columns":["Source (author, year)","Position it takes","Method or evidence","Main finding"],"rows":6,"max":20}]},
   {"heading":"Perspectives","prompts":[
     {"id":"sides","type":"long","label":"What are the main positions on my broad question? Which sources take each position?","rows":3},
     {"id":"fewest","type":"long","label":"Which position, place, method or time period has the fewest sources? Is it a gap I could fill, or a dead end?","rows":3}]},
   {"heading":"The gap","prompts":[
     {"id":"gaptype","type":"multi","label":"What kind of gap have I found?","options":["A place","A group of people","A time period","A text or artwork","A method","An untested disagreement","A combination studied only separately","Not sure yet"]},
     {"id":"gap","type":"long","label":"In one or two sentences: what's missing from the research, and how could my essay help fill that gap?","hint":"Literature essays: write your angle instead (what critics haven't said about your text).","rows":3},
     {"id":"primary","type":"long","label":"Will filling this gap need primary research? If so, what kind?","hint":"Psychology students: the answer must be no. If your gap needs new data, change your gap.","rows":2}]},
   checklist(["I have annotated at least the number of sources for my subject (see the table above) in my RRS or in SourceBook's annotated bibliography.",
              "Each source has a full citation in my chosen style and an annotation (summary, evaluation, connection).",
              "My annotated sources include different perspectives.",
              "I can state the gap my essay could fill (literature essays: my angle).",
              "My answers to this thinking tool are in my RRS."])
  ])
))

# ───────────────────────── STEP 10 ─────────────────────────
STEP10_PAIRS = [
 ("Design Technology","Sample A (criterion A: 2/6)","Can compostable materials be a sustainable solution to how the fields of mass manufactured EPS food packaging contributed to the world’s environmental causes?","“clear but only partially focused in relation to the scope of the essay”",
  "Sample C (criterion A: 5/6)","With reference to structural integrity and environmental consideration, what would be the most suitable cement alternatives for the construction of stabilized rammed earth structures?","“fully relevant to the topic, easy to understand and thoroughly focused within a clearly defined scope”"),
 ("Physics and ESS","Physics Sample D (criterion A: 2/6)","How do different types of Stirling engines contribute to energy generated and efficiency?","“relevant to the topic but only partially focused”; overall, “A descriptive work without a clear focus”",
  "ESS Sample C (criterion A: 6/6)","How far is the enhanced infiltration of UVA radiation (315-400nm) due to ozone depletion less detrimental than UVB (280-315nm) for the germination and growth of Gerbera (Gerbera L.) and Chamomile (Matricaria chamomilla) flowering plants?","“relevant and focused”; the method “includes justifications for the selection of variables”"),
]
pairs_html = "\n".join("""      <div class="tablewrap"><table class="info">
        <thead><tr><th colspan="2">%s</th></tr></thead>
        <tbody>
          <tr><th>%s</th><td><i>%s</i><br><span class="small muted">Examiner: %s</span></td></tr>
          <tr><th>%s</th><td><i>%s</i><br><span class="small muted">Examiner: %s</span></td></tr>
        </tbody></table></div>""" % tuple(html.escape(x) for x in p) for p in STEP10_PAIRS)

STEPS.append(dict(
 n=10, crumb="Step 10", title="Your research question and the parts of a paper",
 desc="Write a focused EE research question, learn from examiner comments on real questions, learn the structure of a paper in your subject, and prepare for the first reflection session.",
 lede="Turn your broad question into a research question. Learn how essays in your subject are built, and get ready for your first reflection session.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">Your research question is the centre of Criterion A, and every other criterion depends on your research question too. The IB guide says your research question should keep you "within the scope of the 4,000 words" and help you "avoid producing an unfocused, mostly descriptive piece of writing".</p>

    <h2>What the IB asks of a research question</h2>
    <p>Your research question must be written as a <b>question</b>. A hypothesis (a prediction) or a statement of what you plan to do won't count. Your research question should:</p>
    <ul>
      <li>be clearly stated and focused;</li>
      <li>be open to change if your research takes you in a different direction, or if there aren't enough resources;</li>
      <li>lead you to examine the topic critically, using the knowledge, concepts, theories, perspectives or methods of your subject(s);</li>
      <li>encourage analysis, evaluation and synthesis (bringing ideas together), rather than description, unsupported generalizations and value judgements.</li>
    </ul>
    <p>Subject reminders: in the sciences, the variables in your research question must be defined, justified and measurable. In an interdisciplinary essay, your research question must reflect both subjects and the reason for combining them.</p>

    <h2>What examiners said about real questions</h2>
    <p>These research questions come from the sample essays, word for word, with the examiner's comment on each.</p>
""" + pairs_html + """
    <p>Two more examiner comments worth knowing:</p>
    <ul>
      <li>Chemistry Sample A (criterion A: 5/6): the question was "clear and focused but stated as a yes/no answer type question". A yes/no question limits your argument.</li>
      <li>IB Economics example 1 (criterion A: 3/6): a "to what extent" question didn't work because "it is not possible to measure the extent" of what it asked about. Only use "to what extent" when the extent can actually be judged.</li>
    </ul>
    <p>Once you have your research question, use exactly the same wording on your title page, in your introduction and in your conclusion.</p>

    <h2>The parts of a paper</h2>
    <p>Every extended essay must include these parts:</p>
    <ol>
      <li>Title page</li>
      <li>Contents page</li>
      <li>Introduction</li>
      <li>Body of the essay</li>
      <li>Conclusion</li>
      <li>Reference list or bibliography</li>
    </ol>
    <p>Each subject also has its own structural conventions (the usual way essays in that subject are organised):</p>
    <div class="tablewrap"><table class="info" id="conventions">
      <thead><tr><th>Subject</th><th>Structural conventions</th></tr></thead>
      <tbody>
        <tr data-subject="Language A"><th>Language A</th><td>An introduction that explains the topic and focus, and names the texts. Body paragraphs that build an argument, supported by evidence from primary and secondary sources. A conclusion that answers the question using your close readings. Sections and headings are allowed, but they must not break the essay into disconnected pieces.</td></tr>
        <tr data-subject="Language B"><th>Language B</th><td>Images usually aren't useful in the body unless you're analysing an advertisement or artwork. If you analyse poetry or song lyrics, quote the important extracts in the body. The full text can go in an appendix, but examiners don't have to read appendices.</td></tr>
        <tr data-subject="Visual Arts"><th>Visual Arts</th><td>Choose a small number of works so you can analyse them in depth within the word limit. Review the existing literature on your topic to shape your research question. Label and reference any images you include.</td></tr>
        <tr data-subject="Sciences"><th>Biology, Chemistry, Physics</th><td>A method detailed enough for someone else to repeat it. SI units. Results in a standardized format with labelled headings, units and numbering. Processed data with uncertainties. Conclusions supported by the data. An evaluation linked to the question and method.</td></tr>
        <tr data-subject="I&amp;S"><th>Business Management, Global Politics, Psychology</th><td>Clearly labelled diagrams, maps, images and graphs. Acknowledge any that are someone else's work, and refer to each one in your text. Use headings to organise the essay where they help.</td></tr>
        <tr data-subject="Mathematics"><th>Mathematics</th><td>State the question clearly and stay focused on it. Write mathematics with an equation editor. Use a new line for each step of algebra, and don't use * for multiplication or ^ for powers.</td></tr>
      </tbody></table></div>
    <p>Anything important to your argument must be in the body of the essay. Examiners don't have to read appendices, footnotes or endnotes.</p>
    <p><a class="btn" href="../../samples/">See how sample essays in your subject are structured</a></p>

    <h2>Your first reflection session</h2>
    <p>After this step you'll have your <b>first reflection session</b> with your supervisor. It's the first of the three sessions recorded on your RPF (Reflection and Progress Form). The session focuses on your first ideas and how you plan to do your research. Bring your RRS (your EE notebook). The thinking tool below includes questions your supervisor may ask, taken from the IB's own list.</p>
    <p class="src-note">Sources: IB <i>Extended essay guide</i> (first assessment 2027), "Researching the extended essay" (developing a research question), "Writing your extended essay" (overall structure) and "Subject-specific guidance"; IB <i>Extended essay support material</i> (2025), "Questions to guide reflection sessions"; examiner comments on the sample essays.</p>
""",
 script="""/* highlight the subject chosen in step 1 */
(function(){
  var path = EETools.read("step-1","pathway") || "", s = path==="Subject-focused (one subject)" ? (EETools.read("step-1","subject")||"") : "";
  var map = {"Biology":"Sciences","Chemistry":"Sciences","Physics":"Sciences","Business Management":"I&S","Global Politics":"I&S","Psychology":"I&S"};
  var row = s && document.querySelector('#conventions tr[data-subject="'+(map[s]||s)+'"]');
  if(row) row.classList.add("mine");
})();""",
 tool=dict(id="step-10", stepLabel="Step 10 · Research question", title="My research question",
  sections=[
   {"heading":"From broad question to research question","prompts":[
     {"id":"bq","type":"long","label":"My broad question (from step 8):","rows":2,"prefill":"__PREFILL_BQ__"},
     {"id":"gap","type":"long","label":"The gap (or my angle) from step 9:","rows":2,"prefill":"__PREFILL_GAP__"},
     {"id":"drafts","type":"table","label":"Draft research questions","hint":"Write two or three versions. Make each one more focused than the last.","columns":["Draft research question","What I changed, and why"],"rows":3,"max":6}]},
   {"heading":"Test my best draft","prompts":[
     {"id":"rq","type":"long","label":"My research question:","rows":2},
     {"id":"checks","type":"checklist","label":"Does it pass?","items":[
       "It is a question, not a statement or a hypothesis.",
       "It's clear: a stranger would understand it.",
       "It is focused enough to answer in 4,000 words.",
       "It's arguable: it can't be answered with yes, no or a fact.",
       "It uses the concepts or methods of my subject(s).",
       "If it says “to what extent”, the extent can actually be judged.",
       "It leads to analysis, not description.",
       "I can get the sources, data or texts I need to answer it."]},
     {"id":"method","type":"long","label":"How will I answer it? (Name the method and the sources or data.)","rows":3}]},
   {"heading":"The parts of my paper","prompts":[
     {"id":"structure","type":"long","label":"The sections my essay will probably need, in order (use your subject's conventions):","rows":4}]},
   {"heading":"Prepare for my first reflection session","note":"Questions your supervisor may ask, from the IB's list of questions for the first reflection session.","prompts":[
     {"id":"motivated","type":"long","label":"What made me want to research this topic?","rows":2},
     {"id":"requirements","type":"long","label":"What are the extended essay requirements for my subject, and does my topic fit them?","rows":2},
     {"id":"enough","type":"long","label":"Will I be able to find enough resources to answer my research question well?","rows":2},
     {"id":"obstacles","type":"long","label":"What problems have I met so far, and what can I do about them?","rows":2},
     {"id":"next","type":"long","label":"What are my next steps?","rows":2},
     {"id":"askme","type":"long","label":"Questions I want to ask my supervisor:","rows":2}]},
   checklist(["My research question passes every test above, or I know what to fix.",
              "I know the structural conventions for my subject.",
              "I have booked or confirmed my first reflection session with my supervisor.",
              "My answers to this thinking tool are in my RRS, and I'll bring my RRS to the session."])
  ])
))

# ───────────── shared: subject rule panels (steps 11+) ─────────────
# Each row: (data-subject key, label, text). The student sees only the row for their step 1 subject;
# "Show all subjects" reveals the rest. Biology, Chemistry and Physics share the "Sciences" row.
def subj_rules(rows):
    items = "\n".join('      <div class="erule" data-subject="%s"><b>%s:</b> %s</div>' % (html.escape(k), html.escape(l), html.escape(t)) for k, l, t in rows)
    return ('    <div class="erules">\n' + items + '\n    </div>\n'
            '    <p class="small muted" id="erule-note" hidden>Showing your subject from step 1. '
            '<button type="button" class="linkbtn" id="erule-all">Show all subjects</button></p>')
SUBJ_SCRIPT = """/* show only the rule for the subject chosen in step 1 */
(function(){
  var p = EETools.read("step-1","pathway")||"", s = p==="Interdisciplinary (two subjects)" ? "Interdisciplinary" : (p==="Subject-focused (one subject)" ? (EETools.read("step-1","subject")||"") : "");
  if(s==="Biology"||s==="Chemistry"||s==="Physics") s = "Sciences";
  var rules = document.querySelectorAll(".erule"), mine = s && document.querySelector('.erule[data-subject="'+s+'"]');
  if(!mine) return;
  rules.forEach(function(r){ if(r!==mine) r.hidden = true; });
  mine.classList.add("mine");
  document.getElementById("erule-note").hidden = false;
  document.getElementById("erule-all").addEventListener("click", function(){
    rules.forEach(function(r){ r.hidden = false; }); document.getElementById("erule-note").hidden = true;
  });
})();"""
PREFILLS["__PREFILL_RQ__"] = 'function(){ return EETools.read("step-10","rq")||""; }'

# ───────────────────────── STEP 11 ─────────────────────────
# Subject rules are filtered: the student sees only their step 1 subject (button shows the rest).
ETHICS_ROWS = [
 ("Sciences", "Biology, Chemistry, Physics",
  "Do a risk assessment with your teacher before any lab or field work. Follow the IB's science experiment rules for animals, dissection, human experiments, microbes, and chemicals and waste. Don't choose a question where getting enough data would be unethical. (guide pp. 64, 96)"),
 ("Business Management", "Business Management",
  "Interviews and surveys need consent. Keep people's names private. Ask before you use a company's internal documents, and keep confidential information confidential."),
 ("Global Politics", "Global Politics",
  "Interviews need consent, and some people may want to stay anonymous. Political topics can be sensitive: talk to your supervisor about how to approach yours."),
 ("Psychology", "Psychology",
  "You don't collect data, so you have no participants. If your topic is sensitive (for example, mental health), talk to your supervisor about how to write about it with care."),
 ("Language A", "Language A",
  "Most Language A essays involve no participants. If your topic is sensitive, talk to your supervisor."),
 ("Language B", "Language B",
  "The guide warns against questionnaires you write yourself: published sources are more reliable. If you do survey people, you need their consent. (guide p. 49)"),
 ("Visual Arts", "Visual Arts",
  "If you interview an artist or gallery staff, ask for consent and permission to quote them."),
 ("Mathematics", "Mathematics",
  "If you collect data from people, you need their consent, and the data must not show who they are."),
 ("Interdisciplinary", "Interdisciplinary",
  "Check the rules for both of your subjects. Ask your supervisor which ones apply."),
]

STEPS.append(dict(
 n=11, crumb="Step 11", title="Ethics check",
 desc="Check that your EE research is safe and fair to people, animals and the environment before you collect any data.",
 lede="Before you collect any data, check that your research is safe and fair to everyone involved. Then talk it through with your supervisor.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">If you break the IB's rules on ethical research, you put your diploma at risk. If you check now, you won't have to change your plan later. <span class="pg">(guide p. 95)</span></p>

    <h2>Five things to check</h2>
    <ul>
      <li><b>People:</b> if anyone answers questions or takes part, they must agree first (this is called informed consent). Keep their names private. Don't make anyone uncomfortable.</li>
      <li><b>Animals and living things:</b> follow your teacher's and the IB's rules.</li>
      <li><b>Safety:</b> chemicals, equipment and fieldwork need a risk assessment.</li>
      <li><b>The environment:</b> don't damage habitats, and don't waste materials.</li>
      <li><b>Sensitive topics:</b> if your topic could upset you or others, talk to your supervisor first.</li>
    </ul>

    <h2>In your subject</h2>
""" + subj_rules(ETHICS_ROWS) + """

    <h2>What to do</h2>
    <ol class="do">
      <li>Answer the questions in the thinking tool below.</li>
      <li>For every "Yes", write how you'll handle it.</li>
      <li>Show your answers to your supervisor <b>before</b> you collect any data.</li>
    </ol>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "The ethical researcher", pp. 93–96, and subject guidance pp. 49 and 64.</p>
""",
 script=SUBJ_SCRIPT,
 tool=dict(id="step-11", stepLabel="Step 11 · Ethics check", title="My ethics check",
  sections=[
   {"heading":"Does my research involve…","prompts":[
     {"id":"people","type":"choice","label":"People (surveys, interviews, experiments on people)?","options":["Yes","No"]},
     {"id":"living","type":"choice","label":"Animals or other living things?","options":["Yes","No"]},
     {"id":"safety","type":"choice","label":"Chemicals, equipment or fieldwork?","options":["Yes","No"]},
     {"id":"sensitive","type":"choice","label":"A topic that could upset me or others?","options":["Yes","No"]},
     {"id":"handle","type":"long","label":'For every "Yes": how will I handle it?',"rows":4}]},
   checklist(["I have shown my ethics check to my supervisor.",
              "My answers to this thinking tool are in my RRS."])
  ])
))


# ───────────────────────── STEP 12 ─────────────────────────
OUTLINE_ROWS = [
 ("Sciences", "Biology, Chemistry, Physics",
  "Plan sections for background, method, results, analysis and conclusion. The method must be detailed enough for someone to repeat it. (guide p. 67)"),
 ("Business Management", "Business Management",
  "Plan your body sections around the business tools and theories you'll apply to your organisation. Label any diagrams and refer to each one in your text."),
 ("Global Politics", "Global Politics",
  "Start with a review of what has been written on your main political concepts. Then plan a section for each case you analyse."),
 ("Psychology", "Psychology",
  "Plan sections that weigh studies supporting your argument against studies that challenge it."),
 ("Language A", "Language A",
  "Plan body sections that each make one claim about your text, with the quotations you'll use. There is no separate literature review section: plan where critics' views support or challenge your reading. (guide p. 44)"),
 ("Language B", "Language B",
  "Plan where your introduction explains how your topic fits Language B and the culture of the language. (guide p. 50) Analysing literature? Plan it like Language A: no separate literature review section."),
 ("Visual Arts", "Visual Arts",
  "Plan a section for each artwork or theme. Note which images you need: every image must be labelled and referenced."),
 ("Mathematics", "Mathematics",
  "Start from the mathematics you know from the syllabus. Subheadings help. Plan where each essential step will be shown and explained. (guide p. 70)"),
 ("Interdisciplinary", "Interdisciplinary",
  "Plan where each subject comes in, and where you show how the two subjects work together to answer your question. (guide p. 33)"),
]

STEPS.append(dict(
 n=12, crumb="Step 12", title="Outline your essay",
 desc="Plan the sections of your EE, the main point of each, and the evidence it uses.",
 lede="Plan your essay before you write it. An outline lists your sections, the main point of each one, and the evidence each one uses.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">Your outline is your line of argument on one page. If a section doesn't help answer your research question, you'll see it now, not after 4,000 words. <span class="pg">(guide pp. 40–41)</span></p>

    <h2>What your outline needs</h2>
    <ul>
      <li><b>Introduction:</b> your topic, the background, your focus and your research question.</li>
      <li><b>Body:</b> your sections. Each paragraph makes one main point, backed by evidence.</li>
      <li><b>Conclusion:</b> your answer to the research question. No new points.</li>
    </ul>
    <p class="small muted">Every essay also needs a title page, a contents page and a bibliography. Your subject's conventions are in <a href="../step-10/">step 10</a>. <span class="pg">(guide pp. 39, 87)</span></p>

    <h2>In your subject</h2>
""" + subj_rules(OUTLINE_ROWS) + """

    <h2>What to do</h2>
    <ol class="do">
      <li>Fill in the outline table in the thinking tool below.</li>
      <li>Check that every body section helps answer your research question.</li>
      <li>Hand in your outline by the date in the EE calendar. Your supervisor gives you feedback by talking it through with you.</li>
    </ol>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Generic guidance for the extended essay" (structure and line of argument), pp. 39–41; "Writing your extended essay", p. 87; subject guidance pp. 33, 44, 50, 67 and 70.</p>
""",
 script=SUBJ_SCRIPT,
 tool=dict(id="step-12", stepLabel="Step 12 · Outline", title="My outline",
  sections=[
   {"heading":"My plan","prompts":[
     {"id":"rq","type":"long","label":"My research question (from step 10):","rows":2,"prefill":"__PREFILL_RQ__"},
     {"id":"outline","type":"table","label":"My sections","columns":["Section heading","Main point","Evidence or sources"],"rows":6,"max":12},
     {"id":"thread","type":"long","label":"In one or two sentences: how do my body sections build towards my answer?","rows":3}]},
   checklist(["Every body section helps answer my research question.",
              "My supervisor has heard my outline.",
              "My answers to this thinking tool are in my RRS."])
  ])
))

# ───────────────────────── STEP 13 ─────────────────────────
INTRO_ROWS = [
 ("Sciences", "Biology, Chemistry, Physics",
  "Explain the theory and concepts behind your topic. Define your variables and say why you chose them. Use SI units. (guide p. 67)"),
 ("Business Management", "Business Management",
  "Introduce the organisation or issue, and the business tools and theories you'll apply."),
 ("Global Politics", "Global Politics",
  "Your literature review covers what has been written on your main political concepts. It comes before your case analysis."),
 ("Psychology", "Psychology",
  "Your whole essay is a review of research. In your introduction, define your main idea in a way you can measure (operationalise it)."),
 ("Language A", "Language A",
  "Name your texts in the introduction. Critics' views come in throughout your analysis, not in a separate section, and you don't need to show a gap. Your method (literary analysis) can be implied. (guide p. 44)"),
 ("Language B", "Language B",
  "Your introduction must explain how your topic fits Language B, and how it builds your understanding of the language and culture. (guide p. 50) Analysing literature? Follow the Language A approach: critics throughout, no gap needed."),
 ("Visual Arts", "Visual Arts",
  "Name your artworks and artists. Use what art historians and critics have written to set up your research question."),
 ("Mathematics", "Mathematics",
  "Explain your research question and your plan in your own words. A literature review is required. (guide pp. 69–70)"),
 ("Interdisciplinary", "Interdisciplinary",
  "Name your two subjects and your framework. Explain why your question needs both subjects. (guide pp. 33, 88)"),
]

STEPS.append(dict(
 n=13, crumb="Step 13", title="Introduction and literature review",
 desc="Write the introduction to your EE and a review of what has already been written on your topic.",
 lede="Write the first part of your essay: the introduction, then a review of what has already been written about your topic.",
 body="""
    <h2>Why this step matters</h2>
    <p class="why">The introduction tells the examiner what to expect. The literature review shows you know what others have found. In most subjects, it also leads to the gap your essay fills (from step 9). <span class="pg">(guide p. 37)</span></p>

    <h2>What goes in your introduction</h2>
    <ul>
      <li>Your topic, and the background the reader needs.</li>
      <li>Your focus: what you will and won't cover.</li>
      <li>Your research question, worded exactly as on your title page.</li>
      <li>The sources and methods you'll use, and a hint of your argument. (In a literature essay, your method is literary analysis, so it can be implied.)</li>
    </ul>
    <p class="small muted">Tip from the guide: come back and edit your introduction once the body is finished. <span class="pg">(guide pp. 39, 89)</span></p>

    <h2>Your literature review</h2>
    <p><b>Most subjects:</b> build it from your step 9 annotations. Group your sources by idea or debate, not one paragraph per source. End with the gap: the question your sources haven't answered, which your essay takes on.</p>
    <p><b>Literature essays</b> (Language A, and Language B essays on literature): there is no separate literature review. Bring critics' views in throughout your analysis, where they support or challenge your reading. <span class="pg">(guide p. 44)</span></p>

    <h2>In your subject</h2>
""" + subj_rules(INTRO_ROWS) + """

    <h2>What to do</h2>
    <ol class="do">
      <li>Draft your introduction. Tick each part off in the thinking tool.</li>
      <li>Write your literature review from your step 9 annotations.</li>
      <li>Hand both in by the date in the EE calendar. Your supervisor talks them through with you at the interim reflection session.</li>
    </ol>
    <p class="src-note">Source: IB <i>Extended essay guide</i> (first assessment 2027), "Generic guidance for the extended essay", pp. 37–39; "Writing your extended essay" (figure 16), p. 89; subject guidance pp. 33, 44, 50, 67 and 69–70.</p>
""",
 script=SUBJ_SCRIPT,
 tool=dict(id="step-13", stepLabel="Step 13 · Introduction and literature review", title="My introduction and literature review",
  sections=[
   {"heading":"My introduction has…","prompts":[
     {"id":"intro","type":"checklist","label":"Tick each part once it is in your draft.","items":[
       "My topic and the background the reader needs.",
       "My focus: what I will and won't cover.",
       "My research question, worded exactly as on my title page.",
       "The sources and methods I'll use.",
       "A hint of my argument."]}]},
   {"heading":"My literature review","prompts":[
     {"id":"ideas","type":"table","label":"The main ideas or debates in my sources (literature essays: the critics I'll use, and where)","columns":["Idea or debate","Sources (author, year)","What they agree or disagree on"],"rows":3,"max":8},
     {"id":"gap","type":"long","label":"The gap my essay fills (from step 9). Literature essays: write your angle instead.","rows":2,"prefill":"__PREFILL_GAP__"}]},
   checklist(["My introduction and literature review are drafted (literature essays: my introduction, with critics planned into my analysis).",
              "My answers to this thinking tool are in my RRS."])
  ])
))


def build():
    for s in STEPS:
        d = os.path.join(ROOT, "step-%d" % s["n"])
        os.makedirs(d, exist_ok=True)
        page_title = s["title"] if s["n"]==0 else "Step %d: %s" % (s["n"], s["title"])
        out = TEMPLATE.format(page_title=html.escape(page_title), desc=html.escape(s["desc"]), n=s["n"],
                              crumb=html.escape(s["crumb"]), title=html.escape(s["title"]).replace("APA or MLA","APA or MLA"),
                              lede=s["lede"], body=s["body"].rstrip(), script=s.get("script",""), tool=tool_js(s["tool"]))
        open(os.path.join(d, "index.html"), "w").write(out)
        print("wrote", os.path.relpath(os.path.join(d,"index.html"), os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")))

if __name__ == "__main__":
    build()
