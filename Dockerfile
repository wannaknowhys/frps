FROM docker.io/library/golang:alpine AS builder

RUN apk add --no-cache curl tar python3

ARG FRP_VERSION=0.72.0
WORKDIR /src
RUN curl -fsSL "https://github.com/fatedier/frp/archive/refs/tags/v${FRP_VERSION}.tar.gz" \
 | tar -xz --strip-components=1

COPY patch-tls.py /tmp/patch-tls.py
RUN python3 /tmp/patch-tls.py pkg/transport/tls.go \
 && go test ./pkg/transport/... \
 && CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -ldflags "-s -w" -tags "frps,noweb" -o /usr/local/bin/frps ./cmd/frps \
 && CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -ldflags "-s -w" -tags "frpc,noweb" -o /usr/local/bin/frpc ./cmd/frpc

FROM gcr.io/distroless/static:nonroot

COPY --from=builder /usr/local/bin/frps /usr/bin/frps
COPY --from=builder /usr/local/bin/frpc /usr/bin/frpc

USER nonroot:nonroot

ENTRYPOINT ["/usr/bin/frps"]
CMD ["-c", "/etc/frp/frps.toml"]
