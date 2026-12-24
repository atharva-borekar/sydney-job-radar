"""Repository-owned job feed. Python standard library only."""
import argparse
import concurrent.futures
import datetime as dt
import hashlib
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

PORTFOLIO = "https://atharva-borekar.github.io/"
HISTORY = "https://atharva-borekar.github.io/sydney-job-radar/jobs.json"
TZ = ZoneInfo("Australia/Sydney")
BOARDS = [
    ("lever", "q-ctrl", "Q-CTRL"), ("lever", "deputy", "Deputy"),
    ("ashby", "dovetail", "Dovetail"), ("ashby", "airwallex", "Airwallex"),
    ("greenhouse", "cultureamp", "Culture Amp"),
    ("smart", "canva", "Canva"), ("smart", "Nearmap", "Nearmap"),
    ("smart", "LendiGroup1", "Lendi Group"),
    ("ashby", "Sitemate", "Sitemate"), ("ashby", "Lorikeet", "Lorikeet"),
    ("ashby", "ninjatech.ai", "NinjaTech AI"), ("ashby", "Sierra", "Sierra"),
    ("ashby", "wield", "Wield"), ("ashby", "coreflow", "Coreflow"),
]
SKILLS = {
    "React": r"\breact(?:\.js|js)?\b", "TypeScript": r"\btypescript\b",
    "JavaScript": r"\bjavascript\b", "Node.js": r"\bnode(?:\.js|js)?\b",
    "Python": r"\bpython\b", "Django": r"\bdjango\b", "Flask": r"\bflask\b",
    "REST APIs": r"\brest(?:ful)?\b|\bapi(?:s)?\b", "SQL": r"\bsql\b",
    "PostgreSQL": r"\bpostgres(?:ql)?\b", "MongoDB": r"\bmongodb\b",
    "Mapbox GL": r"\bmapbox(?: gl)?\b", "GIS": r"\bgis\b|\bgeospatial\b|\bspatial data\b|\benterprise mapping\b|\bcoordinate conversion\b",
    "ArcGIS": r"\barcgis\b", "PostGIS": r"\bpostgis\b",
    "HTML/CSS": r"\bhtml\b|\bcss\b", "Redux": r"\bredux\b",
    "React Query": r"\breact query\b|\btanstack query\b", "Git": r"\bgit(?:hub)?\b",
    "Jest": r"\bjest\b", "Selenium": r"\bselenium\b", "Postman": r"\bpostman\b",
    "AWS": r"\baws\b|\bamazon web services\b", "Azure": r"\bazure\b",
    "GCP": r"\bgcp\b|\bgoogle cloud\b", "Docker": r"\bdocker\b",
    "Kubernetes": r"\bkubernetes\b|\bk8s\b", "CI/CD": r"\bci/cd\b|\bcontinuous integration\b",
    "Terraform": r"\bterraform\b", "Java": r"\bjava\b", "Spring Boot": r"\bspring boot\b",
    "C#/.NET": r"\bc#|\.net\b", "Go": r"\bgolang\b|\bgo (?:language|programming)\b",
    "C++": r"\bc\+\+", "Rust": r"\brust\b", "Angular": r"\bangular(?:js)?\b",
    "Vue": r"\bvue(?:\.js)?\b", "Next.js": r"\bnext\.js\b",
    "FastAPI": r"\bfastapi\b", "Kafka": r"\bkafka\b", "Redis": r"\bredis\b",
    "Linux": r"\blinux\b", "NGINX": r"\bnginx\b", "Agile": r"\bagile\b|\bscrum\b",
    "System design": r"\bsystem design\b|\bdistributed systems\b",
    "AI/ML": r"\bmachine learning\b|\bllm(?:s)?\b|\bartificial intelligence\b|\bapplied ai\b",
    "Cybersecurity": r"\bcybersecurity\b|\bsecure software development\b",
}
PRACTICE = {
    "C#/.NET":"Build an ASP.NET Core Web API with EF Core and tests.",
    "Java":"Build and unit-test a small Java REST service.",
    "Spring Boot":"Build a Spring Boot CRUD API with validation and tests.",
    "AWS":"Deploy a small API to AWS and practise IAM, logging and networking.",
    "Azure":"Deploy a small REST API to Azure and practise identity/logging.",
    "GCP":"Deploy a small service to Cloud Run with logging and IAM.",
    "Docker":"Containerise a React/API project with Docker Compose.",
    "Kubernetes":"Deploy a container to a local cluster; practise probes and rollbacks.",
    "CI/CD":"Build a tested GitHub Actions pipeline for a sample API.",
    "Terraform":"Provision a small test infrastructure with Terraform.",
    "PostGIS":"Practise spatial joins, spatial indexes and distance queries in PostGIS.",
    "ArcGIS":"Build a basic spatial analysis and web map in the ArcGIS ecosystem.",
    "Python":"Refresh Python with API development, data processing and tests.",
    "SQL":"Practise joins, indexes, execution plans and transactions.",
    "System design":"Draft and explain a scalable API architecture with trade-offs.",
    "AI/ML":"Build a small evaluated model or retrieval project with reproducible metrics.",
    "C++":"Implement and benchmark a small C++ service with tests.",
}
TECH_TITLE = re.compile(r"\b(?:software|frontend|front.end|backend|back.end|full.stack|web|application|platform|cloud|devops|site reliability|sre|data|machine learning|ai|gis|geospatial|spatial|automation|integration|systems|security|quantitative)\b.*\b(?:engineer|developer|programmer|architect|analyst|specialist|consultant|intern)\b|\b(?:engineer|developer|programmer)\b", re.I)
NONTECH = re.compile(r"\b(?:sales|recruitment|account executive|mechanical|civil|electrical|electronics|structural|hardware|facilities|construction|chemical|mining|petroleum|biomedical|field service)\b", re.I)
class Visible(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip=0; self.section=""; self.parts={}
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style"): self.skip+=1
        if tag=="section": self.section=dict(attrs).get("id","metrics")
    def handle_endtag(self,tag):
        if tag in ("script","style") and self.skip: self.skip-=1
        if tag=="section": self.section=""
    def handle_data(self,data):
        if not self.skip:
            self.parts.setdefault(self.section,[]).append(data)
def clean(value):
    p=Visible();p.feed(str(value or ""));return " ".join(" ".join(" ".join(x) for x in p.parts.values()).split())
def extract_skills(text):
    return [name for name,pattern in SKILLS.items() if re.search(pattern,text,re.I)]
def extract_profile(page):
    p=Visible();p.feed(page)
    content={k:" ".join(" ".join(v).split()) for k,v in p.parts.items()}
    experience=content.get("experience","")
    toolkit=content.get("stack","")
    if not experience or not toolkit:
        raise ValueError("Portfolio experience or stack section missing")
    core=extract_skills(experience)
    if len(core)<3: raise ValueError("Insufficient portfolio skill evidence")
    stack,_,focus=toolkit.partition("CURRENT FOCUS")
    if not focus:
        stack,_,focus=toolkit.partition("Current focus")
    familiar=[s for s in extract_skills(stack) if s not in core]
    current=[s for s in extract_skills(focus) if s not in core and s not in familiar]
    metrics=content.get("metrics","")
    m=re.search(r"(\d+)\s*\+?\s*Years? of industry experience",metrics,re.I)
    return {"source":PORTFOLIO,"industryYears":int(m[1]) if m else None,
            "experienceSkills":core,"toolkitSkills":familiar,"learningSkills":current,
            "updated":dt.datetime.now(TZ).date().isoformat()}
def fetch(url,as_json=True):
    req=urllib.request.Request(url,headers={"User-Agent":"SydneyJobRadar/2.0 (public job-feed consumer)","Accept":"application/json" if as_json else "text/html"})
    with urllib.request.urlopen(req,timeout=25) as resp:
        raw=resp.read(16*1024*1024+1)
    if len(raw)>16*1024*1024: raise ValueError("Feed too large")
    return json.loads(raw) if as_json else raw.decode("utf-8",errors="replace")
def valid_url(x):
    try: return urllib.parse.urlparse(x).scheme=="https" and bool(urllib.parse.urlparse(x).hostname)
    except: return False
def textlist(value):
    if isinstance(value,list): return " · ".join(textlist(x) for x in value if x)
    if isinstance(value,dict): return " ".join(str(value.get(k,"")) for k in ["name","city","region","country"] if value.get(k))
    return str(value or "")
def items(data,key): 
    values=data if key is None else data.get(key)
    if not isinstance(values,list): raise ValueError("Unexpected feed format")
    return values
def raw_job(key,company,title,location,employment,description,url,posted="",salary="",source="",remote=False):
    return dict(key=str(key),company=clean(company),title=clean(title),location=clean(location),
        employment=clean(employment),description=clean(description),url=url,posted=clean(posted),
        salary=clean(salary),source=source,remote=remote)
def employer(provider,board,company):
    if provider=="lever":
        d=items(fetch(f"https://api.lever.co/v0/postings/{board}?mode=json"),None)
        return [raw_job(f"{provider}-{board}-{j['id']}",company,j.get("text"),textlist(j.get("categories",{}).get("allLocations") or j.get("categories",{}).get("location")),j.get("categories",{}).get("commitment"),j.get("descriptionPlain") or j.get("description"),j.get("hostedUrl"),source=f"{company} careers (Lever)",remote=j.get("workplaceType")=="remote") for j in d]
    if provider=="ashby":
        d=items(fetch(f"https://api.ashbyhq.com/posting-api/job-board/{board}?includeCompensation=true"),"jobs")
        return [raw_job(f"{provider}-{board}-{j.get('id') or j.get('jobUrl')}",company,j.get("title"),textlist([j.get("location"),*j.get("secondaryLocations",[])]),j.get("employmentType"),j.get("descriptionPlain") or j.get("descriptionHtml"),j.get("jobUrl"),j.get("publishedAt"),(j.get("compensation") or {}).get("compensationTierSummary"),f"{company} careers (Ashby)",j.get("isRemote",False)) for j in d if j.get("isListed",True)]
    if provider=="greenhouse":
        d=items(fetch(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true"),"jobs")
        return [raw_job(f"{provider}-{board}-{j['id']}",company,j.get("title"),textlist(j.get("location")),textlist([m.get("value") for m in (j.get("metadata") or []) if re.search("employment|schedule|job type",m.get("name",""),re.I)]),j.get("content"),j.get("absolute_url"),source=f"{company} careers (Greenhouse)") for j in d]
    # SmartRecruiters posting details are fetched only for relevant location/title.
    data=[];offset=0
    while True:
        d=items(fetch(f"https://api.smartrecruiters.com/v1/companies/{board}/postings?limit=100&offset={offset}"),"content")
        data.extend(d)
        if len(d)<100 or offset>=900: break
        offset+=100
    out=[]
    def detail(j):
        loc=textlist(j.get("location"))
        title=j.get("name","")
        if not TECH_TITLE.search(title) or not eligible_location(loc,False): return None
        ref=f"https://api.smartrecruiters.com/v1/companies/{board}/postings/{j['id']}"
        try: x=fetch(ref)
        except Exception: x=j
        sections=(x.get("jobAd") or {}).get("sections") or {}
        desc=" ".join((v or {}).get("text","") for v in sections.values() if isinstance(v,dict))
        return raw_job(f"{provider}-{board}-{j['id']}",company,title,loc,textlist((x.get("typeOfEmployment") or j.get("typeOfEmployment") or {}).get("label")),desc,x.get("postingUrl") or f"https://jobs.smartrecruiters.com/{board}/{j['id']}",j.get("releasedDate"),source=f"{company} careers (SmartRecruiters)")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        return [j for j in pool.map(detail,data) if j]
def jobicy():
    url="https://jobicy.com/api/jobs?count=100&geo=apac,anywhere&industry=engineering"
    out=[]
    for j in items(fetch(url),"jobs"):
        if j.get("expiryDate","")[:10] and j["expiryDate"][:10]<dt.datetime.now(TZ).date().isoformat(): continue
        out.append(raw_job("jobicy-"+str(j["id"]),j.get("companyName"),j.get("jobTitle"),j.get("jobGeo"),textlist(j.get("jobType")),j.get("jobDescription") or j.get("jobExcerpt"),j.get("url"),j.get("pubDate"),source="Jobicy",remote=True))
    return out
def adzuna():
    out=[]
    for i,query in enumerate(["software developer","software engineer","GIS developer","DevOps engineer","data engineer"]):
        params={"app_id":os.environ["ADZUNA_APP_ID"],"app_key":os.environ["ADZUNA_APP_KEY"],"what":query,"where":"Sydney","results_per_page":50}
        d=items(fetch("https://api.adzuna.com/v1/api/jobs/au/search/1?"+urllib.parse.urlencode(params)),"results")
        for j in d:
            salary=""
            if j.get("salary_min") and j.get("salary_max") and not j.get("salary_is_predicted"):
                salary=f"AUD {j['salary_min']:,.0f}–{j['salary_max']:,.0f} (advertised; confirm period)"
            out.append(raw_job("adzuna-"+str(j["id"]),(j.get("company") or {}).get("display_name"),j.get("title"),(j.get("location") or {}).get("display_name")," ".join([j.get("contract_time",""),j.get("contract_type","")]).replace("_"," "),j.get("description"),j.get("redirect_url"),j.get("created"),salary,"Adzuna"))
    return out
def eligible_location(loc,remote):
    if re.search(r"\bsydney\b|\bparramatta\b|\bnorth ryde\b|\bmacquarie park\b",loc,re.I): return True
    return bool((remote or re.search(r"remote|anywhere|worldwide",loc,re.I)) and re.search(r"\baustralia\b|\bapac\b|asia.pacific|worldwide|anywhere|\boceania\b",loc,re.I))
def employment_type(meta,desc):
    m=meta.lower(); d=desc.lower()
    types=[]
    for name,pat in [("Part-time",r"part[ -]?time"),("Full-time",r"full[ -]?time"),("Contract",r"contract|fixed.term|freelance"),("Casual",r"casual"),("Internship",r"internship|intern\b|placement")]:
        if re.search(pat,m): types.append(name)
    if not types:
        for name,pat in [("Part-time",r"\bpart[ -]?time (?:role|position|job|opportunity|employment)|(?:role|position|job) is part[ -]?time"),("Full-time",r"\bfull[ -]?time (?:role|position|job|opportunity|employment)|(?:role|position|job) is full[ -]?time"),("Contract",r"\b(?:fixed.term|[0-9]+.month) contract\b"),("Casual",r"\bcasual (?:role|position|employment)\b"),("Internship",r"\binternship\b")]:
            if re.search(pat,d): types.append(name)
    if "Contract" not in types and re.search(r"\b(?:fixed.term|[0-9]+[ -]month)\b.{0,20}\b(?:contract|cover|position)\b",d): types.append("Contract")
    return types or ["Unspecified"]
def classify_requirements(desc):
    # Only skills inside an explicit requirements/qualifications section are treated as likely requirements.
    m=re.search(r"\b(?:requirements|qualifications|what you(?:'|’)?ll need|what you bring|about you|what we're looking for|skills and experience)\b\s*:?",desc,re.I)
    if not m: return [],extract_skills(desc)
    section=desc[m.end():]
    section=re.split(r"\b(?:nice to have|bonus points|preferred qualifications|benefits|what we offer|about us|about the company)\b",section,maxsplit=1,flags=re.I)[0]
    return extract_skills(section),extract_skills(desc)
def match(j,profile,previous):
    title=j["title"]; desc=j["description"]; loc=j["location"]
    if not title or not j["company"] or not valid_url(j["url"]) or not eligible_location(loc,j["remote"]): return None
    if not TECH_TITLE.search(title) or NONTECH.search(title): return None
    must,mentioned=classify_requirements(desc)
    # Title can be skill-specific; use it as additional relevant evidence.
    relevant=list(dict.fromkeys(must+extract_skills(title)+mentioned))
    core=[s for s in relevant if s in profile["experienceSkills"]]
    toolkit=[s for s in relevant if s in profile["toolkitSkills"]]
    gaps=[s for s in must if s not in core and s not in toolkit]
    unknown=[s for s in relevant if s not in core and s not in toolkit and s not in gaps]
    years=[int(x) for x in re.findall(r"\b(\d{1,2})\s*\+?\s*(?:years|yrs)\b",desc,re.I)]
    min_years=min(years) if years else None
    seniority="Lead / principal" if re.search(r"\b(?:lead|principal|staff|head of|manager|director)\b",title,re.I) else "Senior" if re.search(r"\bsenior\b|\bsr\.?",title,re.I) else "Early career" if re.search(r"\b(?:junior|graduate|intern|entry.level)\b",title,re.I) else "Mid / unspecified"
    year_gap=bool(min_years and profile["industryYears"] is not None and min_years>profile["industryYears"])
    evidence=must or relevant
    if evidence:
        score=round(100*sum(1 if s in core else .65 if s in toolkit else 0 for s in evidence)/len(evidence))
        score=min(95,max(0,score-(15 if year_gap else 0)-(8 if seniority=="Lead / principal" else 0)))
    else: score=None
    if score is None: rec="Review manually";fit="Unverified"
    elif score>=72 and not year_gap and seniority!="Lead / principal" and len(gaps)<=1: rec="Apply now";fit="High"
    elif score>=38 and len(gaps)<=4 and not (seniority=="Lead / principal" and year_gap): rec="Apply with practice";fit="Moderate"
    else: rec="Stretch / review";fit="Moderate–low"
    # Prefer explicitly listed gaps; mentions without a clear requirements section aren't mandatory.
    suggestions=gaps[:4] or unknown[:3]
    practice=[f"{s}: {PRACTICE.get(s,'Build a small hands-on example and prepare to explain it in an interview.')}" for s in suggestions]
    typ=employment_type(j["employment"],desc)
    if typ==["Unspecified"] and re.search(r"\bintern(?:ship)?\b",title,re.I): typ=["Internship"]
    hours=re.search(r"\b\d{1,2}(?:\s*[–-]\s*\d{1,2})?\s*(?:hours|hrs)\s*(?:per|a|/)\s*week\b",desc,re.I)
    if re.search(r"\b(?:no|without) (?:visa )?sponsorship\b|\bsponsorship (?:is )?not (?:available|provided)\b",desc,re.I): rights="Ad mentions no sponsorship; check work rights."
    elif re.search(r"\b(?:citizenship|citizens only|permanent resident only|security clearance required)\b",desc,re.I): rights="Ad mentions citizenship/residency or clearance; verify eligibility."
    else: rights="Not independently checked"
    ident=hashlib.sha256(j["key"].encode()).hexdigest()[:24]
    reasons=[]
    if core: reasons.append("Portfolio experience: "+", ".join(core))
    if toolkit: reasons.append("Portfolio toolkit: "+", ".join(toolkit))
    if gaps: reasons.append("Requirements not evidenced in portfolio: "+", ".join(gaps))
    if unknown: reasons.append("Other mentioned skills (requirement unclear): "+", ".join(unknown))
    if min_years: reasons.append(f"Ad mentions {min_years}+ years (context needs review)")
    if not must: reasons.append("No explicit requirements section identified; score uses skill mentions.")
    return {"id":ident,"company":j["company"],"title":title,"location":loc,"employment":j["employment"] or " / ".join(typ),
        "jobTypes":typ,"seniority":seniority,"hours":hours[0] if hours else "Not stated / verify","salary":j["salary"] or "Not disclosed",
        "posted":j["posted"][:10] or "Not supplied","fit":fit,"verification":"lead","skills":relevant[:12],
        "workRights":rights,"employerScreening":"Not independently checked","description":"; ".join(reasons) or "Review the advertisement for technical requirements.",
        "url":j["url"],"linkType":"direct","source":j["source"],"isNew":ident not in previous,
        "matchScore":score,"recommendation":rec,"matchedSkills":core,"toolkitMatches":toolkit,"skillGaps":gaps,"otherSkills":unknown,"practice":practice}
def check_feed(data):
    if not isinstance(data,dict) or data.get("schemaVersion")!=1 or not isinstance(data.get("reports"),list): raise ValueError("Invalid archive schema")
    if any(not isinstance(r,dict) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",str(r.get("date"))) or not isinstance(r.get("jobs"),list) for r in data["reports"]): raise ValueError("Invalid archived report")
    return data
def merge_history(seed,live):
    reports={r["date"]:r for r in check_feed(seed)["reports"]}
    reports.update({r["date"]:r for r in check_feed(live)["reports"]})
    return sorted(reports.values(),key=lambda r:r["date"],reverse=True)
def run(profile,history):
    today=dt.datetime.now(TZ).date().isoformat()
    prior={j.get("id") for r in history if r["date"]!=today for j in r["jobs"]}
    coverage={"Portfolio":f"Experience and technical toolkit extracted from {PORTFOLIO}",
        "SEEK / LinkedIn / Indeed / Jora / Hatch / Wellfound / university portals":"Not queried: no configured authorised search API.",
        "Employer screening / work rights":"Not independently verified; review each listing."}
    tasks={company:lambda p=p,b=b,c=company:employer(p,b,c) for p,b,company in BOARDS}
    same_day=next((r for r in history if r["date"]==today and str(r.get("coverage",{}).get("Jobicy","")).startswith(("Retrieved","Reused"))),None)
    cached_jobicy=[]
    if same_day:
        cached_jobicy=[j for j in same_day["jobs"] if j.get("source")=="Jobicy"]
        coverage["Jobicy"]=f"Reused {len(cached_jobicy)} leads from today's earlier search (rate-limit protection; not re-checked)"
    else:
        tasks["Jobicy"]=jobicy
    if os.environ.get("ADZUNA_APP_ID") and os.environ.get("ADZUNA_APP_KEY"): tasks["Adzuna"]=adzuna
    else: coverage["Adzuna"]="Not configured: optional Australian search API credentials."
    candidates=[]; ok=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures={pool.submit(fn):name for name,fn in tasks.items()}
        for future in concurrent.futures.as_completed(futures):
            name=futures[future]
            try:
                rows=future.result();ok+=1
                coverage[name]=f"Retrieved {len(rows)} postings before location/role filters"
                candidates.extend(rows)
            except Exception as e:
                # Never print URLs/credentials or external response bodies.
                coverage[name]=f"Unavailable ({type(e).__name__})"
    jobs=list(cached_jobicy);seen={tuple(re.sub(r"\W","",j[k].lower()) for k in ("company","title","location")) for j in cached_jobicy}
    for j in sorted(candidates,key=lambda x:x["key"]):
        matched=match(j,profile,prior)
        if not matched: continue
        dedupe=tuple(re.sub(r"\W","",matched[k].lower()) for k in ("company","title","location"))
        if dedupe in seen: continue
        seen.add(dedupe);jobs.append(matched)
    jobs.sort(key=lambda j:(j["matchScore"] is not None,j["matchScore"] or -1,j["isNew"]),reverse=True)
    status="failed" if ok==0 else "partial" if ok<len(tasks) else "complete" if jobs else "no_matches"
    counts={r:sum(j["recommendation"]==r for j in jobs) for r in ("Apply now","Apply with practice")}
    summary=f"{len(jobs)} relevant leads; {ok}/{len(tasks)} freshly queried feeds responded. {counts['Apply now']} apply-now and {counts['Apply with practice']} practice-first suggestions. Portfolio-based heuristic, not a hiring prediction. Unqueried boards and eligibility checks remain outside this search."
    report={"date":today,"status":status,"summary":summary,"coverage":coverage,"jobs":jobs,"profile":profile}
    return {"schemaVersion":1,"reports":[report]+[r for r in history if r["date"]!=today][:29]}
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",default="_site/jobs.json");p.add_argument("--seed",default="jobs.json")
    p.add_argument("--history",help="Local archive for testing instead of live Pages archive")
    p.add_argument("--portfolio",help="Local portfolio HTML for testing")
    a=p.parse_args()
    seed=json.loads(Path(a.seed).read_text())
    live=json.loads(Path(a.history).read_text()) if a.history else fetch(HISTORY)
    profile=extract_profile(Path(a.portfolio).read_text() if a.portfolio else fetch(PORTFOLIO,False))
    result=run(profile,merge_history(seed,live))
    # Do not discard a successful report in the event that all live sources fail.
    if result["reports"][0]["status"]=="failed": raise SystemExit("All configured job sources failed; existing deployed feed preserved")
    path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    report=result["reports"][0]
    print(report["summary"])
    for name,status in report["coverage"].items(): print(f"{name}: {status}")
if __name__=="__main__": main()
