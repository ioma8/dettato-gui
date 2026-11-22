# dettato-gui

A fork of [kobimusic/dettato](https://github.com/kobimusic/dettato) with `uv` project tooling and a simple desktop GUI for converting audio to multi-track MIDI.

## Desktop app

Requires macOS, [Homebrew](https://brew.sh/) and [uv](https://docs.astral.sh/uv/). From the project folder:

```bash
brew install python@3.12 python-tk@3.12
uv sync --python /opt/homebrew/opt/python@3.12/bin/python3.12
uv run dettato-gui
```

Choose an MP3 or WAV with **Browse…**, then click **Proceed**. The first run downloads model weights. The app uses Apple Metal (MPS) when available, otherwise CPU, and shows progress in its log.

The MIDI is saved beside the audio in a folder named after the file. For example, `song.mp3` produces `song/song.mid`.

![Dettato desktop app](docs/figures/dettato-gui.png)

## Command line

```bash
uv run dettato song.mp3 -o out/
```

This writes `out/song.mid` and `out/song.json`. Some formats may require `ffmpeg` on your PATH.

## Notes

Python 3.10+ and PyTorch 2.2+ are required. MIDI preserves recorded timing without beat quantization. Instrument assignment can be imperfect, especially in dense mixes. Code and model weights are Apache-2.0; see [LICENSE](LICENSE), [NOTICE](NOTICE), and the [model cards](https://huggingface.co/collections/kobimusic/dettato) for model and dataset details.
