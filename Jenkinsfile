pipeline {
    agent any
    triggers { pollSCM('H/2 * * * *') }
    options { disableConcurrentBuilds(); skipDefaultCheckout(true) }
    environment {
        IMAGE = 'coldchain-group06'
        CONTAINER = 'coldchain-group06'
    }
    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Syntax and tests') {
            steps {
                sh 'docker build --target test -t coldchain-group06-test .'
                sh 'mkdir -p artifacts'
                sh 'docker run --rm -v "$PWD/artifacts:/artifacts" coldchain-group06-test'
            }
        }
        stage('Build') {
            steps { sh 'docker build -t "$IMAGE:$BUILD_NUMBER" .' }
        }
        stage('Deploy') {
            steps {
                sh '''
                    set +x
                    if docker container inspect "$CONTAINER" >/dev/null 2>&1; then
                        docker rm -f "$CONTAINER"
                    fi
                    export DATABASE_URL="${DATABASE_URL:-sqlite:////app/data/coldchain.db}"
                    export MQTT_HOST="${MQTT_HOST:-}" MQTT_PORT="${MQTT_PORT:-1883}" MQTT_TLS="${MQTT_TLS:-0}"
                    export MQTT_USERNAME="${MQTT_USERNAME:-}" MQTT_PASSWORD="${MQTT_PASSWORD:-}"
                    docker run -d --name "$CONTAINER" -p 5000:5000 \\
                      -e MQTT_HOST -e MQTT_PORT -e MQTT_TLS -e MQTT_USERNAME -e MQTT_PASSWORD \\
                      -v coldchain-group06-data:/app/data \\
                      -e DATABASE_URL "$IMAGE:$BUILD_NUMBER"
                '''
            }
        }
        stage('HTTP verification') {
            steps {
                sh '''
                    for i in 1 2 3 4 5 6 7 8 9 10; do
                        if curl --fail --silent http://localhost:5000/health; then exit 0; fi
                        sleep 3
                    done
                    docker logs "$CONTAINER"
                    exit 1
                '''
            }
        }
    }
    post {
        always { junit allowEmptyResults: true, testResults: 'artifacts/junit.xml' }
    }
}
