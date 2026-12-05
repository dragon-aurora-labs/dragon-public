# Upgrade and Uninstall

## Upgrade (source checkout)

```powershell
cd <DRAGON checkout>
git pull --ff-only
./install.ps1 -Write
dragon doctor
```

`install.ps1` is idempotent and rewrites only the managed launcher. Project adapters are
upgraded per project:

```powershell
dragon install --project <project> --platform auto --write
```

Existing checkpoint schema `dragon3-checkpoint/1` remains valid. Back up first:

```powershell
dragon backup --project <project>
```

## Upgrade (wheel)

```powershell
python -m pip install --no-deps --force-reinstall <new-wheel>
dragon --version
```

## Uninstall

Project adapters (managed files only, with backup):

```powershell
cd <project>
dragon uninstall --dry-run     # list
dragon uninstall --write       # remove managed blocks/files
```

Launcher:

```powershell
./install.ps1 -Uninstall -DryRun
./install.ps1 -Uninstall -Write
```

The launcher is removed only if it contains the DRAGON managed marker. Host configuration,
models, credentials and unrelated project files are not touched.

## Rollback

Restore adapter files from `docs/dragon/adapter-backups/` or
`docs/dragon/uninstall-backup-<timestamp>/`. If the CLI itself is broken, use the previous
wheel or `git checkout <previous-commit>` and rebuild.
