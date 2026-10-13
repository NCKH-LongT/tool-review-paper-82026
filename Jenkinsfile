pipeline {
    agent { label 'docker' }
    parameters {
        booleanParam(name: 'DEPLOY_PRODUCTION', defaultValue: false,
            description: 'Deploy this validated build to review.paperlens.uk. Leave off for staging verification.')
    }
    options {
        timestamps()
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                script {
                    env.CI_SUFFIX = env.BUILD_TAG.toLowerCase().replaceAll('[^a-z0-9_.-]', '-').take(100)
                    env.CI_IMAGE = "paperscope:${env.CI_SUFFIX}"
                    env.CI_TEST_IMAGE = "paperscope-test:${env.CI_SUFFIX}"
                    env.CI_TEST_CONTAINER = "${env.CI_SUFFIX}-tests"
                    env.CI_SMOKE_CONTAINER = "${env.CI_SUFFIX}-smoke"
                }
            }
        }
        stage('Validate frontend & Compose') {
            steps {
                // The agent needs Node.js 22+ and Docker Compose. No production .env is read.
                sh '''
                    node --check app/static/app.js
                    node --check app/static/accounts.js
                    node --check app/static/review-types.js
                    node --check app/static/formats.js
                    node --check app/static/storage.js
                    node --check app/static/admin.js
                    node --check app/static/ai-tools.js
                    python3 scripts/check_compose.py
                '''
            }
        }
        stage('Test') {
            steps {
                sh 'docker build --target test -t "$CI_TEST_IMAGE" .'
                script {
                    sh 'docker create --name "$CI_TEST_CONTAINER" "$CI_TEST_IMAGE" python -m pytest -q -p no:cacheprovider --junitxml=/tmp/results.xml'
                    int code = sh(script: 'docker start -a "$CI_TEST_CONTAINER"', returnStatus: true)
                    sh 'docker cp "$CI_TEST_CONTAINER:/tmp/results.xml" test-results.xml'
                    if (code != 0) { error('Python tests failed') }
                }
            }
        }
        stage('Build runtime') {
            steps { sh 'docker build --target runtime -t "$CI_IMAGE" .' }
        }
        stage('Smoke test') {
            steps {
                // Disposable writable data and no credentials, host ports, or persistent production volumes.
                sh '''
                    docker run -d --name "$CI_SMOKE_CONTAINER" --read-only \
                      --tmpfs /tmp --tmpfs /app/data:uid=10001,gid=10001 \
                      --tmpfs /app/outputs:uid=10001,gid=10001 \
                      -e APP_ENV=development -e APP_BASE_URL=http://localhost:8000 \
                      "$CI_IMAGE"
                    python3 scripts/wait_container.py "$CI_SMOKE_CONTAINER"
                '''
            }
        }
        stage('Deploy production') {
            when { expression { params.DEPLOY_PRODUCTION } }
            steps {
                withCredentials([
                    usernamePassword(credentialsId: 'paperlens-github',
                        usernameVariable: 'PAPERLENS_GITHUB_USER',
                        passwordVariable: 'PAPERLENS_GITHUB_TOKEN'),
                    file(credentialsId: 'paperlens-production-env',
                        variable: 'PAPERLENS_ENV_FILE')
                ]) {
                    sh '''set +x
set -eu
python3 - <<\'PAPERLENS_PY\'
import base64
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request

PROJECT = \'paperlens-production\'
NETWORK = \'nginx-network\'
ALIAS = \'paperlens-production-app\'
ORIGIN = \'https://review.paperlens.uk\'

def fail(message):
    raise SystemExit(message)

def run(args, env=None):
    result = subprocess.run(args, env=env, capture_output=True, text=True)
    if result.returncode:
        # Compose errors can contain values from a secret file: do not echo them.
        fail(\'Command failed: \' + \' \'.join(args[:3]) + \'. Secret-bearing output suppressed.\')
    return result.stdout

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def get_variable(name):
    url = \'https://api.github.com/repos/NCKH-LongT/tool-review-paper-82026/actions/variables/\' + name
    request = urllib.request.Request(url, headers={
        \'Authorization\': \'Bearer \' + os.environ[\'PAPERLENS_GITHUB_TOKEN\'],
        \'Accept\': \'application/vnd.github+json\',
        \'X-GitHub-Api-Version\': \'2022-11-28\',
        \'User-Agent\': \'paperlens-jenkins\',
    })
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=30) as response:
            value = json.load(response)[\'value\']
    except urllib.error.HTTPError as exc:
        fail(\'Cannot read GitHub Variable \' + name + \': HTTP \' + str(exc.code) + \'. Check token approval and Variables: Read.\')
    except (OSError, ValueError, KeyError):
        fail(\'Cannot read GitHub Variable \' + name + \'. Check connectivity and variable configuration.\')
    if not isinstance(value, str):
        fail(\'Invalid GitHub Variable: \' + name)
    return value.strip()

def merge_env(source, values):
    # Preserve original quoting and secret values; only replace controlled keys.
    source = source.removeprefix(\'\\ufeff\')
    pattern = re.compile(r\'^\\s*(?:export\\s+)?([A-Za-z_][A-Za-z0-9_]*)\\s*=\')
    lines = []
    for line in source.splitlines():
        match = pattern.match(line)
        if match and match[1] in values:
            # These controlled settings must be ordinary single-line values.
            rhs = line[match.end():].strip()
            if rhs.startswith((\'"\', "\'")) and not re.fullmatch(r"([\'\\"]).*\\1\\s*(?:#.*)?", rhs):
                fail(\'Use a single-line value for \' + match[1] + \' in the Secret file.\')
            continue
        lines.append(line)
    return \'\\n\'.join(lines) + \'\\n\' + \'\'.join(k + \'=\' + v + \'\\n\' for k, v in values.items())

def validate_app(config, image, port):
    app = config[\'services\'][\'app\']
    env = app.get(\'environment\', {})
    for key, expected in [(\'APP_BASE_URL\', ORIGIN), (\'APP_ENV\', \'production\'),
                          (\'REVIEW_APP_HOST\', \'0.0.0.0\'), (\'REVIEW_APP_PORT\', \'8000\')]:
        if str(env.get(key, \'\')) != expected:
            fail(\'Unexpected production setting: \' + key)
    key = env.get(\'APP_ENCRYPTION_KEY\', \'\')
    try:
        decoded = base64.b64decode(key, altchars=b\'-_\', validate=True)
        if len(decoded) != 32:
            raise ValueError()
    except (ValueError, TypeError):
        fail(\'APP_ENCRYPTION_KEY must be a valid Fernet key; preserve an existing data encryption key.\')
    if not env.get(\'GOOGLE_CLIENT_ID\'):
        fail(\'GOOGLE_CLIENT_ID is missing from the Secret file.\')
    if not (env.get(\'ADMIN_EMAILS\') or env.get(\'ADMIN_GOOGLE_SUBS\')):
        fail(\'Configure ADMIN_EMAILS or ADMIN_GOOGLE_SUBS for the first administrator login.\')
    if env.get(\'SYSTEM_DRIVE_CREDENTIALS_FILE\'):
        fail(\'Google Drive JSON requires a separate credential mount. Configure that before using this base deployment.\')
    if app.get(\'image\') != image:
        fail(\'Compose must deploy the image built by this run.\')
    ports = app.get(\'ports\', [])
    if len(ports) != 1 or str(ports[0].get(\'published\')) != port or ports[0].get(\'host_ip\') != \'127.0.0.1\' or int(ports[0][\'target\']) != 8000:
        fail(\'Expected loopback host port mapped to application port 8000.\')
    networks = config.get(\'networks\', {})
    if not any(networks.get(k, {}).get(\'name\') == NETWORK and ALIAS in (v or {}).get(\'aliases\', []) for k, v in app.get(\'networks\', {}).items()):
        fail(\'Add nginx-network and alias paperlens-production-app to docker-compose.yml first.\')

def main():
    os.umask(0o077)
    image = os.environ[\'CI_IMAGE\']
    values = {key: get_variable(key) for key in (\'APP_BASE_URL\', \'APP_ENV\', \'PAPERSCOPE_PORT\')}
    if values[\'APP_BASE_URL\'] != ORIGIN or values[\'APP_ENV\'] != \'production\':
        fail(\'GitHub Variables must set the production URL and APP_ENV=production.\')
    port = values[\'PAPERSCOPE_PORT\']
    if not re.fullmatch(r\'[0-9]{4,5}\', port) or not 1024 <= int(port) <= 65535:
        fail(\'PAPERSCOPE_PORT must be between 1024 and 65535.\')
    values.update(PAPERSCOPE_IMAGE=image, PAPERSCOPE_BIND_IP=\'127.0.0.1\')
    source = Path(os.environ[\'PAPERLENS_ENV_FILE\']).read_text(encoding=\'utf-8-sig\')
    # Avoid inherited shell variables overriding the Secret file during interpolation.
    keys = set(re.findall(r\'^\\s*(?:export\\s+)?([A-Za-z_][A-Za-z0-9_]*)\\s*=\', source, re.M))
    forbidden = keys | set(values) | {\'PAPERLENS_GITHUB_TOKEN\', \'PAPERLENS_ENV_FILE\', \'PAPERLENS_GITHUB_USER\'}
    child_env = {k: v for k, v in os.environ.items() if k not in forbidden and not k.startswith(\'COMPOSE_\')}
    run([\'docker\', \'network\', \'inspect\', NETWORK, \'--format\', \'{{.Name}}\'], child_env)
    run([\'docker\', \'image\', \'inspect\', image, \'--format\', \'{{.Id}}\'], child_env)
    for cid in run([\'docker\', \'ps\', \'-q\'], child_env).split():
        info = json.loads(run([\'docker\', \'inspect\', cid, \'--format\', \'{{json .HostConfig.PortBindings}}\'], child_env)) or {}
        owner = run([\'docker\', \'inspect\', cid, \'--format\', \'{{index .Config.Labels "com.docker.compose.project"}}\'], child_env).strip()
        if owner != PROJECT and any(p.get(\'HostPort\') == port for entries in info.values() for p in entries or []):
            fail(\'Selected host port is already used by another Docker project. No deployment made.\')
    # Outside Jenkins workspace; never archived or copied into the build context.
    with tempfile.TemporaryDirectory(prefix=\'paperlens-production-\') as folder:
        root = Path(folder)
        shutil.copyfile(\'docker-compose.yml\', root / \'docker-compose.yml\')
        (root / \'.env\').write_text(merge_env(source, values), encoding=\'utf-8\')
        compose = [\'docker\', \'compose\', \'--project-name\', PROJECT,
                   \'--project-directory\', str(root), \'--env-file\', str(root / \'.env\'),
                   \'-f\', str(root / \'docker-compose.yml\')]
        config = json.loads(run(compose + [\'config\', \'--format\', \'json\'], child_env))
        validate_app(config, image, port)
        print(\'Production configuration validated. Starting \' + image, flush=True)
        # No rebuild, no image pull, no volume deletion, no unrelated orphan removal.
        result = subprocess.run(compose + [\'up\', \'-d\', \'--no-build\', \'--pull\', \'never\', \'--wait\', \'--wait-timeout\', \'180\', \'app\'], env=child_env, capture_output=True, text=True)
        if result.returncode:
            fail(\'Production startup failed. Existing volumes retained; no automatic rollback. Inspect container state on the server without sharing secrets.\')
        print(\'Production container healthy: \' + image, flush=True)
        print(\'Nginx upstream: http://\' + ALIAS + \':8000\', flush=True)

if __name__ == \'__main__\':
    main()

PAPERLENS_PY
'''
                }
            }
        }
    }
    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results.xml'
            sh '''
                if [ -n "${CI_TEST_CONTAINER:-}" ]; then docker rm -f "$CI_TEST_CONTAINER" >/dev/null 2>&1 || true; fi
                if [ -n "${CI_SMOKE_CONTAINER:-}" ]; then docker rm -f "$CI_SMOKE_CONTAINER" >/dev/null 2>&1 || true; fi
                if [ -n "${CI_TEST_IMAGE:-}" ]; then docker image rm "$CI_TEST_IMAGE" >/dev/null 2>&1 || true; fi
            '''
        }
        success {
            script {
                if (params.DEPLOY_PRODUCTION) {
                    echo "Production deployed: ${env.CI_IMAGE}. Check https://review.paperlens.uk."
                } else {
                    echo "Validated staging image: ${env.CI_IMAGE}. Production deployment was not requested."
                }
            }
        }
    }
}
