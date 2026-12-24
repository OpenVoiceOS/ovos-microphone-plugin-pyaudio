# How capture works

<!-- agent-hint
covers: device selection, sample formats, gain, buffering, capture errors and fallback
source: ovos_microphone_plugin_pyaudio/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, python.md
-->

This page tells you how the plugin selects a device and turns its audio into
chunks. Read it when capture does not give the audio that you expect.

## Device selection

The plugin takes the `device` value from the first of these that is set:

1. `listener.microphone.ovos-microphone-plugin-pyaudio.device`
2. `listener.device`
3. `"default"`

It then finds the input device:

| `device` value | Result |
|---|---|
| `"default"`, an empty string or `null` | The default input device of PortAudio |
| An integer, or a string of digits | The device with that index. The plugin does not check the index |
| Other text | The first input device that matches |

For other text, the plugin tries these matches in order. All of them ignore
letter case.

1. The full device name.
2. A part of the device name.
3. A regular expression.

When no device matches, the plugin logs a warning and uses the default input
device. To see the device names, use the [device list](python.md#list-the-input-devices).

## Sample formats

`sample_width` selects the PyAudio format.

| `sample_width` | PyAudio format |
|---|---|
| `1` | `paInt8` |
| `2` | `paInt16` |
| `3` | `paInt24` |
| `4` | `paInt32` |

`float32_output` selects `paFloat32` for every `sample_width`. The listener
reads each chunk as integer PCM, so keep `float32_output` set to `false` for the
listener.

The plugin does not resample audio or convert channels. It asks PortAudio for
the `sample_rate` and `sample_channels` that you set.

## Gain

`multiplier` changes the volume of integer audio. The plugin ignores it when
`float32_output` is `true`. The gain uses the Python `audioop` module. When
Python cannot import `audioop`, the plugin ignores `multiplier` and logs
nothing. Some Python versions have no `audioop` in the standard library. For
them, `ovos-plugin-manager` 2.1.1 and later depends on the `audioop-lts` package,
which supplies the module.

## Buffer

A capture thread reads `period_size` frames at a time. It joins them into chunks
of `chunk_size` bytes and puts each chunk in a queue. The queue holds
`queue_maxsize` chunks, and at least 1. When the queue is full, the plugin drops
the oldest chunk, so the reader gets recent audio.

With the default format, one chunk holds 2048 frames, which is 0.128 seconds.

The plugin does not raise an error on an input overflow of PortAudio.

## Capture errors

The capture thread opens the device, and `start()` does not wait for it. When the
device does not open, or a read fails, the plugin logs `PyAudio microphone error` and
stops the capture. `start()` raises no error for this. A `read_chunk()` call
that already waits returns `None` after `timeout`. The next call raises
`RuntimeError` with the text `Not running`.

A `sample_width` that is not in the table has the same result, unless
`float32_output` is `true`.

## Fallback plugin

A microphone block can name a `fallback_module`. `ovos-plugin-manager` loads
that module when the plugin does not load. A device that does not open is not a
load failure, so it starts no fallback.

The default OpenVoiceOS configuration names this plugin as the
`fallback_module` of `ovos-microphone-plugin-sounddevice`. Some
`ovos-plugin-manager` releases follow a fallback only when
`listener.microphone` has a block for the fallback module. An empty block is
enough:

```json
{
  "listener": {
    "microphone": {
      "ovos-microphone-plugin-pyaudio": {}
    }
  }
}
```

---

[Home](index.md) · [Next →](python.md)
