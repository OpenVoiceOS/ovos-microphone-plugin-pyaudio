# ovos-microphone-plugin-pyaudio

<!-- agent-hint
covers: what the plugin does, install, mycroft.conf block, config keys and a capture example
source: ovos_microphone_plugin_pyaudio/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) microphone plugin captures
audio with [PyAudio](https://people.csail.mit.edu/hubert/pyaudio/), the Python
bindings for PortAudio. The listener reads raw PCM chunks from the plugin. The
plugin does not depend on `speech_recognition`.

## Install

PyPI has prebuilt PyAudio packages for Windows, but not for every Python version
or processor. On Linux and macOS, and on Windows without a prebuilt package, the
install compiles PyAudio. You then need a C compiler and the PortAudio
development files.

On Debian and Ubuntu:

```bash
sudo apt install python3-dev portaudio19-dev
```

On macOS with Homebrew:

```bash
brew install portaudio
```

Then install the plugin in the environment that runs OpenVoiceOS:

```bash
uv pip install --prerelease=allow ovos-microphone-plugin-pyaudio
```

Every release of this package on PyPI is a prerelease, so the command has
`--prerelease=allow`.

## Configuration

Select the plugin in `mycroft.conf`, then restart the listener. The block with
the plugin name is optional.

```json
{
  "listener": {
    "microphone": {
      "module": "ovos-microphone-plugin-pyaudio",
      "ovos-microphone-plugin-pyaudio": {
        "device": "default"
      }
    }
  }
}
```

Put each key in the `ovos-microphone-plugin-pyaudio` block. The block also takes
[`fallback_module`](docs/capture.md#fallback-plugin). Any other key that is not in
this table stops the plugin from loading.

| Key | Default | Effect |
|---|---|---|
| `device` | `listener.device`, else `"default"` | Input device: a name, a part of a name, a regular expression or an index |
| `period_size` | `1024` | Frames that the plugin reads from PortAudio in one call |
| `timeout` | `5.0` | Seconds that `read_chunk()` waits before it returns `None` |
| `multiplier` | `1.0` | Gain for integer audio |
| `float32_output` | `false` | Capture 32-bit float samples |
| `muted` | `false` | Deliver silence in place of the captured audio |
| `queue_maxsize` | `8` | Chunks in the buffer. A full buffer drops the oldest chunk |
| `sample_rate` | `16000` | Sample rate in Hz |
| `sample_width` | `2` | Bytes in one sample |
| `sample_channels` | `1` | Number of channels |
| `chunk_size` | `4096` | Bytes in one chunk |

The plugin does not read `listener.sample_rate`.
[How capture works](docs/capture.md) gives the rules for devices, formats, gain
and errors.

## Example

This script records about 5 seconds from the configured device to `test.wav`.

```python
import wave

from ovos_microphone_plugin_pyaudio import PyAudioMicrophone

mic = PyAudioMicrophone()
chunks = int(5 / mic.seconds_per_chunk)
mic.start()
try:
    with wave.open("test.wav", "wb") as wav:
        wav.setnchannels(mic.sample_channels)
        wav.setsampwidth(mic.sample_width)
        wav.setframerate(mic.sample_rate)
        for _ in range(chunks):
            chunk = mic.read_chunk()
            if chunk is None:
                break
            wav.writeframes(chunk)
finally:
    mic.stop()
```

## Documentation

| Page | What you get there |
|---|---|
| [How capture works](docs/capture.md) | Device selection, sample formats, gain, buffer and errors |
| [Use from Python](docs/python.md) | The class, its methods, the device list and float32 capture |
| [Microphone plugins, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/mic-plugins/) | The other microphone plugins and how to select one |

## Related projects

- [ovos-microphone-plugin-sounddevice](https://github.com/OpenVoiceOS/ovos-microphone-plugin-sounddevice)
- [ovos-microphone-plugin-alsa](https://github.com/OpenVoiceOS/ovos-microphone-plugin-alsa)
- [ovos-microphone-plugin-files](https://github.com/OpenVoiceOS/ovos-microphone-plugin-files)

## License

[Apache-2.0](LICENSE)
