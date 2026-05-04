import getpass
import ipaddress
import socket
import threading
import time
import warnings
import webbrowser
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

try:
    from cryptography.utils import CryptographyDeprecationWarning
except ImportError:
    CryptographyDeprecationWarning = None


DEFAULT_SSH_PORT = 22
DEFAULT_USERNAME = "root"
DEFAULT_PASSWORD = "123456"
DEFAULT_HA_PORT = 8123
MAX_LOGIN_ATTEMPTS = 3
SCAN_TIMEOUT = 0.35
SCAN_WORKERS = 64
DEFAULT_LANGUAGE = "zh"
SUPPORTED_OZON_IDS = [
    "4083043369",
    "4080341825",
    "4080157966",
    "3566049109",
    "3170070599",
    "2531236166",
    "2531235499",
]

if CryptographyDeprecationWarning is not None:
    warnings.filterwarnings("ignore", category=CryptographyDeprecationWarning)

import paramiko
from colorama import Fore, Style, init


init(autoreset=True)


LANGUAGES = {
    "zh": {
        "language_name": "中文",
        "choose_language": "请选择语言 / Please select language / Выберите язык",
        "language_menu": "1. 中文\n2. English\n3. Русский",
        "language_prompt": "请输入语言编号 [1]: ",
        "announcement_title": "使 用 公 告",
        "announcement_intro": "支持 Ozon 购买的服务器，以下 Ozon 编号才可以使用这个程序:",
        "welcome_login": "请按步骤输入 Home Assistant 服务器登录信息。\n",
        "fixed_port": "Home Assistant 网页端口固定为 {port}。\n",
        "detected_ips": "已识别到本机局域网 IPv4 地址:",
        "cannot_detect_ip": "未能识别本机局域网 IPv4 地址，请手动输入服务器地址。\n",
        "scan_network": "正在扫描 {network}/24 网段中开放 {port} 端口的主机...",
        "no_hosts_found": "当前局域网 /24 网段中没有找到开放 8123 端口的主机。",
        "found_hosts": "发现以下 Home Assistant 候选主机:",
        "host_number": "编号",
        "host_address": "地址",
        "host_name": "主机名",
        "choose_host": "请输入主机编号，或直接回车改为手动输入: ",
        "invalid_selection": "选择无效，请重新输入。",
        "host_options": "\n主机选项:\n1. 手动输入 IP 或主机名\n2. 重新扫描当前局域网\n",
        "host_option_prompt": "请选择 [1]: ",
        "manual_host": "服务器 IP 或主机名: ",
        "manual_host_required": "服务器地址不能为空。\n",
        "ssh_port": "1. SSH 端口",
        "invalid_port": "端口无效，已使用默认值 {port}。",
        "login_username": "2. 登录用户名",
        "login_password": "3. 登录密码",
        "default_hidden": "[默认值已隐藏]",
        "resolving_failed": "无法解析主机名: {host}",
        "connecting": "\n正在连接服务器... ({attempt}/{max_attempts})",
        "login_success": "\n登录成功。",
        "server_line": "服务器: {host}:{port}",
        "ha_line": "Home Assistant 地址: {url}",
        "auth_failed": "登录失败: 用户名或密码错误。",
        "retry_credentials": "请重新输入用户名和密码。",
        "max_retries": "已达到最大重试次数，程序结束。",
        "connect_failed": "连接失败: {error}",
        "menu": "\n================ 中文菜单 ================\n1. 配置 WiFi\n2. 重启 Home Assistant\n3. 查看服务器 IP\n4. 打开 Home Assistant\n5. 查看系统信息\n0. 退出程序\n==========================================\n",
        "menu_prompt": "请选择功能: ",
        "exit_program": "程序已退出。",
        "wifi_title": "\nWiFi 配置",
        "wifi_name": "WiFi 名称(SSID): ",
        "wifi_name_empty": "WiFi 名称不能为空。",
        "wifi_password": "WiFi 密码: ",
        "wifi_password_empty": "WiFi 密码不能为空。",
        "wifi_running": "\n正在执行 WiFi 连接命令...",
        "wifi_success": "WiFi 配置成功。",
        "wifi_failed": "WiFi 配置失败，返回码: {code}。",
        "reading_ip": "\n正在读取新的网络地址...",
        "read_ip_failed": "读取网络地址时返回码: {code}。",
        "wifi_ip_missing": "未能获取新的 WiFi IP 地址。",
        "new_ha_address": "Home Assistant 新地址",
        "restart_ha": "\n正在重启 Home Assistant...",
        "restart_ok": "Home Assistant 重启命令已发送。",
        "restart_fail": "Home Assistant 重启失败，返回码: {code}。",
        "show_ip_title": "\n服务器 IP 信息",
        "show_system_title": "\n系统信息",
        "command_done": "命令执行完成，返回码: {code}。",
        "opening_ha": "\n正在打开 Home Assistant: {url}",
        "browser_opened": "已尝试在本机默认浏览器中打开。",
        "browser_failed": "未能自动打开浏览器，请手动访问以下地址:",
        "ha_address_box": "Home Assistant 地址",
        "box_line": "==========================================",
    },
    "en": {
        "language_name": "English",
        "choose_language": "请选择语言 / Please select language / Выберите язык",
        "language_menu": "1. 中文\n2. English\n3. Русский",
        "language_prompt": "Enter language number [2]: ",
        "announcement_title": "PROGRAM NOTICE",
        "announcement_intro": "This program only supports servers purchased from Ozon with the following product IDs:",
        "welcome_login": "Please enter the Home Assistant server login information step by step.\n",
        "fixed_port": "Home Assistant web port is fixed to {port}.\n",
        "detected_ips": "Detected local IPv4 addresses:",
        "cannot_detect_ip": "Could not detect a local IPv4 address. Please enter the server address manually.\n",
        "scan_network": "Scanning {network}/24 for hosts with port {port} open...",
        "no_hosts_found": "No hosts with port 8123 open were found on the local /24 network.",
        "found_hosts": "Discovered Home Assistant candidates:",
        "host_number": "No.",
        "host_address": "Address",
        "host_name": "Host Name",
        "choose_host": "Enter a host number, or press Enter to input manually: ",
        "invalid_selection": "Invalid selection, please try again.",
        "host_options": "\nHost options:\n1. Enter IP or hostname manually\n2. Rescan the current local network\n",
        "host_option_prompt": "Select [1]: ",
        "manual_host": "Server IP or hostname: ",
        "manual_host_required": "Server address is required.\n",
        "ssh_port": "1. SSH port",
        "invalid_port": "Invalid port, using default {port}.",
        "login_username": "2. Login username",
        "login_password": "3. Login password",
        "default_hidden": "[default hidden]",
        "resolving_failed": "Cannot resolve hostname: {host}",
        "connecting": "\nConnecting to server... ({attempt}/{max_attempts})",
        "login_success": "\nLogin successful.",
        "server_line": "Server: {host}:{port}",
        "ha_line": "Home Assistant URL: {url}",
        "auth_failed": "Login failed: username or password is incorrect.",
        "retry_credentials": "Please enter the username and password again.",
        "max_retries": "Maximum retry count reached. Program ended.",
        "connect_failed": "Connection failed: {error}",
        "menu": "\n================ Main Menu ================\n1. Configure WiFi\n2. Restart Home Assistant\n3. Show Server IP\n4. Open Home Assistant\n5. Show System Information\n0. Exit\n===========================================\n",
        "menu_prompt": "Select an option: ",
        "exit_program": "Program exited.",
        "wifi_title": "\nWiFi Configuration",
        "wifi_name": "WiFi name (SSID): ",
        "wifi_name_empty": "WiFi name cannot be empty.",
        "wifi_password": "WiFi password: ",
        "wifi_password_empty": "WiFi password cannot be empty.",
        "wifi_running": "\nRunning WiFi connection command...",
        "wifi_success": "WiFi configured successfully.",
        "wifi_failed": "WiFi configuration failed with exit code: {code}.",
        "reading_ip": "\nReading the new network address...",
        "read_ip_failed": "Reading the network address failed with exit code: {code}.",
        "wifi_ip_missing": "Could not get the new WiFi IP address.",
        "new_ha_address": "New Home Assistant Address",
        "restart_ha": "\nRestarting Home Assistant...",
        "restart_ok": "Home Assistant restart command has been sent.",
        "restart_fail": "Home Assistant restart failed with exit code: {code}.",
        "show_ip_title": "\nServer IP Information",
        "show_system_title": "\nSystem Information",
        "command_done": "Command finished with exit code: {code}.",
        "opening_ha": "\nOpening Home Assistant: {url}",
        "browser_opened": "Attempted to open it in the default local browser.",
        "browser_failed": "Could not open the browser automatically. Please visit:",
        "ha_address_box": "Home Assistant Address",
        "box_line": "==========================================",
    },
    "ru": {
        "language_name": "Русский",
        "choose_language": "请选择语言 / Please select language / Выберите язык",
        "language_menu": "1. 中文\n2. English\n3. Русский",
        "language_prompt": "Введите номер языка [3]: ",
        "announcement_title": "ОБЪЯВЛЕНИЕ",
        "announcement_intro": "Эта программа поддерживает только серверы, купленные на Ozon, со следующими номерами товаров:",
        "welcome_login": "Пожалуйста, по шагам введите данные для входа на сервер Home Assistant.\n",
        "fixed_port": "Веб-порт Home Assistant фиксирован: {port}.\n",
        "detected_ips": "Обнаружены локальные IPv4-адреса:",
        "cannot_detect_ip": "Не удалось определить локальный IPv4-адрес. Введите адрес сервера вручную.\n",
        "scan_network": "Сканирование сети {network}/24 на наличие хостов с открытым портом {port}...",
        "no_hosts_found": "В локальной сети /24 не найдено хостов с открытым портом 8123.",
        "found_hosts": "Найдены возможные хосты Home Assistant:",
        "host_number": "№",
        "host_address": "Адрес",
        "host_name": "Имя хоста",
        "choose_host": "Введите номер хоста или нажмите Enter для ручного ввода: ",
        "invalid_selection": "Неверный выбор. Попробуйте еще раз.",
        "host_options": "\nПараметры хоста:\n1. Ввести IP или имя хоста вручную\n2. Повторно сканировать текущую локальную сеть\n",
        "host_option_prompt": "Выберите [1]: ",
        "manual_host": "IP-адрес или имя хоста сервера: ",
        "manual_host_required": "Адрес сервера не может быть пустым.\n",
        "ssh_port": "1. SSH-порт",
        "invalid_port": "Неверный порт, используется значение по умолчанию {port}.",
        "login_username": "2. Имя пользователя",
        "login_password": "3. Пароль",
        "default_hidden": "[значение по умолчанию скрыто]",
        "resolving_failed": "Не удалось разрешить имя хоста: {host}",
        "connecting": "\nПодключение к серверу... ({attempt}/{max_attempts})",
        "login_success": "\nВход выполнен успешно.",
        "server_line": "Сервер: {host}:{port}",
        "ha_line": "Адрес Home Assistant: {url}",
        "auth_failed": "Ошибка входа: неверное имя пользователя или пароль.",
        "retry_credentials": "Пожалуйста, снова введите имя пользователя и пароль.",
        "max_retries": "Достигнуто максимальное число попыток. Программа завершена.",
        "connect_failed": "Ошибка подключения: {error}",
        "menu": "\n================ Главное Меню ================\n1. Настроить WiFi\n2. Перезапустить Home Assistant\n3. Показать IP сервера\n4. Открыть Home Assistant\n5. Показать системную информацию\n0. Выход\n================================================\n",
        "menu_prompt": "Выберите действие: ",
        "exit_program": "Программа завершена.",
        "wifi_title": "\nНастройка WiFi",
        "wifi_name": "Имя WiFi (SSID): ",
        "wifi_name_empty": "Имя WiFi не может быть пустым.",
        "wifi_password": "Пароль WiFi: ",
        "wifi_password_empty": "Пароль WiFi не может быть пустым.",
        "wifi_running": "\nВыполняется команда подключения WiFi...",
        "wifi_success": "WiFi успешно настроен.",
        "wifi_failed": "Настройка WiFi завершилась с кодом: {code}.",
        "reading_ip": "\nЧтение нового сетевого адреса...",
        "read_ip_failed": "Не удалось получить сетевой адрес, код: {code}.",
        "wifi_ip_missing": "Не удалось получить новый IP-адрес WiFi.",
        "new_ha_address": "Новый адрес Home Assistant",
        "restart_ha": "\nПерезапуск Home Assistant...",
        "restart_ok": "Команда перезапуска Home Assistant отправлена.",
        "restart_fail": "Перезапуск Home Assistant завершился с кодом: {code}.",
        "show_ip_title": "\nIP-адрес сервера",
        "show_system_title": "\nСистемная информация",
        "command_done": "Команда завершена с кодом: {code}.",
        "opening_ha": "\nОткрытие Home Assistant: {url}",
        "browser_opened": "Предпринята попытка открыть в браузере по умолчанию.",
        "browser_failed": "Не удалось открыть браузер автоматически. Откройте адрес вручную:",
        "ha_address_box": "Адрес Home Assistant",
        "box_line": "==========================================",
    },
}


