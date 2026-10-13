pipeline {
    agent { label 'docker' }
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
                sh 'rm -f test-results.xml'
                script {
                    env.CI_SUFFIX = env.BUILD_TAG.toLowerCase().replaceAll('[^a-z0-9_.-]', '-').take(100)
                    env.CI_IMAGE = "paperscope:${env.CI_SUFFIX}"
                    env.CI_FRONTEND_IMAGE = "paperscope-frontend:${env.CI_SUFFIX}"
                    env.CI_TEST_IMAGE = "paperscope-test:${env.CI_SUFFIX}"
                    env.CI_TEST_CONTAINER = "${env.CI_SUFFIX}-tests"
                    env.CI_SMOKE_CONTAINER = "${env.CI_SUFFIX}-smoke"
                }
            }
        }
        stage('Validate frontend & Compose') {
            steps {
                // Node runs inside the build stage; no agent install or workspace bind mount.
                // Only allowlisted source files enter Docker. No production .env is read.
                sh '''
                    docker build --target frontend-check -t "$CI_FRONTEND_IMAGE" .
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
    }
    post {
        always {
            script {
                if (fileExists('test-results.xml')) {
                    junit testResults: 'test-results.xml'
                } else {
                    echo 'No JUnit report was produced; the test stage did not complete.'
                }
            }
            sh '''
                if [ -n "${CI_TEST_CONTAINER:-}" ]; then docker rm -f "$CI_TEST_CONTAINER" >/dev/null 2>&1 || true; fi
                if [ -n "${CI_SMOKE_CONTAINER:-}" ]; then docker rm -f "$CI_SMOKE_CONTAINER" >/dev/null 2>&1 || true; fi
                if [ -n "${CI_FRONTEND_IMAGE:-}" ]; then docker image rm "$CI_FRONTEND_IMAGE" >/dev/null 2>&1 || true; fi
                if [ -n "${CI_TEST_IMAGE:-}" ]; then docker image rm "$CI_TEST_IMAGE" >/dev/null 2>&1 || true; fi
            '''
        }
        success {
            echo "Validated image: ${env.CI_IMAGE}. Deploy using the documented Compose workflow."
        }
    }
}
