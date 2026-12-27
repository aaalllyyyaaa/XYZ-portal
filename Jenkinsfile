pipeline {
    agent { label 'xyz-ci' }

    stages {
        stage('install dependencies') {
            when {
                changeRequest target: 'develop'
            }
            steps {
                sh '''
                    python3 -m venv --clear .venv
                    .venv/bin/python -m pip install -r requirements-dev.txt
                '''
            }
        }

        stage('static analysis') {
            when {
                changeRequest target: 'develop'
            }
            steps {
                sh '.venv/bin/ruff check .'
            }
        }

        stage('dependency scan') {
            when {
                changeRequest target: 'develop'
            }
            steps {
                sh '''
                    mkdir -p dependencies
                    .venv/bin/python -m pip freeze > dependencies/requirements.txt
                    trivy fs --scanners vuln --severity HIGH,CRITICAL --exit-code 1 dependencies
                '''
            }
        }

        stage('unit tests and coverage') {
            when {
                changeRequest target: 'develop'
            }
            steps {
                sh '.venv/bin/python -m pytest -v schedule/test_duration.py --cov=schedule.duration'
            }
        }

        stage('build image') {
            when {
                branch 'develop'
            }
            steps {
                sh 'docker buildx build --builder builder --output type=docker,dest=portal.tar .'
            }
        }

        stage('image scan') {
            when {
                branch 'develop'
            }
            steps {
                sh '''
                    trivy image --input portal.tar --scanners vuln --severity HIGH
                    trivy image --input portal.tar --scanners vuln --severity CRITICAL --exit-code 1
                    trivy image --input portal.tar --scanners vuln --severity HIGH --ignore-unfixed --exit-code 1
                '''
            }
        }

        stage('publish image') {
            when {
                branch 'develop'
            }
            environment {
                GHCR = credentials('ghcr')
            }
            steps {
                sh '''
                    set +x
                    auth_dir=$(mktemp -d)
                    trap 'rm -rf "$auth_dir"' EXIT
                    export REGISTRY_AUTH_FILE="$auth_dir/auth.json"

                    echo "$GHCR_PSW" | skopeo login ghcr.io -u "$GHCR_USR" --password-stdin
                    skopeo copy docker-archive:portal.tar "docker://ghcr.io/$GHCR_USR/portal:$GIT_COMMIT"
                '''
            }
        }
    }
}
