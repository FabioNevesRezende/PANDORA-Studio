# Funções comuns dos scripts do Linux (abrir_linux.sh e desinstalar_linux.sh), carregadas com "." (source).
# Quem carrega define antes RAIZ (a pasta do PANDORA) e PID_ARQ (runtime/pandora.pid, o PID do servidor do lançador).

vivo_nosso() {  # o PID gravado é mesmo um servidor do PANDORA desta pasta? (nunca matar de outro programa)
    [ -r "$PID_ARQ" ] || return 1
    local pid; pid=$(cat "$PID_ARQ" 2>/dev/null); [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null || return 1
    [ -d "/proc/$pid" ] || return 1
    tr '\0' ' ' < "/proc/$pid/cmdline" | grep -q "pandora web" || return 1
    [ "$(readlink "/proc/$pid/cwd" 2>/dev/null)" = "$RAIZ" ]
}

parar_nosso() {  # para SÓ o servidor que o lançador desta pasta abriu; 1 se não havia nenhum
    vivo_nosso || return 1
    local pid; pid=$(cat "$PID_ARQ")
    echo "Parando o PANDORA (PID $pid)…"
    kill "$pid" 2>/dev/null || true
    for _ in $(seq 1 20); do kill -0 "$pid" 2>/dev/null || break; sleep 0.5; done
    kill -9 "$pid" 2>/dev/null || true
    rm -f "$PID_ARQ"
    echo "✓ PANDORA parado."
}
