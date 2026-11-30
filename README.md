# TaskNest

TaskNest is a small, offline command-line task tracker for Linux. It stores tasks
locally in SQLite and has no network access or third-party dependencies.

## Requirements

- Python 3.7 or newer (the application uses only Python's standard library)
- SQLite support in that Python build (included with most Linux Python packages)

TaskNest does not require root access or a distribution-specific package manager.
It can run on any Linux distribution that provides the required Python runtime;
it is not a standalone binary and cannot run on systems without Python.

## Run

From this directory:

```sh
./tasknest.py add "Read the documentation"
./tasknest.py list
./tasknest.py done 1
./tasknest.py remove 1
./tasknest.py --help
```

Task IDs are shown by `list` and by the confirmation after adding a task.
Removing a task deletes it immediately.

## Install for your user

Download and unpack `tasknest-0.1.0.tar.gz`, then run the installer from the
unpacked folder:

```sh
tar -xzf tasknest-0.1.0.tar.gz
cd tasknest-0.1.0
./install.sh
```

This installs the `tasknet` command to `~/.local/bin` and the GPL license text to
`$XDG_DATA_HOME/licenses/tasknest/` (or `~/.local/share/licenses/tasknest/` if
`XDG_DATA_HOME` is unset or relative). It does not need root access. Set
`TASKNET_INSTALL_DIR` to choose another executable directory.

Ensure `~/.local/bin` is in your `PATH`. If it is not, add this line to your
shell's startup file (for example `~/.profile`) and open a new terminal:

```sh
export PATH="$HOME/.local/bin:$PATH"
```

After installation, use `tasknet list` to see tasks, `tasknet add "Read the
documentation"` to add one, `tasknet done ID` to complete one, and
`tasknet remove ID` to delete one.

## License

TaskNest is licensed under the GNU General Public License, version 3 or (at
your option) any later version. See [LICENSE](LICENSE).

## Data location

TaskNest saves tasks to `tasks.db` in the `tasknest` subdirectory of
`$XDG_DATA_HOME`. When `XDG_DATA_HOME` is unset or is not an absolute path, it
uses `~/.local/share/tasknest/tasks.db`. The application keeps its data
directory private (mode `700`) and the database file private (mode `600`).

## Tests

Run the test suite with:

```sh
python3 -m unittest discover -s tests -v
```
