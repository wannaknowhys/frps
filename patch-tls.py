#!/usr/bin/env python3
"""Patch fatedier/frp pkg/transport/tls.go to disable P-256/X25519 and RSA-2048."""

from pathlib import Path
import sys


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"Expected 1 match for {label}, found {count}")
    return text.replace(old, new, 1)


def replace_exact(text: str, old: str, new: str, expected: int, label: str) -> str:
    count = text.count(old)
    if count != expected:
        raise RuntimeError(f"Expected {expected} matches for {label}, found {count}")
    return text.replace(old, new)


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: patch-tls.py <path/to/pkg/transport/tls.go>", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    src = path.read_text(encoding="utf-8")

    # 1. Replace RSA import with ECDSA/elliptic imports
    src = replace_once(
        src,
        '\t"crypto/rand"\n\t"crypto/rsa"\n\t"crypto/tls"',
        '\t"crypto/ecdsa"\n\t"crypto/elliptic"\n\t"crypto/rand"\n\t"crypto/tls"',
        "imports",
    )

    # 2. Replace ephemeral self-signed RSA-2048 cert generator with ECDSA P-384
    old_random_cert = """func newRandomTLSKeyPair() (*tls.Certificate, error) {
\tkey, err := rsa.GenerateKey(rand.Reader, 2048)
\tif err != nil {
\t\treturn nil, err
\t}

\t// Generate a random positive serial number with 128 bits of entropy.
\t// RFC 5280 requires serial numbers to be positive integers (not zero).
\tserialNumberLimit := new(big.Int).Lsh(big.NewInt(1), 128)
\tserialNumber, err := rand.Int(rand.Reader, serialNumberLimit)
\tif err != nil {
\t\treturn nil, err
\t}
\t// Ensure serial number is positive (not zero)
\tif serialNumber.Sign() == 0 {
\t\tserialNumber = big.NewInt(1)
\t}

\ttemplate := x509.Certificate{
\t\tSerialNumber: serialNumber,
\t\tNotBefore:    time.Now().Add(-1 * time.Hour),
\t\tNotAfter:     time.Now().Add(365 * 24 * time.Hour * 10),
\t}

\tcertDER, err := x509.CreateCertificate(
\t\trand.Reader,
\t\t&template,
\t\t&template,
\t\t&key.PublicKey,
\t\tkey)
\tif err != nil {
\t\treturn nil, err
\t}
\tkeyPEM := pem.EncodeToMemory(&pem.Block{Type: "RSA PRIVATE KEY", Bytes: x509.MarshalPKCS1PrivateKey(key)})"""

    new_random_cert = """func newRandomTLSKeyPair() (*tls.Certificate, error) {
\tkey, err := ecdsa.GenerateKey(elliptic.P384(), rand.Reader)
\tif err != nil {
\t\treturn nil, err
\t}

\t// Generate a random positive serial number with 128 bits of entropy.
\t// RFC 5280 requires serial numbers to be positive integers (not zero).
\tserialNumberLimit := new(big.Int).Lsh(big.NewInt(1), 128)
\tserialNumber, err := rand.Int(rand.Reader, serialNumberLimit)
\tif err != nil {
\t\treturn nil, err
\t}
\t// Ensure serial number is positive (not zero)
\tif serialNumber.Sign() == 0 {
\t\tserialNumber = big.NewInt(1)
\t}

\ttemplate := x509.Certificate{
\t\tSerialNumber: serialNumber,
\t\tNotBefore:    time.Now().Add(-1 * time.Hour),
\t\tNotAfter:     time.Now().Add(365 * 24 * time.Hour * 10),
\t}

\tcertDER, err := x509.CreateCertificate(
\t\trand.Reader,
\t\t&template,
\t\t&template,
\t\t&key.PublicKey,
\t\tkey)
\tif err != nil {
\t\treturn nil, err
\t}
\tkeyDER, err := x509.MarshalECPrivateKey(key)
\tif err != nil {
\t\treturn nil, err
\t}
\tkeyPEM := pem.EncodeToMemory(&pem.Block{Type: "EC PRIVATE KEY", Bytes: keyDER})"""

    src = replace_once(src, old_random_cert, new_random_cert, "newRandomTLSKeyPair")

    # 3. Restrict CurvePreferences on both server and client TLS configs
    old_tls_cfg = "\tbase := &tls.Config{}"
    new_tls_cfg = """\tbase := &tls.Config{
\t\tMinVersion: tls.VersionTLS12,
\t\tCurvePreferences: []tls.CurveID{
\t\t\ttls.X25519MLKEM768,
\t\t\ttls.SecP384r1MLKEM1024,
\t\t\ttls.CurveP384,
\t\t\ttls.CurveP521,
\t\t},
\t}"""
    src = replace_exact(src, old_tls_cfg, new_tls_cfg, 2, "tls.Config CurvePreferences")

    # 4. Replace NewRandomPrivateKey RSA-2048 with ECDSA P-384
    old_rand_priv = """func NewRandomPrivateKey() ([]byte, error) {
\tkey, err := rsa.GenerateKey(rand.Reader, 2048)
\tif err != nil {
\t\treturn nil, err
\t}
\tkeyPEM := pem.EncodeToMemory(&pem.Block{
\t\tType:  "RSA PRIVATE KEY",
\t\tBytes: x509.MarshalPKCS1PrivateKey(key),
\t})
\treturn keyPEM, nil
}"""
    new_rand_priv = """func NewRandomPrivateKey() ([]byte, error) {
\tkey, err := ecdsa.GenerateKey(elliptic.P384(), rand.Reader)
\tif err != nil {
\t\treturn nil, err
\t}
\tkeyDER, err := x509.MarshalECPrivateKey(key)
\tif err != nil {
\t\treturn nil, err
\t}
\tkeyPEM := pem.EncodeToMemory(&pem.Block{
\t\tType:  "EC PRIVATE KEY",
\t\tBytes: keyDER,
\t})
\treturn keyPEM, nil
}"""
    src = replace_once(src, old_rand_priv, new_rand_priv, "NewRandomPrivateKey")

    path.write_text(src, encoding="utf-8", newline="\n")
    print(f"Successfully patched {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
