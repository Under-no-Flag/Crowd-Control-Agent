"""Local subprocess and strict-host-key SSH transports for the same node RPC."""
import base64
import json
import os
from pathlib import Path, PureWindowsPath
import shlex
import shutil
import subprocess
import time
from contextlib import contextmanager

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

    def uses_password(self):
        default = "password" if any(self.node.get(k) for k in ("password", "password_env", "password_file")) else "key"
        return self.node.get("auth_method", default) == "password"

    def password(self):
        n = self.node
        if n.get("password_env"):
            value = os.environ.get(n["password_env"])
        elif n.get("password_file"):
            value = Path(n["password_file"]).read_text(encoding="utf8").rstrip("\r\n")
        else:
            value = n.get("password")
        if not value:
            raise ValueError("Configured SSH password source is empty or unavailable")
        return value

    @contextmanager
    def password_client(self):
        try:
            import paramiko
        except ImportError as exc:
            raise RuntimeError("Password SSH requires pip install -e .[dispatch]") from exc
        client = paramiko.SSHClient()
        known = Path(self.node.get("known_hosts_file") or Path.home() / ".ssh/known_hosts")
        if not known.is_file():
            raise RuntimeError("SSH known_hosts is missing; enroll the node host key first")
        client.load_host_keys(str(known))
        client.set_missing_host_key_policy(paramiko.RejectPolicy())
        try:
            client.connect(self.node["host"], port=self.node["port"], username=self.node["user"],
                           password=self.password(), look_for_keys=False, allow_agent=False,
                           timeout=15, banner_timeout=20, auth_timeout=20)
            client.get_transport().set_keepalive(15)
            yield client
        finally:
            client.close()

    def command(self, command):
        if self.node["platform"] == "windows":
            quoted = lambda x: "'" + x.replace("'", "''") + "'"
            script = "& " + " ".join(quoted(x) for x in command) + "; exit $LASTEXITCODE"
            return "powershell.exe -NoLogo -NoProfile -NonInteractive -EncodedCommand " + base64.b64encode(script.encode("utf-16le")).decode()
        return " ".join(shlex.quote(x) for x in command)

    def run_remote(self, command, data=b"", timeout=90):
        """Raw remote execution also used by node setup; credentials never enter argv/stdin."""
        if not self.uses_password():
            return subprocess.run(["ssh", *self.ssh_options(), self.endpoint(), command], input=data,
                                  capture_output=True, timeout=timeout)
        with self.password_client() as client:
            channel = client.get_transport().open_session(timeout=15)
            try:
                channel.settimeout(timeout)
                channel.exec_command(command)
                if data:
                    channel.sendall(data)
                channel.shutdown_write()
                out, err = bytearray(), bytearray()
                deadline = time.monotonic() + timeout
                while True:
                    while channel.recv_ready():
                        out.extend(channel.recv(65536))
                    while channel.recv_stderr_ready():
                        err.extend(channel.recv_stderr(65536))
                    if channel.exit_status_ready() and not channel.recv_ready() and not channel.recv_stderr_ready():
                        break
                    if time.monotonic() > deadline:
                        raise TimeoutError("SSH command timed out; remote execution may continue")
                    time.sleep(0.02)
                return subprocess.CompletedProcess(["ssh", self.node["id"]], channel.recv_exit_status(), bytes(out), bytes(err))
            finally:
                channel.close()

    def rpc(self, action, **values):
        public_node = {k: v for k, v in self.node.items() if k not in {"password", "password_env", "password_file", "identity_file", "known_hosts_file"}}
        request = {"center_id": self.config["center_id"], "node": public_node, "action": action, **values}
        source = Path(agent.__file__).read_text(encoding="utf8")
        command = [self.node["python"], "-c", BOOTSTRAP]
        data = json.dumps({"source": source, "request": request}, ensure_ascii=False).encode("utf8")
        if self.node["transport"] == "ssh":
            result = self.run_remote(self.command(command), data)
        else:
            result = subprocess.run(command, input=data, capture_output=True, timeout=90)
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
        elif self.uses_password():
            with self.password_client() as client, client.open_sftp() as sftp:
                sftp.get_channel().settimeout(900)
                sftp.put(str(source), target)
        else:
            self.copy(str(source), self.endpoint() + ":" + target)
        return self.rpc("install", task_id=task_id, archive_sha256=archive_sha256)

    def download(self, task_id, destination):
        source = self.remote_path("jobs/" + task_id + "/result.zip")
        if self.node["transport"] == "local":
            shutil.copyfile(source, destination)
        elif self.uses_password():
            with self.password_client() as client, client.open_sftp() as sftp:
                sftp.get_channel().settimeout(900)
                sftp.get(source, str(destination))
        else:
            self.copy(self.endpoint() + ":" + source, str(destination))

    def copy(self, source, target):
        result = subprocess.run(["scp", *self.ssh_options(scp=True), source, target], capture_output=True, timeout=900)
        if result.returncode:
            raise RuntimeError("File transfer failed: " + result.stderr.decode("utf8", errors="replace")[-2000:])
