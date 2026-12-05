# frps

[English](README.md) | [简体中文](README.zh-CN.md)

Ultra-minimalist, zero-shell `frps` container based on `gcr.io/distroless/static:nonroot`, built from `fatedier/frp` source with hardened TLS defaults (both `frps` and `frpc` static binaries included).

## Key Highlights

- **Pure Distroless**: Base image is `gcr.io/distroless/static:nonroot`. Contains **NO shell** (`/bin/sh` or `/bin/bash` do not exist), no package managers, and no runtime OS packages.
- **Hardened TLS (No P-256 / No Pure X25519 / No RSA-2048)**: Patches `pkg/transport/tls.go` before building `frps` and `frpc` to restrict `CurvePreferences` to `X25519MLKEM768`, `SecP384r1MLKEM1024`, `P-384`, and `P-521`, and to generate ephemeral self-signed certs with ECDSA P-384 instead of RSA-2048.
- **Minimal Attack Surface**: The container contains only the static binaries (`frps`, `frpc`) and CA certificates. Runs strictly as non-root (UID 65532).
- **Automated Rolling CI**: Built daily via GitHub Actions with upstream release change detection and digest gating.