CURRENT_LANGUAGE = DEFAULT_LANGUAGE


LOGO_LINES = [
    "+--------------------------------------------------------------+",
    "| _   _                        _         _           _         |",
    "|| | | | ___  _ __ ___   ___  / \\   ___ (_)___ ___  | |_       |",
    "|| |_| |/ _ \\| '_ ` _ \\ / _ \\/ _ \\ / __|| / __/ __| | __|      |",
    "||  _  | (_) | | | | | |  __/ ___ \\\\__ \\| \\__ \\__ \\ | |_       |",
    "||_| |_|\\___/|_| |_| |_|\\___/_/   \\_\\___/_|___/___/  \\__|      |",
    "|                                                              |",
    "|            HOME ASSISTANT SERVER DOS TOOL                    |",
    "+--------------------------------------------------------------+",
]


def tr(key: str, **kwargs) -> str:
    return LANGUAGES[CURRENT_LANGUAGE][key].format(**kwargs)


def color_text(text: str, color: str, bright: bool = True) -> str:
    prefix = Style.BRIGHT if bright else ""
    return f"{prefix}{color}{text}{Style.RESET_ALL}"


def build_color_bar(width: int = 42) -> str:
    palette = [Fore.CYAN, Fore.BLUE, Fore.MAGENTA, Fore.GREEN, Fore.YELLOW, Fore.RED]
    pieces = [palette[index % len(palette)] + "=" for index in range(width)]
    return "".join(pieces) + Style.RESET_ALL


