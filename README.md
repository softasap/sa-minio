sa-minio
=========

[![Build Status](https://github.com/softasap/sa-minio/workflows/CI/badge.svg?event=push)](https://github.com/softasap/sa-minio/actions?query=workflow%3ACI)


Minio is a distributed object storage server built for cloud applications and devops.

- Amazon S3 Compatible

Minio implements Amazon S3 v4 APIs. Minio also includes client SDKs and a console utility.

- Minimalist Design

Minio is deeply influenced by minimalism. We believe that only simple things scale.

- Apache License 2.0

Minio is free software, released under Apache license v2.0. Minio has an active developer and user community.

- Lambda Functions

Minio triggers Lambda functions through event notification service. In addition Minio also supports simple queueing service for AMQP, Elasticsearch, Redis, NATS and Postgres targets.

- Erasure Code & Bitrot Protection

Minio protects data against hardware failures and silent data corruption using erasure code and checksums. You may lose half the number of drives and still recover from it.

- Written in Go

Go is an emerging language of choice for modern cloud infrastructure projects. Go language enables Minio to be highly concurrent and lightweight.

## Upstream distribution status (read before use)

> **Banner (2025-10): the open-source MinIO community edition is archived.**
> MinIO stopped maintaining and distributing the community server/client in
> October 2025 (final tagged release: `RELEASE.2025-10-15T17-29-55Z`,
> source-only). The pinned artifacts below are the final *installable*
> upstream releases. For new production deployments, consider MinIO's
> commercial AIStor (license-gated, min.io/download) or plan a migration to
> another S3-compatible store.

In 2025 MinIO **archived the open-source community edition** and stopped
distributing pre-compiled binaries:

- the legacy download hosts `dl.minio.io` / `dl.min.io` answer **410 Gone** for
  every community server and client artifact (floating and archive paths);
- the `minio/minio` GitHub repository states the community edition is
  "distributed as source code only"; the final community tag
  `RELEASE.2025-10-15T17-29-55Z` carries no binary assets;
- the `minio/minio` Docker Hub repository has been removed;
- the commercial successor (AIStor) is license-gated at min.io/download.

This role therefore ships **the final installable upstream release, pinned**
(the pin policy was **owner-approved on 2026-12-28** as lane decision "M1 —
pin the final release"; see the decision note below):

- **server** `RELEASE.2025-04-22T22-12-26Z` — the LAST upstream release that
  still carries official MinIO-built binaries as GitHub release assets (later
  tags are source-only; the binary purge started mid-2025). Downloaded from
  GitHub with the upstream-published `.sha256sum` verification, exposed at the
  legacy path `/opt/minio/minio`.
- **client** `mc` `RELEASE.2025-08-13T08-35-41Z` — mc's final release still
  ships official GitHub release assets; downloaded with the published
  `sha256sum` verification.

Decision note (owner-approved M1, 2026-12-28): the approved variant — the
Homebrew bottle of the final tag `RELEASE.2025-10-15T17-29-55Z` from ghcr —
was invalidated by live testing after approval: the bottle binary is
dynamically linked with the placeholder ELF interpreter
`@@HOMEBREW_PREFIX@@/lib/ld.so` and ships no glibc (Homebrew patches and
bundles those at install time), so it cannot execute outside Homebrew without
glibc bundling + ELF interpreter surgery. The implemented pin is the nearest
viable variant: the same get_url + checksummed-artifact mechanism, but with
the OFFICIAL MinIO-built binary of the last release that upstream still ships
binaries for. The defaults below stay owner-repointable if the surgical
variant is ever wanted.

Pin overrides: `minio_server_version`, `minio_server_dist_url`,
`minio_server_dist_checksum`, `minio_client_version`, `minio_client_dist_url`,
`minio_client_dist_checksum` (see `defaults/main.yml`). If upstream or a
mirror re-publishes newer community binaries, bump the pins — but verify the
artifact is really MinIO-built before pointing production at it.

## Modern MinIO behavior changes handled by the role

- **Root credentials are mandatory.** Modern MinIO refuses to start without
  `MINIO_ROOT_USER` / `MINIO_ROOT_PASSWORD` (the legacy
  `MINIO_ACCESS_KEY` / `MINIO_SECRET_KEY` env names were removed upstream).
  Set `minio_access_key` and `minio_secret_key`; the role templates them into
  `/etc/default/minio` under the new names. With no credentials configured the
  service will fail to start with MinIO's own error message.
- `--config-dir` and the old `/etc/minio/config.json` file are obsolete
  upstream; the role no longer manages a config.json.
- Init handling: the legacy upstart detection was dropped. systemd families
  get a templated systemd unit; Alpine gets a role-shipped openrc script.
- The legacy always-restart service task was replaced by a change-driven
  restart handler (idempotence).

Example of usage (all parameters are optional except credentials)

Simple

```YAML
  roles:
    - {
        role: "sa-minio"
      }
```

Advanced:

```YAML
  roles:
     - {
         role: "sa-minio",
         minio_server_addr: "{{ansible_default_ipv4.address}}",
         minio_server_opts: "",
         minio_user: minio,
         minio_access_key: "XCF1G7SEAZ1O04QM83WN",
         minio_secret_key: "7cloFo3jrfOdxTMTyBPNXlWK2EB6nd72YGBC0cTt"

       }
```

Optionally install the S3 client:

```YAML
     - {
         role: "sa-minio",
         option_install_minio_client: true
       }
```

Variables

| name | default | note |
|---|---|---|
| `minio_home` | `/opt/minio` | install root; binary at `{{ minio_home }}/minio` |
| `minio_data_dirs` | `[{{ minio_home }}/data]` | MINIO_VOLUMES |
| `minio_server_addr` | `{{ansible_default_ipv4.address}}` | bind address (NOT loopback) |
| `minio_server_port` | `9091` | API port |
| `minio_server_opts` | `""` | extra server flags |
| `minio_user` / `minio_group` | `minio` | dedicated service user/group |
| `minio_access_key` / `minio_secret_key` | *unset* | root credentials (required by modern MinIO) |
| `options_create_minio_user` | `true` | create the dedicated user |
| `option_install_minio_server` | `true` | install the server |
| `option_install_minio_client` | `false` | install the `mc` client |
| `minio_server_version` | `RELEASE.2025-04-22T22-12-26Z` | last upstream release with official binaries |
| `minio_client_version` | `RELEASE.2025-08-13T08-35-41Z` | final upstream mc release |

Testing (molecule)

```bash
poetry install
make molecule-libvirt    # 4-platform KVM matrix: rocky9, ubuntu2404, debian13, alpine319
make molecule-docker     # CI suite: ubuntu2404 + ubuntu2604 containers
```

The molecule verify performs a real S3 round-trip: with
`option_install_minio_client: true` it configures an `mc` alias against the
configured address using the deployed root credentials, creates a bucket,
uploads an object, cats it back and asserts the payload — plus version,
listener, envfile and service asserts.

box-example

```bash
cd box-example
./init_galaxy.sh          # galaxy install of the role
./bootstrap.sh            # python3 + ansible on a fresh debian/ubuntu box
BOX_ADDRESS=10.0.0.5 ./provision_box.sh
```

Copyright and license
---------------------

Code licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) or the [MIT License] (http://opensource.org/licenses/MIT).

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)

Join gitter discussion channel at [Gitter](https://gitter.im/softasap)
