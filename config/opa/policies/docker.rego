package docker.security

import future.keywords.contains
import future.keywords.if
import future.keywords.in

deny[msg] {
    input[i].Cmd == "from"
    val := input[i].Value
    contains(val[i], ":latest")
    msg := "Base image must not use 'latest' tag"
}

deny[msg] {
    input[i].Cmd == "run"
    val := input[i].Value
    contains(val[_], "curl") 
    contains(val[_], "bash")
    msg := "Avoid using curl | bash pattern"
}

deny[msg] {
    input[i].Cmd == "user"
    val := input[i].Value
    val[_] == "root"
    msg := "Container should not run as root user"
}

deny[msg] {
    input[i].Cmd == "run"
    val := input[i].Value
    contains(val[_], "chmod 777")
    msg := "Avoid setting permissions to 777"
}

deny[msg] {
    input[i].Cmd == "add"
    msg := "Use COPY instead of ADD for files"
}

deny[msg] {
    input[i].Cmd == "run"
    val := input[i].Value
    contains(val[_], "apt-get")
    not contains(val[_], "-y")
    msg := "apt-get should use -y flag for non-interactive mode"
}

deny[msg] {
    input[i].Cmd == "run"
    val := input[i].Value
    contains(val[_], "apt-get")
    not contains(val[_], "rm -rf /var/lib/apt/lists")
    msg := "Clean apt cache after installation"
}

warn[msg] {
    input[i].Cmd == "run"
    val := input[i].Value
    contains(val[_], "sudo")
    msg := "Avoid using sudo in Dockerfile"
}

warn[msg] {
    not has_healthcheck
    msg := "Dockerfile should include HEALTHCHECK instruction"
}

has_healthcheck {
    input[_].Cmd == "healthcheck"
}

deny[msg] {
    input[i].Cmd == "expose"
    val := input[i].Value
    to_number(val[_]) < 1024
    msg := "Avoid exposing privileged ports (< 1024)"
}