def print_panel_title(title: str) -> None:
    print(build_color_bar())
    print(color_text(title.center(42), Fore.WHITE))
    print(build_color_bar())


def print_announcement() -> None:
    print()
    print_panel_title(tr("announcement_title"))
    print(color_text(tr("announcement_intro"), Fore.WHITE))
    palette = [Fore.CYAN, Fore.YELLOW, Fore.MAGENTA, Fore.GREEN, Fore.BLUE, Fore.RED]
    for index, product_id in enumerate(SUPPORTED_OZON_IDS, start=1):
        color = palette[(index - 1) % len(palette)]
        print(f"{color_text(str(index).rjust(2) + '.', Fore.WHITE)} {color_text(product_id, color)}")
    print(build_color_bar())


def menu_header() -> str:
    title_map = {
        "zh": "功 能 菜 单",
        "en": "MAIN MENU",
        "ru": "ГЛАВНОЕ МЕНЮ",
    }
    title = title_map.get(CURRENT_LANGUAGE, "MAIN MENU")
    return (
        "\n"
        + build_color_bar()
        + "\n"
        + color_text(title.center(42), Fore.WHITE)
        + "\n"
        + build_color_bar()
        + "\n"
    )


def run_loading_animation(
    message: str,
    stop_event: threading.Event,
    progress_state: dict[str, int],
) -> None:
    wave_chars = ["~", "^", "*", "^", "~", "."]
    palette = [Fore.CYAN, Fore.BLUE, Fore.MAGENTA, Fore.GREEN, Fore.YELLOW, Fore.RED]
    frame_index = 0

    def build_wave() -> str:
        pieces = []
        for i in range(18):
            color = palette[(frame_index + i) % len(palette)]
            char = wave_chars[(frame_index + i) % len(wave_chars)]
            pieces.append(color_text(char, color))
        return "".join(pieces)

    while not stop_event.is_set():
        scanned = progress_state.get("scanned", 0)
        total = max(progress_state.get("total", 0), 1)
        percent = min(int(scanned * 100 / total), 100)
        wave = build_wave()
        status = color_text(f"{percent:3d}%", Fore.YELLOW) + "  " + color_text(
            f"{scanned}/{total}", Fore.GREEN
        )
        print(f"\r{message}  {status}  {wave}", end="", flush=True)
        frame_index = (frame_index + 1) % len(palette)
        time.sleep(0.12)
    print("\r" + " " * 140 + "\r", end="", flush=True)


