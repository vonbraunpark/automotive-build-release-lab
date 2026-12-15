terraform {
  required_version = "= 1.17.3"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "= 4.7.0"
    }
  }
}

provider "docker" {
  host = "unix:///var/run/docker.sock"
}

variable "lab_revision" {
  description = "변경 적용 검증용 실습 버전"
  type        = string
  default     = "v1"
}

resource "docker_network" "lab" {
  name = "automotive-iac-lab"
}

resource "docker_image" "lab" {
  name         = "nginx@sha256:83cc137be6094da4a311e2882a048eb15d463ff06250f4c05dd611d27468bdce"
  keep_locally = true
}

resource "docker_container" "lab" {
  name        = "automotive-iac-lab"
  image       = docker_image.lab.image_id
  memory      = 128
  memory_swap = 256
  restart     = "no"

  labels {
    label = "lab.project"
    value = "automotive-build-release-lab"
  }

  labels {
    label = "lab.revision"
    value = var.lab_revision
  }

  networks_advanced {
    name = docker_network.lab.name
  }

  ports {
    internal = 80
    external = 18080
    ip       = "127.0.0.1"
  }
}

output "lab_url" {
  value = "http://127.0.0.1:18080"
}

output "container_id" {
  value = docker_container.lab.id
}

output "image_id" {
  value = docker_image.lab.image_id
}
