# ovos-microphone-plugin-pyaudio

An OpenVoiceOS microphone plugin that captures audio with PyAudio (PortAudio).
The entry point is `opm.microphone` → `ovos-microphone-plugin-pyaudio`.

## Map

| Path | Content |
|---|---|
| `ovos_microphone_plugin_pyaudio/__init__.py` | `PyAudioMicrophone` and the default device lookup |
| `ovos_microphone_plugin_pyaudio/version.py` | Version block that the release workflow rewrites |
| `pyproject.toml` | Metadata, dependencies and the entry point |
| `test/unittests/test_microphone.py` | Unit tests. They put a stub in place of `pyaudio` |
| `docs/` | User pages. `docs/check_examples.py` compares them with the source |
| `.github/workflows/` | CI. Every file except `conventional-label.yml` calls a workflow of `OpenVoiceOS/gh-automations` |

## Setup and checks

PyAudio compiles on Linux, so install `portaudio19-dev` first
(`system_deps` in `build_tests.yml`).

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest ruff==0.15.22
.venv/bin/pytest test                 # build_tests.yml, coverage.yml
.venv/bin/ruff check                  # lint.yml
python3 docs/check_examples.py        # docs tables and examples
```

`lint.yml` takes its ruff release from `gh-automations`. A ruff finding does not
fail the job. The job also runs `actionlint` on the workflow files, and an
`actionlint` finding fails it.

`opm-check.yml` checks that `ovos-plugin-manager` finds the entry point, imports
the class and accepts its interface.

## Rules

- Branch from `dev` and open the pull request against `dev`.
- A merge to `dev` publishes an alpha release (`release_workflow.yml`). A merge
  that changes only documentation publishes none. A `.py` file in `docs/` is not
  documentation for this rule.
- Do not edit `version.py`. Keep its `START_VERSION_BLOCK` and
  `END_VERSION_BLOCK` markers.
- Give each pull request a conventional commit title. `conventional-label.yml`
  adds the label from it.
- The tests run without audio hardware. Keep it that way.
- When you change a field or a default of `PyAudioMicrophone`, change the key
  table in `README.md`.
