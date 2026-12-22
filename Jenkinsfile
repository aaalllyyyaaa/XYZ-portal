pipeline {
    agent { label 'xyz-ci' }

    stages {
        stage('Install dependencies') {
            steps {
                sh '''
                    python3 -m venv --clear .venv
                    .venv/bin/python -m pip install -r requirements-dev.txt
                '''
            }
        }

        stage('Static analysis') {
            steps {
                sh '.venv/bin/ruff check .'
            }
        }

        stage('Dependency scan') {
            steps {
                sh '''
                    mkdir -p dependencies
                    .venv/bin/python -m pip freeze > dependencies/requirements.txt
                    trivy fs --scanners vuln --severity HIGH,CRITICAL --exit-code 1 dependencies
                '''
            }
        }

        stage('Unit tests and coverage') {
            steps {
                sh '.venv/bin/python -m pytest -v schedule/test_duration.py --cov=schedule.duration'
            }
        }
    }
}
