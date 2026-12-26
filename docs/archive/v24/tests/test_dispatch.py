"""Check scoped dispatch validation in a disposable project."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

SENSITIVE_PATHS = (
    ".env", ".env.production", "nested/.env", "nested/.env.production",
    ".git/config", "nested/.git/config", ".ssh/id_rsa", "nested/.ssh/id_rsa",
    ".aws/credentials", "nested/.aws/credentials",
    ".azure/accessTokens.json", "nested/.azure/accessTokens.json",
    ".config/gcloud/credentials.db", "nested/.config/gcloud/credentials.db",
    ".gnupg/private-keys-v1.d", "nested/.gnupg/private-keys-v1.d",
    ".docker/config.json", "nested/.docker/config.json",
    ".kube/config", "nested/.kube/config",
    "secrets/app.json", "nested/secrets/app.json",
    "credential-store", "nested/credential-store",
    "client-secret.txt", "nested/client-secret.txt",
    "api_token.json", "nested/api_token.json", "service-account.json",
    "nested/oauth.json", ".token", "nested/client.credentials",
    "id_rsa", "nested/id_rsa-prod", "id_ed25519", "nested/id_ed25519_sk",
    "id_ecdsa", "nested/id_ecdsa_sk", "id_dsa", "nested/id_dsa_sk",
    "kubeconfig", "nested/kubeconfig-prod", "nested/.kube/config",
    "server.pem", "nested/server.pem", "private.key", "nested/private.key",
    "identity.p12", "nested/identity.p12", "identity.pfx", "nested/identity.pfx",
    ".npmrc", "nested/.npmrc", ".pypirc", "nested/.pypirc",
    ".netrc", "nested/.netrc",
    ".config/gh/hosts.yml", "nested/.config/gh/hosts.yml",
    ".config/helm/registry/config.json", "nested/.config/helm/registry/config.json",
    ".config/containers/auth.json", "nested/.config/containers/auth.json",
    "client.crt", "nested/client.crt", "server.cer", "nested/server.cer",
    "truststore.jks", "nested/truststore.jks", "identity.p8", "nested/identity.p8",
    "vault-token", "nested/vault-token", ".vault-token", "nested/.vault-token",
    "authorized_keys", "nested/authorized_keys",
    "known_hosts", "nested/known_hosts",
    ".secret", "nested/.secret", ".api_token", "nested/.api_token",
    "app.secret.json", "nested/app_secret.json", "my-api-token.txt",
    "nested/client.oauth.json", ".service-account.json",
    "client.secret.json", "nested/client.secret.json",
    "nested/service-account-prod.json",
    "oauth-client.json", "nested/client_credentials.json",
    "server.pem", "nested/server.key", "nested/identity.p12",
    "nested/identity.pfx", "nested/client.crt", "nested/server.cer",
    "nested/truststore.jks", "nested/identity.p8",
    "nested/.config/app.json", "nested/.aws/profile",
    ".config/app.json", "nested/.config/app.json",
)


@unittest.skipUnless(shutil.which("node"), "Node is unavailable for standalone JS unit tests")
class DispatchTests(unittest.TestCase):
    def test_scope_and_task_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "scripts").mkdir()
            (project / "config").mkdir()
            (project / ".opencode/tasks").mkdir(parents=True)
            shutil.copy2(ROOT / "scripts/v23_dispatch.mjs", project / "scripts/v23_dispatch.mjs")
            shutil.copy2(ROOT / "config/team.json", project / "config/team.json")
            ledger = project / ".opencode/tasks/ledger.json"
            task = {"status": "active", "owner": "coder", "role_fit": "General implementation",
                    "files": ["src/assigned.py"], "checks": ["Verify"], "depends": []}
            ledger.write_text(json.dumps({"version": 1, "tasks": {"T1": task}}), encoding="utf-8")
            script = """
import assert from 'node:assert/strict';
import {scopeFile, loadTask, checkEdit, checkRead} from './scripts/v23_dispatch.mjs';
const {files} = loadTask('T1');
assert.equal(files.length, 1);
assert.equal(checkEdit(['src/assigned.py'], files), true);
assert.equal(checkEdit(['src/other.py'], files), false);
for (const p of %s) {
  assert.equal(checkRead([p]), false, `sensitive read allowed: ${p}`);
  assert.throws(() => scopeFile(p), `sensitive task path accepted: ${p}`);
}
assert.equal(checkRead(['src/assigned.py']), true, 'normal project file read was denied');
assert.equal(checkRead(['README.md']), true, 'normal project file read was denied');
for (const p of ['tokenizer.ts', 'secretary-handbook.md', 'auth.json', 'registry.json',
                  'nested/auth.json', 'nested/registry.json', 'nested/service-tokenizer.ts',
                  'nested/secretary-handbook.md', 'nested/mysecretary.md',
                  'nested/authors.json', 'nested/registry-notes.json']) {
  assert.equal(checkRead([p]), true, `ordinary file was overblocked: ${p}`);
}
// Helper-level checks, not live OpenCode permission-engine probes.
for (const p of ['../outside', '/outside', 'src/*.py', 'api-token.txt', 'credentials.json', 'secret.txt', 'src/../x']) {
  assert.throws(() => scopeFile(p), p);
}
assert.throws(() => loadTask('../T1'));
""" % json.dumps(SENSITIVE_PATHS)
            result = subprocess.run(["node", "--input-type=module", "-e", script], cwd=project,
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            task["status"] = "queued"
            ledger.write_text(json.dumps({"version": 1, "tasks": {"T1": task}}), encoding="utf-8")
            result = subprocess.run(["node", "--input-type=module", "-e",
                                     "import {loadTask} from './scripts/v23_dispatch.mjs'; loadTask('T1')"],
                                    cwd=project, capture_output=True, text=True, check=False)
            self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
