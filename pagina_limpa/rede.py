"""Leitura direta de URLs públicas, com limites e verificação a cada destino."""
import http.client
import ipaddress
import socket
import re
from urllib.parse import quote, urljoin, urlsplit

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


def robots_permite(text, url):
    # Combina grupos do mesmo agente e prefere a regra mais específica.
    groups = {}
    agents, rules_started = [], False
    for raw_line in text.splitlines():
        field, _, value = raw_line.split("#", 1)[0].partition(":")
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent" and value:
            if rules_started:
                agents, rules_started = [], False
            agents.append(value.lower())
            groups.setdefault(value.lower(), [])
        elif field in {"allow", "disallow"} and agents:
            rules_started = True
            if value.startswith("/"):
                for agent in agents:
                    groups[agent].append((field == "allow", value))

    def normalized(value):
        def escape(match):
            octet = int(match[0][1:], 16)
            char = chr(octet)
            if char in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~":
                return char
            return match[0].upper()
        value = quote(value, safe="/%!*'$&+,;=:@?[]~")
        return re.sub(r"%[0-9a-fA-F]{2}", escape, value)

    parts = urlsplit(url)
    path = normalized((parts.path or "/") + ("?" + parts.query if parts.query else ""))
    best = (0, True)
    for allowed, value in groups.get(AGENT.lower(), groups.get("*", [])):
        ending = value.endswith("$")
        pattern = normalized(value[:-1] if ending else value)
        parts = pattern.split("*")
        if not path.startswith(parts[0]):
            continue
        cursor = len(parts[0])
        exact = True
        for part in parts[1:-1]:
            match = path.find(part, cursor)
            if match < 0:
                exact = False
                break
            cursor = match + len(part)
        if len(parts) == 1:
            matches = not ending or path == pattern
        elif ending:
            matches = path.endswith(parts[-1]) and len(path) - len(parts[-1]) >= cursor
        else:
            matches = path.find(parts[-1], cursor) >= 0
        if exact and matches:
            size = len(re.sub(r"%[A-F0-9]{2}", "x", pattern))
            best = max(best, (size, allowed))
    return best[1]


def verificar_robots(url):
    parts = urlsplit(url)
    robots = f"{parts.scheme}://{parts.netloc}/robots.txt"
    _, status, body, _ = ler(robots, limite=512 * 1024)
    if status in {404, 410}:
        return
    if status != 200:
        raise ValueError(f"robots.txt indisponível (HTTP {status}).")
    if not robots_permite(body.decode("utf-8-sig", errors="replace"), url):
        raise ValueError("Página recusada pelo robots.txt.")
