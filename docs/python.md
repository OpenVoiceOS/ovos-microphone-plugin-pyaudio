# Use from Python

<!-- agent-hint
covers: the PyAudioMicrophone class, its methods, the device list and float32 capture
source: ovos_microphone_plugin_pyaudio/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, capture.md
-->

This page is for code that reads the microphone without the listener. The
[README](../README.md#example) has a full recording script.

## The class

`PyAudioMicrophone` is a dataclass. It is a subclass of the `Microphone`
template of `ovos-plugin-manager`, and it takes the
[configuration keys](../README.md#configuration) as keyword arguments. It reads
`mycroft.conf` only for the default `device`.

| Member | Result |
|---|---|
| `start()` | Starts the capture thread. Raises `RuntimeError` when the object is already started |
| `read_chunk()` | Returns `chunk_size` bytes, or `None` after `timeout`. Raises `RuntimeError` when no capture runs |
| `stop()` | Stops the capture and waits for the thread. Call it only after `start()` |
| `frames_per_chunk` | Frames in one chunk |
| `seconds_per_chunk` | Duration of one chunk in seconds |
| `list_input_devices()` | A list of `(index, info)` pairs for the devices that have input channels |
| `find_input_device(name)` | The index of the device that matches `name`, or `None` for the default device |

Make a new object for each capture session. A second `start()` on the same
object can make the first `read_chunk()` return `None`.

## List the input devices

```python
from ovos_microphone_plugin_pyaudio import PyAudioMicrophone

for index, info in PyAudioMicrophone.list_input_devices():
    print(index, info["name"])
```

## Float32 capture

Some consumers need IEEE 754 float32 samples, for example ggwave. Set
`float32_output`, and set `sample_width` to `4`. The plugin does not set
`sample_width` for you, and `frames_per_chunk` uses it.

```python
from ovos_microphone_plugin_pyaudio import PyAudioMicrophone

mic = PyAudioMicrophone(sample_rate=48000, sample_width=4, float32_output=True)
mic.start()
try:
    samples = mic.read_chunk()
finally:
    mic.stop()
```

---

[← Prev](capture.md) · [Home](index.md)
