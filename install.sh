#!/bin/sh
set -eu

if [ -z "${HOME:-}" ]; then
    printf '%s\n' "install.sh: HOME is not set" >&2
    exit 1
fi

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
install_dir=${TASKNET_INSTALL_DIR:-${TASKNEST_INSTALL_DIR:-"$HOME/.local/bin"}}
data_home=${XDG_DATA_HOME:-"$HOME/.local/share"}

case "$data_home" in
    /*) ;;
    *) data_home="$HOME/.local/share" ;;
esac

mkdir -p "$install_dir" "$data_home/licenses/tasknest"
install -m 755 "$script_dir/tasknest.py" "$install_dir/tasknet"
install -m 644 "$script_dir/LICENSE" "$data_home/licenses/tasknest/LICENSE"

printf 'Installed tasknet to %s/tasknet\n' "$install_dir"
printf 'Installed GPL license to %s/licenses/tasknest/LICENSE\n' "$data_home"

case ":${PATH:-}:" in
    *":$install_dir:"*) ;;
    *) printf 'Add %s to your PATH to run tasknet from any directory.\n' "$install_dir" ;;
esac
