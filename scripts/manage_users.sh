#!/bin/bash

run_sql() {
    local sql="$1"
    docker exec -i auth-service-postgres-1 psql -U eyayos -d eyayos_auth -c "$sql"
}

list_users() {
    run_sql "SELECT id, username, email, full_name, is_active, created_at FROM users ORDER BY id;"
}

create_user() {
    local username="$1"
    local email="$2"
    local password_hash='$2b$12$LQv3c1yqBwEHxPuNyh7NUeHDUcHHDJLxM6cyqQmlzbWBcye6Aahvm' # 'password123' bcrypt hash örneği

    run_sql "INSERT INTO users (username, email, full_name, hashed_password, is_active) VALUES ('$username', '$email', '$username', '$password_hash', true);"
}

case "$1" in
    list)
        list_users
        ;;
    create)
        if [ -z "$2" ] || [ -z "$3" ]; then
            echo "Usage: $0 create <username> <email>"
            exit 1
        fi
        create_user "$2" "$3"
        ;;
    *)
        echo "Usage: $0 {list|create <username> <email>}"
        ;;
esac