def choose_language() -> None:
    global CURRENT_LANGUAGE

    print("==========================================")
    print(" Home Assistant Server DOS Tool")
    print("==========================================")
    print(LANGUAGES["zh"]["choose_language"])
    print(LANGUAGES["zh"]["language_menu"])

    choice = input("1/2/3: ").strip() or "1"
    mapping = {"1": "zh", "2": "en", "3": "ru"}
    CURRENT_LANGUAGE = mapping.get(choice, DEFAULT_LANGUAGE)


def render_logo() -> str:
    colors = [Fore.CYAN, Fore.BLUE, Fore.MAGENTA, Fore.GREEN, Fore.YELLOW, Fore.RED]
    colorful_text = "".join(
        color + char for color, char in zip(colors * 3, "HOME ASSISTANT")
    ) + Style.RESET_ALL

    logo_lines = LOGO_LINES[:]
    plain = "HOME ASSISTANT"
    target_line = logo_lines[7]
    start = target_line.index(plain)
    end = start + len(plain)
    logo_lines[7] = target_line[:start] + colorful_text + target_line[end:]
    return "\n".join(logo_lines)


@dataclass
class ServerConfig:
    host: str
    ssh_port: int
    username: str
    password: str
    ha_port: int = DEFAULT_HA_PORT

    @property
    def ha_url(self) -> str:
        return f"http://{self.host}:{self.ha_port}"


