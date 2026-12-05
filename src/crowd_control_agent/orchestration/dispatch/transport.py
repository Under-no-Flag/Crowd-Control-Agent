"""Local subprocess and strict-host-key SSH transports for the same node RPC."""
import base64
import json
from pathlib import Path, PureWindowsPath
import shlex
import shutil
import subprocess

from . import agent


BOOTSTRAP = '''import json,sys,hashlib
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
e=json.load(sys.stdin.buffer)
source=e['source']; request=e['request']
ns={'__name__':'dispatch_node','__file__':'uninstalled'}
try:
 exec(source,ns)
 root=ns['owned_root'](request)
 path=root/'agents'/(hashlib.sha256(source.encode('utf8')).hexdigest()+'.py')
 if not path.exists(): path.write_text(source,encoding='utf8')
 if path.read_text(encoding='utf8')!=source: raise ValueError('Agent code changed')
 ns['__file__']=str(path)
 result=ns['rpc'](request)
 print(json.dumps({'ok':True,'value':result},ensure_ascii=False))
except Exception as exc:
 print(json.dumps({'ok':False,'error':str(exc)}))
 sys.exit(1)
'''


class Transport:
    def __init__(self, config, node):
        self.config, self.node = config, node

    def ssh_options(self, *, scp=False):
        n = self.node
        args = ["-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes", "-o", "StrictHostKeyChecking=yes",
                "-o", "ConnectTimeout=12", "-o", "ServerAliveInterval=10", "-o", "ServerAliveCountMax=3",
                "-i", n["identity_file"], "-P" if scp else "-p", str(n["port"])]
        if n.get("known_hosts_file"):
            args.extend(["-o", "UserKnownHostsFile=" + n["known_hosts_file"]])
        return args

    def endpoint(self):
        return self.node["user"] + "@" + self.node["host"]

    def rpc(self, action, **values):
        request = {"center_id": self.config["center_id"], "node": self.node, "action": action, **values}
        source = Path(agent.__file__).read_text(encoding="utf8")
        command = [self.node["python"], "-c", BOOTSTRAP]
        if self.node["transport"] == "ssh":
            if self.node["platform"] == "windows":
                # The remote default shell can be cmd.exe or PowerShell; use an encoded invocation.
                quoted = lambda x: "'" + x.replace("'", "''") + "'"
                script = "& " + " ".join(quoted(x) for x in command) + "; exit $LASTEXITCODE"
                remote = "powershell.exe -NoLogo -NoProfile -NonInteractive -EncodedCommand " + base64.b64encode(script.encode("utf-16le")).decode()
            else:
                remote = " ".join(shlex.quote(x) for x in command)
            command = ["ssh", *self.ssh_options(), self.endpoint(), remote]
        result = subprocess.run(command, input=json.dumps({"source": source, "request": request}, ensure_ascii=False).encode("utf8"),
                                capture_output=True, timeout=90)
        try:
            answer = json.loads(result.stdout)
        except ValueError as exc:
            raise RuntimeError("Node transport failed: " + result.stderr.decode("utf8", errors="replace")[-2000:]) from exc
        if result.returncode or not answer.get("ok"):
            raise RuntimeError(answer.get("error", "Node transport failed"))
        return answer["value"]

    def remote_path(self, suffix):
        root = self.node["work_root"]
        if self.node["platform"] == "windows":
            return PureWindowsPath(root).as_posix() + "/" + suffix
        return root.rstrip("/") + "/" + suffix

    def upload(self, source, task_id, archive_sha256):
        target = self.remote_path("incoming/" + task_id + ".zip.part")
        if self.node["transport"] == "local":
            shutil.copyfile(source, target)
        else:
            self.copy(str(source), self.endpoint() + ":" + target)
        return self.rpc("install", task_id=task_id, archive_sha256=archive_sha256)

    def download(self, task_id, destination):
        source = self.remote_path("jobs/" + task_id + "/result.zip")
        if self.node["transport"] == "local":
            shutil.copyfile(source, destination)
        else:
            self.copy(self.endpoint() + ":" + source, str(destination))

    def copy(self, source, target):
        result = subprocess.run(["scp", *self.ssh_options(scp=True), source, target], capture_output=True, timeout=900)
        if result.returncode:
            raise RuntimeError("File transfer failed: " + result.stderr.decode("utf8", errors="replace")[-2000:])
