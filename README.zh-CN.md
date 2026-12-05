# frps

[English](README.md) | [简体中文](README.zh-CN.md)

基于 `gcr.io/distroless/static:nonroot` 的极致精简无 Shell `frps` 容器，从 `fatedier/frp` 源码编译并内建 TLS 曲线加固补丁（镜像内同时提供静态 `frps` 与 `frpc` 二进制）。

## 核心特性

- **纯粹 Distroless**：底座为 `gcr.io/distroless/static:nonroot`。**完全无 Shell**（无 `/bin/sh`、无 `/bin/bash`），无包管理器，无任何多余 OS 工具。
- **TLS 加固（禁用 P-256 / 纯 X25519 / RSA-2048）**：编译前通过 `patch-tls.py` 将 `pkg/transport/tls.go` 的服务端/客户端 `CurvePreferences` 锁定为 `X25519MLKEM768`、`SecP384r1MLKEM1024`、`P-384`、`P-521`，并将临时自签证书从 RSA-2048 升级为 ECDSA P-384。
- **近乎零攻击面**：容器内仅有静态二进制（`frps`、`frpc`）与系统 CA 根证书；默认非 root（UID 65532）运行。
- **自动化滚动 CI**：由 GitHub Actions 每日自动探测上游 Release 更新，通过指纹门控发布至 GHCR。