@dataclass
class DiscoveredHost:
    host: str
    ha_port: int
    name: str = ""

    @property
    def label(self) -> str:
        if self.name and self.name != self.host:
            return f"{self.host} ({self.name})"
        return self.host


def prompt_with_default(label: str, default: str) -> str:
    value = input(f"{label} [{default}]: ").strip()
    return value or default


def prompt_password(label: str, default: str) -> str:
    value = getpass.getpass(f"{label} {tr('default_hidden')}: ").strip()
    return value or default


def prompt_login_credentials() -> tuple[str, str]:
    username = prompt_with_default(tr("login_username"), DEFAULT_USERNAME)
    password = prompt_password(tr("login_password"), DEFAULT_PASSWORD)
    return username, password


def get_local_ipv4_addresses() -> list[str]:
    ordered: list[str] = []
    seen: set[str] = set()

    def add_address(address: str) -> None:
        if address in seen:
            return
        if address.startswith("127.") or address.startswith("169.254."):
            return
        seen.add(address)
        ordered.append(address)

    try:
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        probe.connect(("8.8.8.8", 80))
        add_address(probe.getsockname()[0])
        probe.close()
    except OSError:
        pass

    try:
        for family, _, _, _, sockaddr in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            if family == socket.AF_INET:
                add_address(sockaddr[0])
    except socket.gaierror:
        pass

    return ordered


def can_connect(host: str, port: int, timeout: float = SCAN_TIMEOUT) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def reverse_lookup(host: str) -> str:
    try:
        name, _, _ = socket.gethostbyaddr(host)
        return name
    except OSError:
        return ""


