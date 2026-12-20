"""Initialize a fresh loopback-only lab server and run SonarScanner for Maven."""
import base64
import json
import os
from pathlib import Path
import secrets
import subprocess
import time
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import URLError

HOST = "http://127.0.0.1:9000"
KEY = "mon-app-qualite"
CI = os.getenv("GITHUB_ACTIONS") == "true"
state = Path(os.environ["RUNNER_TEMP"] if CI else ".") / ".local-sonar.json"


def request(path, data=None, password=None, token=None):
    req = Request(HOST + "/api/" + path,
                  data=urlencode(data).encode() if data is not None else None)
    if password:
        auth = base64.b64encode(("admin:" + password).encode()).decode()
        req.add_header("Authorization", "Basic " + auth)
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urlopen(req, timeout=15) as response:
        return json.loads(response.read() or b"{}")


def lab_profile(password):
    """Add the exercise rules to a project-specific copy of the Java profile."""
    profiles = request("qualityprofiles/search?language=java", password=password)["profiles"]
    default = next(profile for profile in profiles if profile["isDefault"])
    name = "Lab7 Java"
    try:
        profile = request("qualityprofiles/copy", {"fromKey": default["key"], "toName": name},
                          password=password)
        for key in ["java:S1481", "java:S106", "java:S6437", "java:S2068", "java:S1144"]:
            try:
                request("qualityprofiles/activate_rule", {"key": profile["key"], "rule": key},
                        password=password)
                print("Activated: " + key)
            except URLError as error:
                print("Unavailable: " + key + " " + str(error))
        request("qualityprofiles/add_project", dict(language="java", project=KEY,
                qualityProfile=name), password=password)
    except URLError as error:
        print("::warning::Using the default profile. " + str(error))


def initialize():
    password = secrets.token_urlsafe(24) + "Az9!"
    request("users/change_password", dict(login="admin", previousPassword="admin",
                                          password=password), password="admin")
    if not CI:
        state.write_text(json.dumps(dict(password=password)))
    request("projects/create", dict(project=KEY, name="Mon Application Qualit\u00e9",
                                    mainBranch="main"), password=password)
    lab_profile(password)
    token = request("user_tokens/generate", dict(name="lab7-analysis",
                    type="PROJECT_ANALYSIS_TOKEN", projectKey=KEY), password=password)["token"]
    if CI:
        print("::add-mask::" + token, flush=True)
    state.write_text(json.dumps(dict(password=password, token=token)))
    return dict(password=password, token=token)


for attempt in range(120):
    try:
        if request("system/status")["status"] == "UP":
            break
    except (URLError, TimeoutError, ConnectionError):
        pass
    time.sleep(3)
else:
    raise SystemExit("SonarQube unavailable")

auth = initialize() if not state.exists() else json.loads(state.read_text())
if CI:
    print("::add-mask::" + auth["token"], flush=True)
mvn = "mvn.cmd" if os.name == "nt" else "mvn"
subprocess.run([mvn, "-B", "-ntp", "org.sonarsource.scanner.maven:sonar-maven-plugin:5.2.0.4988:sonar"],
               env=dict(os.environ, SONAR_HOST_URL=HOST, SONAR_TOKEN=auth["token"]), check=True)
properties = dict(line.split("=", 1) for line in Path("target/sonar/report-task.txt").read_text().splitlines())
for attempt in range(120):
    task = request("ce/task?id=" + properties["ceTaskId"], password=auth["password"])["task"]
    if task["status"] not in ("PENDING", "IN_PROGRESS"):
        break
    time.sleep(2)
if task["status"] != "SUCCESS":
    raise SystemExit("Analysis " + task["status"])
def read(path):
    return request(path, password=auth["password"])

gate = read("qualitygates/project_status?projectKey=" + KEY)["projectStatus"]
metrics = read("measures/component?component=" + KEY + "&metricKeys=coverage,bugs,vulnerabilities,code_smells,security_hotspots,duplicated_lines_density")
issues = read("issues/search?ps=500&resolved=false&componentKeys=" + KEY)["issues"]
report = dict(gate=gate["status"], measures={v["metric"]: v.get("value") for v in metrics["component"]["measures"]},
              issues=[dict(rule=i["rule"], message=i["message"]) for i in issues])
output = json.dumps(report, indent=2)
Path("target/quality.json").write_text(output)
print(output)
if CI:
    print("::notice title=SonarQube::" + json.dumps([report["gate"], report["measures"], sorted({i["rule"] for i in report["issues"]})]))

if CI:
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
        summary.write("## SonarQube\n\n```json\n" + output + "\n```\n")

if "--snapshot" not in sys.argv:
    if gate["status"] != "OK":
        raise SystemExit("Quality Gate failed")
    if float(report["measures"]["coverage"]) <= 80:
        raise SystemExit("Lab requirement: coverage must exceed 80%")
    if float(report["measures"]["duplicated_lines_density"]) >= 3:
        raise SystemExit("Lab requirement: duplication must stay below 3%")
    if any(i.get("type") in ("BUG", "VULNERABILITY") and
           i.get("severity") in ("BLOCKER", "CRITICAL") for i in issues):
        raise SystemExit("Critical or blocker issue")
