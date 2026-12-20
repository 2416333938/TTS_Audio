[中文](README_CN.md)|English
# Overview

This project uses the MIMO API to synthesize text entered by teachers into audio paragraph by paragraph. It supports configuring the synthesis rate limit and paragraph interval, and outputs a WAV file.

# Environment Requirements

1. Windows is supported; other operating systems have not been verified.

2. Install the dependencies before running:

```bash
pip install -r requirements.txt
```

3. This project requires a network connection.

4. Run `main.py` to start the software.

5. The software interface uses both tkinter and PyQt5. Windows includes tkinter by default; Linux may require `python3-tk`.

# Usage Example

1. Create a `.env` file in the root directory and write `MIMO_API_KEY=your_MIMO_API_KEY`. <font color=red>The packaged software also requires this file, which must be placed in the same directory as the `.exe`.</font>

> The `.env` file is an external file placed in the same directory as the `.exe` or `.py` file.

2. Start the software, and you will see the menu interface:

![Menu interface](docs/images/菜单.png)

## Generate Audio

3. Click “Generate Audio” to open the synthesis interface:

![Synthesis interface](docs/images/合成音频.png)

Enter the text to synthesize in the text box, separating different paragraphs with two spaces. Then set “Word Interval” and “Synthesis Rate Limit” (the maximum number of files synthesized per second), and finally click `OK` to start.

4. The output file is `test_output.wav` in the root directory.

## Follow-along Playback

1. Click “Follow-along Recitation” in the menu to open the follow-along playback interface:

![Follow-along playback interface](docs/images/跟读播放.png)

Enter the text in the text box, separating the text to be read paragraph by paragraph with two spaces. Set the paragraph interval, then click “Start Reading”.

2. During playback, click “Pause”, “Continue”, “Previous”, or “Next” to control the playback.

# Project Details

1. Running the project creates an `Audio` folder for synthesized audio cache. If the folder becomes too large, you can delete it; regenerating after deletion may be slower.

> 1. After deleting the cache, regenerating `test_output.wav` requires requesting TTS again.
> 2. The `Audio` folder can be safely deleted.
> 3. This folder stores the audio files used to assemble `test_output.wav`.

2. The output file is `test_output.wav` in the root directory. For a packaged build, the output file is in the same directory as `main.exe`. <font color=red>Regenerating the file overwrites the existing file.</font>

# FAQ / Troubleshooting

## What should I do if the API Key is invalid?

Apply for a new API key, check whether the format is correct, and verify the `.env` filename, variable-name capitalization, path, spaces, account balance, `base_url`, and network/proxy settings.

## What should I do if synthesis fails or is rate-limited?

Try running the software again.

## `test_output.wav` is not generated

Check whether you have file read/write permissions, whether any paragraph was synthesized successfully, whether `Audio` is empty, whether the output file is in use, and whether the directory is writable.

## Chinese characters are garbled or the path contains spaces

Not tested.

## Regeneration is very slow after deleting `Audio`

Check the network and retry. Deleting the cache requires requesting TTS again, which may consume tokens again.

# Project Structure

```
.
├── main.py
├── synthesized_recording.py
├── Ui_synthesized_recording.py
├── Lead_reading.py
├── on.py
├── requirements.txt
├── .env
├── Audio/ # cache directory
├── LICENSE
├── .gitignore
├── docs/images/
└── test_output.wav # output file
```

# License

This project is open source under the [GNU General Public License v3.0](LICENSE).
Copyright (C) 2026 李天月.

# Sponsorship

If this project is helpful to you, you are welcome to voluntarily sponsor its maintenance.

> Sponsorship is a voluntary donation. It does not represent the purchase of a service, does not affect the project's continued open-source availability under GNU GPL v3.0, and does not constitute an additional warranty or a priority-support commitment.

- WeChat tip: [![View](docs/images/打赏.png)](https://cdn.luogu.com.cn/upload/image_hosting/58bf46x8.webp)
- WeChat transfer: [![View](docs/images/收款.png)](https://cdn.luogu.com.cn/upload/image_hosting/j21fsygr.webp)

The payment QR-code images are only for voluntary sponsorship. Please be aware of the risk of exposing personal information.

## Star History

<a href="https://www.star-history.com/?repos=2416333938%2Ftts_audio&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=2416333938/tts_audio&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=2416333938/tts_audio&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=2416333938/tts_audio&type=date&legend=top-left" />
 </picture>
</a>