def scan_subnet_for_home_assistant(local_ip: str, ha_port: int) -> list[DiscoveredHost]:
    network = ipaddress.ip_network(f"{local_ip}/24", strict=False)
    hosts = [str(ip) for ip in network.hosts()]
    discovered: list[DiscoveredHost] = []

    scan_message = tr("scan_network", network=network.network_address, port=ha_port)
    print()
    stop_event = threading.Event()
    progress_state = {"scanned": 0, "total": len(hosts)}
    spinner = threading.Thread(
        target=run_loading_animation,
        args=(scan_message, stop_event, progress_state),
        daemon=True,
    )
    spinner.start()

    try:
        with ThreadPoolExecutor(max_workers=SCAN_WORKERS) as executor:
            future_map = {executor.submit(can_connect, host, ha_port): host for host in hosts}
            for future in as_completed(future_map):
                host = future_map[future]
                if future.result():
                    discovered.append(
                        DiscoveredHost(
                            host=host,
                            ha_port=ha_port,
                            name=reverse_lookup(host),
                        )
                    )
                progress_state["scanned"] += 1
    finally:
        stop_event.set()
        spinner.join(timeout=1)
        progress_state["scanned"] = progress_state["total"]
        print(
            color_text(scan_message, Fore.CYAN)
            + "  "
            + color_text("100%", Fore.YELLOW)
            + "  "
            + color_text(f"{progress_state['total']}/{progress_state['total']}", Fore.GREEN)
        )

    discovered.sort(key=lambda item: tuple(int(part) for part in item.host.split(".")))
    return discovered


def choose_discovered_host(hosts: list[DiscoveredHost]) -> str | None:
    if not hosts:
        print(f"\n{tr('no_hosts_found')}")
        return None

    print()
    print_panel_title(tr("found_hosts"))
    header = (
        f"{color_text(tr('host_number').ljust(6), Fore.CYAN)}"
        f"{color_text(tr('host_address').ljust(22), Fore.GREEN)}"
        f"{color_text(tr('host_name'), Fore.MAGENTA)}"
    )
    print(header)
    for index, item in enumerate(hosts, start=1):
        host_url = f"http://{item.host}:{item.ha_port}"
        host_name = item.name or "-"
        row = (
            f"{color_text((str(index) + '.').ljust(6), Fore.YELLOW)}"
            f"{color_text(host_url.ljust(22), Fore.GREEN)}"
            f"{color_text(host_name, Fore.MAGENTA, bright=False)}"
        )
        print(row)

    while True:
        choice = input(tr("choose_host")).strip()
        if not choice:
            return None
        if choice.isdigit():
            selected_index = int(choice)
            if 1 <= selected_index <= len(hosts):
                return hosts[selected_index - 1].host
        print(tr("invalid_selection"))


def choose_server_host(ha_port: int) -> str:
    local_ips = get_local_ipv4_addresses()
    if not local_ips:
        print(tr("cannot_detect_ip"))
        return prompt_manual_host()

    print(render_logo())
    print(tr("detected_ips"))
    for index, ip in enumerate(local_ips, start=1):
        print(f"{index}. {ip}")

    primary_ip = local_ips[0]
    discovered = scan_subnet_for_home_assistant(primary_ip, ha_port)
    selected_host = choose_discovered_host(discovered)
    if selected_host:
        return selected_host

    while True:
        print(tr("host_options"))
        choice = input(tr("host_option_prompt")).strip() or "1"
        if choice == "1":
            return prompt_manual_host()
        if choice == "2":
            discovered = scan_subnet_for_home_assistant(primary_ip, ha_port)
            selected_host = choose_discovered_host(discovered)
            if selected_host:
                return selected_host
        else:
            print(tr("invalid_selection"))


def prompt_manual_host() -> str:
    host = ""
    while not host:
        host = input(tr("manual_host")).strip()
        if not host:
            print(tr("manual_host_required"))
    return host


