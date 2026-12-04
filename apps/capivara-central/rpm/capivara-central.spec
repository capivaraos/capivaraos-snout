Name:           capivara-central
Version:        0.2.3
Release:        2%{?dist}.snout
Summary:        COS Dev Center — onboarding do CapivaraOS Snout

# The app is GPLv3; the "COS Dev" icon is a reserved trademark.
License:        GPL-3.0-or-later AND LicenseRef-CapivaraOS-Trademark
URL:            https://capivaraos.org
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

# GTK4/libadwaita interface (native to GNOME) with a PyGObject backend;
# privileged installs use polkit.
Requires:       python3-gobject
Requires:       gtk4
Requires:       libadwaita
Requires:       polkit
Requires:       flatpak
# curl: used by the mise installer ("Trilhas de linguagem" card).
Requires:       curl
# git: global hook template of the "GitHub CLI + pre-commit" card.
Requires:       git
# pciutils: lspci, used by the GPU card to find the graphics card.
Requires:       pciutils
# podman: Open WebUI runs in a rootless container ("Ferramentas de dev" card).
Requires:       podman
# ptyxis: default GNOME/Fedora terminal, for the interactive gh login.
Requires:       ptyxis

%description
COS Dev Center é o app de onboarding em português do CapivaraOS Snout. No
primeiro boot, oferece instalar em um clique os extras opcionais da estação de
desenvolvimento — IA local (Ollama + Alpaca + extensão Continue), trilhas de
linguagem (mise), GPU, ferramentas de dev e gh + pre-commit. Interface nativa
do GNOME (GTK4/libadwaita); as etapas que exigem administrador são autenticadas
por polkit. O app nunca roda como root.

%prep
%autosetup -n %{name}-%{version}

%build
# Nothing to compile: Python/GTK application.

%install
# --- Application code (Python) ---
install -d %{buildroot}%{_datadir}/%{name}
install -m0644 capivara-central.py %{buildroot}%{_datadir}/%{name}/capivara-central.py
install -m0644 backend.py          %{buildroot}%{_datadir}/%{name}/backend.py

# --- Launcher in /usr/bin ---
install -Dm0755 capivara-central %{buildroot}%{_bindir}/capivara-central

# --- Helpers in /usr/libexec ---
install -Dm0755 libexec/setup-ai                %{buildroot}%{_libexecdir}/%{name}/setup-ai
install -Dm0755 libexec/install-ai-system       %{buildroot}%{_libexecdir}/%{name}/install-ai-system
install -Dm0755 libexec/setup-langs             %{buildroot}%{_libexecdir}/%{name}/setup-langs
install -Dm0755 libexec/setup-gpu               %{buildroot}%{_libexecdir}/%{name}/setup-gpu
install -Dm0755 libexec/install-gpu-system      %{buildroot}%{_libexecdir}/%{name}/install-gpu-system
install -Dm0755 libexec/setup-devtools          %{buildroot}%{_libexecdir}/%{name}/setup-devtools
install -Dm0755 libexec/install-devtools-system %{buildroot}%{_libexecdir}/%{name}/install-devtools-system
install -Dm0755 libexec/setup-gh                %{buildroot}%{_libexecdir}/%{name}/setup-gh
install -Dm0755 libexec/install-gh-system       %{buildroot}%{_libexecdir}/%{name}/install-gh-system
install -Dm0755 libexec/setup-upgrade           %{buildroot}%{_libexecdir}/%{name}/setup-upgrade
install -Dm0755 libexec/upgrade-system          %{buildroot}%{_libexecdir}/%{name}/upgrade-system

# --- polkit action ---
install -Dm0644 data/org.capivaraos.central.policy \
    %{buildroot}%{_datadir}/polkit-1/actions/org.capivaraos.central.policy

# --- .desktop and icon ---
install -Dm0644 data/org.capivaraos.Central.desktop \
    %{buildroot}%{_datadir}/applications/org.capivaraos.Central.desktop
for S in 48 64 128 256 512; do
    install -Dm0644 data/org.capivaraos.Central-${S}.png \
        %{buildroot}%{_datadir}/icons/hicolor/${S}x${S}/apps/org.capivaraos.Central.png
done

# --- First-boot autostart (through /etc/skel; opens once, at the first login) ---
install -Dm0644 data/org.capivaraos.Central-autostart.desktop \
    %{buildroot}%{_sysconfdir}/skel/.config/autostart/org.capivaraos.Central.desktop

