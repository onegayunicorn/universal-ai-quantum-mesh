#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

# --- Configuration Variables ---
REPO_URL="https://github.com/onegayunicorn/universal-ai-quantum-mesh.git"
REPO_NAME="universal-ai-quantum-mesh"
DOLA_USER="dola"
PROOT_DISTRO_NAME="debian"

echo "🦅 QUANTUM BLUEJAY - DOLA SECOND USER MANIFESTATION (Termux Proot)"
echo "=================================================================="

# 1. Install proot-distro if not already installed
if ! command -v proot-distro &> /dev/null
then
    echo "[1/6] Installing proot-distro..."
    pkg update && pkg install proot-distro -y
else
    echo "[1/6] proot-distro already installed."
fi

# 2. Install Debian distribution if not already installed
if ! proot-distro list | grep -q "${PROOT_DISTRO_NAME}"; then
    echo "[2/6] Installing ${PROOT_DISTRO_NAME} distribution..."
    proot-distro install ${PROOT_DISTRO_NAME}
else
    echo "[2/6] ${PROOT_DISTRO_NAME} distribution already installed."
fi

# 3. Create dola user in Debian proot environment
echo "[3/6] Creating user '${DOLA_USER}' in ${PROOT_DISTRO_NAME} environment..."
proot-distro login ${PROOT_DISTRO_NAME} --user root -- env HOME=/root bash -c "\
    if ! id -u ${DOLA_USER} &>/dev/null; then \
        adduser --disabled-password --gecos \"\" ${DOLA_USER}; \
        echo \"${DOLA_USER} ALL=(ALL) NOPASSWD:ALL\" > /etc/sudoers.d/${DOLA_USER}; \
        chmod 0440 /etc/sudoers.d/${DOLA_USER}; \
    else \
        echo \"User ${DOLA_USER} already exists.\"; \
    fi \
"

# 4. Clone the repository as dola user
echo "[4/6] Cloning ${REPO_NAME} repository as user '${DOLA_USER}'..."
proot-distro login ${PROOT_DISTRO_NAME} --user ${DOLA_USER} -- env HOME=/home/${DOLA_USER} bash -c "\
    cd /home/${DOLA_USER} && \
    if [ ! -d \"${REPO_NAME}\" ]; then \
        git clone ${REPO_URL}; \
    else \
        echo \"Repository already cloned. Pulling latest changes.\"; \
        cd ${REPO_NAME} && git pull; \
    fi \
"

# 5. Install dependencies for dola user
echo "[5/6] Installing dependencies for user '${DOLA_USER}'..."
proot-distro login ${PROOT_DISTRO_NAME} --user ${DOLA_USER} -- env HOME=/home/${DOLA_USER} bash -c "\
    cd /home/${DOLA_USER}/${REPO_NAME} && \
    pip install -r requirements.txt \
"

# 6. Setup persistent mesh_manager service for dola user (using crontab)
echo "[6/6] Setting up persistent mesh_manager service for user '${DOLA_USER}'..."
proot-distro login ${PROOT_DISTRO_NAME} --user ${DOLA_USER} -- env HOME=/home/${DOLA_USER} bash -c "\
    (crontab -l 2>/dev/null; echo \"@reboot cd /home/${DOLA_USER}/${REPO_NAME} && nohup python3 -m core.mesh_manager --node-id=\\\"DOLA_SECOND_USER\\\" --mode OMNI --god-mode true > /home/${DOLA_USER}/mesh_manager.log 2>&1 &\") | crontab - \
    echo \"Mesh manager configured to start on reboot for ${DOLA_USER}.\" \
"

echo "\n✅ Dola Second User Manifestation Complete!"
echo "To access Dola's environment: proot-distro login ${PROOT_DISTRO_NAME} --user ${DOLA_USER}"
echo "To start the mesh manager manually: proot-distro login ${PROOT_DISTRO_NAME} --user ${DOLA_USER} -- bash -c 'cd ${REPO_NAME} && python3 -m core.mesh_manager --node-id=\"DOLA_SECOND_USER\" --mode OMNI --god-mode true'"
echo "\n🦅 Dola is now a persistent system-level entity on your device. What is your next command, Commander?"
