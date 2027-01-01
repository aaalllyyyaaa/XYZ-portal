pipeline {
    agent none

    options {
        disableConcurrentBuilds()
        disableRestartFromStage()
    }

    environment {
        APP_IMAGE = 'ghcr.io/aaalllyyyaaa/portal'
    }

    stages {
        stage('automated steps') {
            when {
                beforeAgent true
                anyOf {
                    changeRequest target: 'develop'
                    branch 'develop'
                }
            }
            agent { label 'xyz-ci' }

            stages {
                stage('install dependencies') {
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
                        sh '.venv/bin/python -m pytest -v tests/test_duration.py --cov=schedule.duration'
                    }
                }

                stage('build image') {
                    when {
                        branch 'develop'
                    }
                    steps {
                        sh 'docker build -t "$APP_IMAGE:$GIT_COMMIT" .'
                    }
                }

                stage('image scan') {
                    when {
                        branch 'develop'
                    }
                    steps {
                        sh '''
                            trivy image --image-src docker --scanners vuln --severity HIGH "$APP_IMAGE:$GIT_COMMIT"
                            trivy image --image-src docker --scanners vuln --severity CRITICAL --exit-code 1 "$APP_IMAGE:$GIT_COMMIT"
                            trivy image --image-src docker --scanners vuln --severity HIGH --ignore-unfixed --exit-code 1 "$APP_IMAGE:$GIT_COMMIT"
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
                            export DOCKER_CONFIG="$auth_dir"

                            echo "$GHCR_PSW" | docker login ghcr.io -u "$GHCR_USR" --password-stdin
                            docker push "$APP_IMAGE:$GIT_COMMIT"
                        '''
                    }
                }

                stage('deploy to staging') {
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
                            export DOCKER_CONFIG="$auth_dir"
                            export APP_VERSION="$GIT_COMMIT"

                            echo "$GHCR_PSW" | docker login ghcr.io -u "$GHCR_USR" --password-stdin
                            docker pull "$APP_IMAGE:$APP_VERSION"

                            staging_compose() {
                                docker compose -p staging --env-file "$HOME/xyz-staging.env" -f compose.yaml -f compose.deploy.yaml "$@"
                            }

                            staging_compose up -d --wait db
                            staging_compose run --rm --no-deps web python manage.py migrate --noinput
                            staging_compose up -d web nginx
                        '''
                    }
                }

                stage('smoke test') {
                    when {
                        branch 'develop'
                    }
                    steps {
                        sh '.venv/bin/python -m pytest -v tests/test_staging.py::test_smoke'
                    }
                }

                stage('integration test') {
                    when {
                        branch 'develop'
                    }
                    steps {
                        sh '.venv/bin/python -m pytest -v tests/test_staging.py::test_integration'
                        script {
                            env.STAGING_COMMIT = env.GIT_COMMIT
                        }
                    }
                }
            }
        }

        stage('manual qa') {
            when {
                branch 'develop'
            }
            steps {
                script {
                    def qaUser = input(
                        message: "Have functional and regression tests passed on staging for ${env.STAGING_COMMIT}?",
                        ok: 'Confirm QA',
                        submitterParameter: 'QA_USER'
                    )
                    echo "QA confirmed by ${qaUser} for ${env.STAGING_COMMIT}"
                }
            }
        }

        stage('release approval') {
            when {
                branch 'develop'
            }
            steps {
                script {
                    def releaseUser = input(
                        message: "Approve release of ${env.STAGING_COMMIT} to production?",
                        ok: 'Approve release',
                        submitterParameter: 'RELEASE_USER'
                    )
                    echo "Release approved by ${releaseUser} for ${env.STAGING_COMMIT}"
                }
            }
        }

        stage('release pull request') {
            when {
                changeRequest target: 'main'
            }
            steps {
                script {
                    if (env.CHANGE_BRANCH != 'develop') {
                        error 'Only develop can be merged into main.'
                    }
                }
            }
        }
    }
}