def prompt_server_config() -> ServerConfig:
    print(tr("welcome_login"))
    print(tr("fixed_port", port=DEFAULT_HA_PORT))

    host = choose_server_host(DEFAULT_HA_PORT)

    ssh_port_raw = prompt_with_default(tr("ssh_port"), str(DEFAULT_SSH_PORT))
    try:
        ssh_port = int(ssh_port_raw)
    except ValueError:
        print(tr("invalid_port", port=DEFAULT_SSH_PORT))
        ssh_port = DEFAULT_SSH_PORT

    username, password = prompt_login_credentials()

    return ServerConfig(
        host=host,
        ssh_port=ssh_port,
        username=username,
        password=password,
        ha_port=DEFAULT_HA_PORT,
    )


def connect_ssh(config: ServerConfig) -> paramiko.SSHClient:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        hostname=config.host,
        port=config.ssh_port,
        username=config.username,
        password=config.password,
        timeout=10,
        look_for_keys=False,
        allow_agent=False,
    )
    return client


def run_remote_command(client: paramiko.SSHClient, command: str) -> tuple[int, str, str]:
    stdin, stdout, stderr = client.exec_command(command)
    exit_code = stdout.channel.recv_exit_status()
    output = stdout.read().decode("utf-8", errors="replace").strip()
    error = stderr.read().decode("utf-8", errors="replace").strip()
    return exit_code, output, error


def show_session_header(config: ServerConfig) -> None:
    print(tr("login_success"))
    print(tr("server_line", host=config.host, port=config.ssh_port))
    print(tr("ha_line", url=config.ha_url))


def configure_wifi(client: paramiko.SSHClient, config: ServerConfig) -> None:
    print(tr("wifi_title"))
    wifi_name = input(tr("wifi_name")).strip()
    if not wifi_name:
        print(tr("wifi_name_empty"))
        return

    wifi_password = input(tr("wifi_password")).strip()
    if not wifi_password:
        print(tr("wifi_password_empty"))
        return

    command = f"nmcli device wifi connect {shell_quote(wifi_name)} password {shell_quote(wifi_password)}"
    print(tr("wifi_running"))
    exit_code, output, error = run_remote_command(client, command)

    if output:
        print(output)
    if error:
        print(error)

    if exit_code == 0:
        print(tr("wifi_success"))
        new_ip = show_wifi_connection_result(client)
        if new_ip:
            config.host = new_ip
    else:
        print(tr("wifi_failed", code=exit_code))


def show_wifi_connection_result(client: paramiko.SSHClient) -> str:
    print(tr("reading_ip"))
    command = """bash -lc '
ip_addr=$(ip -4 route get 1.1.1.1 2>/dev/null | awk "{print \\$7; exit}")
if [ -z "$ip_addr" ]; then
  ip_addr=$(hostname -I 2>/dev/null | awk "{print \\$1}")
fi
echo "CURRENT_WIFI_IP=$ip_addr"
ip -4 -brief addr
'"""
    exit_code, output, error = run_remote_command(client, command)

    ip_address = ""
    if output:
        print(output)
        for line in output.splitlines():
            if line.startswith("CURRENT_WIFI_IP="):
                ip_address = line.split("=", 1)[1].strip()

    if error:
        print(error)

    if exit_code != 0:
        print(tr("read_ip_failed", code=exit_code))
        return ""

    if not ip_address:
        print(tr("wifi_ip_missing"))
        return ""

    print(f"\n{tr('box_line')}")
    print(tr("new_ha_address"))
    print(f"http://{ip_address}:{DEFAULT_HA_PORT}")
    print(tr("box_line"))
    return ip_address


def restart_home_assistant(client: paramiko.SSHClient) -> None:
    print(tr("restart_ha"))
    command = "docker restart homeassistant"
    exit_code, output, error = run_remote_command(client, command)
    if output:
        print(output)
    if error:
        print(error)
    if exit_code == 0:
        print(tr("restart_ok"))
    else:
        print(tr("restart_fail", code=exit_code))


def show_ip_info(client: paramiko.SSHClient) -> None:
    print(tr("show_ip_title"))
    command = "hostname -I; echo; ip -brief addr"
    exit_code, output, error = run_remote_command(client, command)
    if output:
        print(output)
    if error:
        print(error)
    if exit_code != 0:
        print(tr("command_done", code=exit_code))


