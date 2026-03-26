#!/bin/bash

PROJECT_ROOT="$(pwd)"
VENV_DIR="$PROJECT_ROOT/.venv"
PYTHON_BIN="${PYTHON_BIN:-python3}"

# Service settings.
# Make sure you've also changed ./install/open-bodycam.service if edited.
SERVICE_NAME="open-bodycam"
SERVICE_LOCATION="/opt/open-bodycam/"

RESET="\033[0m"
BLUE="\033[34m"
GREEN="\033[32m"
YELLOW="\033[33m"
RED="\033[31m"

timestamp() {
    date +"%Y-%m-%d %H:%M:%S"
}

info() {
    echo -e "${BLUE}[$(timestamp)] [INFO]${RESET} $*"
}

warn() {
    echo -e "${YELLOW}[$(timestamp)] [WARN]${RESET} $*"
}

error() {
    echo -e "${RED}[$(timestamp)] [ERROR]${RESET} $*" >&2
}

success() {
    echo -e "${GREEN}[$(timestamp)] [DONE]${RESET} $*"
}

check_requirement() {
    command -v "$1" >/dev/null 2>&1 || {
        error "Missing requirment: $1"
        exit 1
    }
}

setup_env() {
    info "Checking dependencies..."
    check_requirement "$PYTHON_BIN"
    success "python ✅"
    
    info "Installing libcamera and build dependencies"
    sudo apt update
    sudo apt install -y ffmpeg libcamera-dev python3-libcamera python3-opencv python3-dev python3-kms++ libcap-dev

    success "libcamera and build dependencies installed ✅"
    
    if [ ! -d "$VENV_DIR" ]; then
        info "Creating virtual environment at $VENV_DIR"
        "$PYTHON_BIN" -m venv --system-site-packages "$VENV_DIR"
    else
        info "Using existing virtual environment at $VENV_DIR"
    fi
    
    info "Entering virtual env..."
    . .venv/bin/activate
    info "Installing dependencies"
    pip install -r requirements.txt
    
    success "Installation complete ✅"
}

do_setup_service() {
    info "Placing service..."
    sudo mkdir ${SERVICE_LOCATION}
    sudo rsync -av --exclude ".git" . /opt/open-bodycam/ ${SERVICE_LOCATION}
    success "The system-level service is placed under ${SERVICE_LOCATION} ✅"
    
    info "Creating systemd service..."
    sudo cp ./install/${SERVICE_NAME}.service /etc/systemd/system/
    
    info "Reloading systemd daemon..."
    sudo systemctl daemon-reexec
    sudo systemctl daemon-reload
    
    info "Enabling service..."
    sudo systemctl enable ${SERVICE_NAME}
    
    sudo systemctl start ${SERVICE_NAME}
    success "Service started ✅"
    
    success "Systemd service installed ✅"
}

setup_service() {
    read -p "Do you want to install and enable system service (systemd)? [y/N]: " INSTALL_SERVICE
    
    if [[ "$INSTALL_SERVICE" =~ ^[Yy]$ ]]; then
        do_setup_service
        
        success "Setup complete with system service enabled ✅"
        info "The recorder will be started once the system is booted."
        info "You can edit the execution arguments in ${SERVICE_LOCATION}start.sh"
    else
        info "Skipping systemd setup"
        success "Setup complete ✅"
        info "Run source ./.venv/bin/activate and python3 -m obc --help"
        info "to see the options!"
    fi
}


setup_env
setup_service
