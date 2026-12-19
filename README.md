# backend-cloud

Backend server 2 of EE471 Mini Project 4: a small Django server that runs in a Docker container on
a cloud VM. The [mobile app](https://github.com/ismail-kuru/digi-artist-app) sends it an image.

## API

Send the image (PNG, JPEG or WebP, up to 10 MB) in the form field `image`.

| Endpoint | Response |
|---|---|
| `POST /get/resolution` | `{"width": 512, "height": 512}` |
| `POST /convert/grayscale` | the image in shades of gray, as a PNG file |
| `GET /health` | `{"status": "ok", "version": "1.0.0"}` |

```bash
curl -F image=@photo.png http://VM-IP:8000/get/resolution
```

## Pipeline

| Workflow | Runs on | What it does |
|---|---|---|
| CI Linting | pull requests, releases | `ruff check` and `ruff format --check` |
| CI Tests | pull requests, releases | the Django tests |
| CI Semantic Versioning | every push to `main` | linting and tests, then semantic-release: `fix:` gives X.Y.Z+1, `feat:` gives X.Y+1.0 |
| CD Cloud | after a successful versioning run | builds the image, pushes it to ghcr.io, replaces the container on the VM over SSH and checks `/health` |

CD Cloud needs these repository settings (Settings → Secrets and variables → Actions):

| Name | Kind | Value |
|---|---|---|
| `VM_HOST` | variable | public IP address of the VM |
| `VM_USER` | variable | login user of the VM, `azureuser` |
| `VM_SSH_KEY` | secret | private SSH key for that user |
| `VM_KNOWN_HOSTS` | secret | output of `ssh-keyscan VM-IP` |

The VM is an Ubuntu 24.04 machine with ports 22 and 8000 open. `deploy/cloud-init.yaml` installs
Docker on it at the first start.

## Run locally

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py test
.venv/bin/python manage.py runserver
```

## Logs

```bash
ssh azureuser@VM-IP docker logs -f backend-cloud
```