def show_system_info(client: paramiko.SSHClient) -> None:
    print(tr("show_system_title"))
    command = "hostnamectl; echo; ip -brief addr"
    exit_code, output, error = run_remote_command(client, command)
    if output:
        print(output)
    if error:
        print(error)
    if exit_code != 0:
        print(tr("command_done", code=exit_code))


def shell_quote(value: str) -> str:
    return "'" + value.replace("'", "'\"'\"'") + "'"


def open_home_assistant(config: ServerConfig) -> None:
    print(tr("opening_ha", url=config.ha_url))
    opened = webbrowser.open(config.ha_url)
    if opened:
        print(tr("browser_opened"))
    else:
        print(tr("browser_failed"))
    print(f"\n{tr('box_line')}")
    print(tr("ha_address_box"))
    print(config.ha_url)
    print(tr("box_line"))


def main_menu(client: paramiko.SSHClient, config: ServerConfig) -> None:
    while True:
        print(menu_header())
        if CURRENT_LANGUAGE == "zh":
            print(f"{color_text('1.', Fore.YELLOW)} 配置 WiFi")
            print(f"{color_text('2.', Fore.YELLOW)} 重启 Home Assistant")
            print(f"{color_text('3.', Fore.YELLOW)} 查看服务器 IP")
            print(f"{color_text('4.', Fore.YELLOW)} 打开 Home Assistant")
            print(f"{color_text('5.', Fore.YELLOW)} 查看系统信息")
            print(f"{color_text('0.', Fore.RED)} 退出程序")
        elif CURRENT_LANGUAGE == "en":
            print(f"{color_text('1.', Fore.YELLOW)} Configure WiFi")
            print(f"{color_text('2.', Fore.YELLOW)} Restart Home Assistant")
            print(f"{color_text('3.', Fore.YELLOW)} Show Server IP")
            print(f"{color_text('4.', Fore.YELLOW)} Open Home Assistant")
            print(f"{color_text('5.', Fore.YELLOW)} Show System Information")
            print(f"{color_text('0.', Fore.RED)} Exit")
        else:
            print(f"{color_text('1.', Fore.YELLOW)} Настроить WiFi")
            print(f"{color_text('2.', Fore.YELLOW)} Перезапустить Home Assistant")
            print(f"{color_text('3.', Fore.YELLOW)} Показать IP сервера")
            print(f"{color_text('4.', Fore.YELLOW)} Открыть Home Assistant")
            print(f"{color_text('5.', Fore.YELLOW)} Показать системную информацию")
            print(f"{color_text('0.', Fore.RED)} Выход")
        choice = input(tr("menu_prompt")).strip()

        if choice == "1":
            configure_wifi(client, config)
        elif choice == "2":
            restart_home_assistant(client)
        elif choice == "3":
            show_ip_info(client)
        elif choice == "4":
            open_home_assistant(config)
        elif choice == "5":
            show_system_info(client)
        elif choice == "0":
            print(tr("exit_program"))
            break
        else:
            print(tr("invalid_selection"))


def main() -> None:
    choose_language()
    print_announcement()
    config = prompt_server_config()

    try:
        socket.gethostbyname(config.host)
    except socket.gaierror:
        print(tr("resolving_failed", host=config.host))
        return

    client = None
    try:
        for attempt in range(1, MAX_LOGIN_ATTEMPTS + 1):
            try:
                print(tr("connecting", attempt=attempt, max_attempts=MAX_LOGIN_ATTEMPTS))
                client = connect_ssh(config)
                show_session_header(config)
                main_menu(client, config)
                break
            except paramiko.AuthenticationException:
                print(tr("auth_failed"))
                if attempt >= MAX_LOGIN_ATTEMPTS:
                    print(tr("max_retries"))
                    break
                print(tr("retry_credentials"))
                config.username, config.password = prompt_login_credentials()
            except (paramiko.SSHException, TimeoutError, socket.timeout, OSError) as exc:
                print(tr("connect_failed", error=exc))
                break
            finally:
                if client is not None:
                    client.close()
                    client = None
    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    main()
