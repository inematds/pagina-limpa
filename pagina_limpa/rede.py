"""Leitura direta de URLs públicas, com limites e verificação a cada destino."""
import http.client
import ipaddress
import socket
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

AGENT = "PaginaLimpa"
LIMIT = 4 * 1024 * 1024


def destino(url):
    parts = urlsplit(url)
    port = parts.port or (443 if parts.scheme == "https" else 80)
    if (parts.scheme not in {"http", "https"} or not parts.hostname
            or parts.username is not None or port not in {80, 443}):
        raise ValueError("Use uma URL pública HTTP(S), sem credenciais e em porta padrão.")
    addresses = socket.getaddrinfo(parts.hostname, port, type=socket.SOCK_STREAM)
    ips = [item[4][0] for item in addresses]
    if not ips or any(not ipaddress.ip_address(ip).is_global or
                      ipaddress.ip_address(ip).is_multicast for ip in ips):
        raise ValueError("O endereço deve apontar para uma rede pública.")
    return parts, port, ips


def ler(url, *, verificar=None, limite=LIMIT):
    for _ in range(6):
        parts, port, ips = destino(url)
        if verificar:
            verificar(url)
        connection_type = (http.client.HTTPSConnection if parts.scheme == "https"
                           else http.client.HTTPConnection)
        path = parts.path or "/"
        if parts.query:
            path += "?" + parts.query
        for ip in dict.fromkeys(ips):
            conn = connection_type(parts.hostname, port, timeout=6)
            # Conecta somente ao IP que acabou de ser validado. TLS mantém o hostname.
            conn._create_connection = lambda address, timeout, source: socket.create_connection(
                (ip, address[1]), timeout, source)
            try:
                conn.request("GET", path, headers={"User-Agent": AGENT})
                with conn.getresponse() as response:
                    status = response.status
                    if status in {301, 302, 303, 307, 308}:
                        location = response.getheader("Location")
                        if not location:
                            raise ValueError("Redirecionamento sem destino.")
                        url = urljoin(url, location)
                        break
                    if status != 200:
                        return url, status, b"", response.headers
                    body = response.read(limite + 1)
                    if len(body) > limite:
                        raise ValueError("Resposta acima do limite de tamanho.")
                    return url, status, body, response.headers
            except (OSError, http.client.HTTPException) as error:
                last_error = error
            finally:
                conn.close()
        else:
            raise OSError("Falha de conexão com o site.") from last_error
    raise ValueError("Excesso de redirecionamentos.")


def verificar_robots(url):
    parts = urlsplit(url)
    robots = f"{parts.scheme}://{parts.netloc}/robots.txt"
    _, status, body, _ = ler(robots, limite=512 * 1024)
    if status in {404, 410}:
        return
    if status != 200:
        raise ValueError(f"robots.txt indisponível (HTTP {status}).")
    parser = RobotFileParser()
    parser.parse(body.decode("utf-8-sig", errors="replace").splitlines())
    if not parser.can_fetch(AGENT, url):
        raise ValueError("Página recusada pelo robots.txt.")