%files
%license LICENSE
%doc README.md
%{_datadir}/%{name}/
%{_bindir}/capivara-central
%{_libexecdir}/%{name}/
%{_datadir}/polkit-1/actions/org.capivaraos.central.policy
%{_datadir}/applications/org.capivaraos.Central.desktop
%{_datadir}/icons/hicolor/*/apps/org.capivaraos.Central.png
%{_sysconfdir}/skel/.config/autostart/org.capivaraos.Central.desktop

%changelog
* Tue Dec 01 2026 CapivaraOS Bot <capivaraos-bot@users.noreply.github.com> - 0.2.3-2.snout
- The GPU card checks the signature of the RPM Fusion release packages and
  stops if they cannot be verified, downloaded or installed.
- The GPU card identifies NVIDIA and AMD graphics cards by their PCI vendor
  ID. Other graphics cards no longer get the AMD packages.

* Mon Sep 21 2026 CapivaraOS Bot <capivaraos-bot@users.noreply.github.com> - 0.2.3-1.snout
- Ícone do COS Dev regenerado do master de fundo TRANSPARENTE
  (brand-assets/cos-dev-icon.png), sem xadrez/fundo — tamanhos 48/64/128/256/512.
  Portado do Pup 2.x (asset de marca comum às 3 spins).
- Fix do Docker no Fedora recém-lançado (install-devtools-system): o repo do Docker
  demora a publicar o dir da versão nova (F45 = 404); a função install_docker agora
  sonda fed..fed-3 por curl e fixa o baseurl na versão mais recente publicada, ou
  avisa e segue sem derrubar o card (podman continua disponível). Portado do Pup 2.x.
  Revisar no GA do F45.

* Sat Sep 19 2026 CapivaraOS Bot <capivaraos-bot@users.noreply.github.com> - 0.2.2-1.snout
- Guard de "instalação em andamento": as ações que usam dnf (IA local, GPU,
  ferramentas de dev, gh, download do upgrade) falham RÁPIDO com aviso claro se já
  houver uma transação dnf em curso, em vez de ficar preso em "Waiting for a lock"
  (achado do teste: a IA local, pesada por ROCm no F45, ainda rodava). Novo
  Backend._dnf_busy() via pgrep.
- IA local: descrição avisa que no F45 o Ollama já inclui a aceleração AMD (ROCm)
  e baixa vários GB (decisão Opção 1). Card "Ligar GPU" refocado em NVIDIA/CUDA
  (AMD já vem com a IA local). Revisar no GA do F45.

* Sat Sep 19 2026 CapivaraOS Bot <capivaraos-bot@users.noreply.github.com> - 0.2.1-1.snout
- Folha de seleção (Trilhas de linguagem / Ferramentas de dev) agora PRÉ-MARCA e
  trava os itens já instalados (com o rótulo "instalado"), e o botão "Instalar
  selecionadas" só habilita quando há um item NOVO marcado — não reinstala o que
  já existe. Pedido no teste em VM da alpha2. Backend ganhou installed_lang_keys()
  e installed_tool_keys(). (Validação da UI GTK do PROD-117 em VM: OK.)

* Sat Sep 19 2026 CapivaraOS Bot <capivaraos-bot@users.noreply.github.com> - 0.2.0-1.snout
- Port do COS Dev Center para o Snout (GNOME) — PROD-117. UI reescrita de
  QML/Kirigami para GTK4/libadwaita (Adw.NavigationView + PreferencesPage/
  ActionRow; folha de progresso e diálogos em Adw.Dialog/AlertDialog). Backend
  portado de PySide6/QProcess para PyGObject/Gio.Subprocess, reaproveitando a
  lógica de estado e TODOS os helpers shell (setup-*/install-*-system) e a polkit
  action. Terminal do "Entrar no GitHub" passa a Ptyxis (fallback gnome-terminal).
  Autostart e .desktop ajustados para GNOME (OnlyShowIn=GNOME). Mesmos cards do
  Marsh: IA local, Trilhas de linguagem, Ligar GPU, Ferramentas de dev, gh +
  pre-commit, e o card "Atualizar o CapivaraOS" (via capivaraos-upgrade, PROD-116).
  Requires: python3-gobject, gtk4, libadwaita (no lugar de pyside6/kirigami/konsole).
