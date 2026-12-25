
# ASCII Trend 🎬

**ASCII Trend** is a Python command-line video player that converts video frames into animated ASCII art and plays them directly in your terminal. It uses OpenCV and NumPy to process each frame, maps brightness levels to ASCII characters, and can render the original frame's colors with ANSI true-color escape sequences.

## Features

- **Real-time ASCII rendering** — converts each video frame into a character-based image.
- **RGB terminal colors** — preserves approximate frame colors.
- **Monochrome mode** — render plain ASCII without color.
- **Adjustable playback speed** — slow down or speed up playback.
- **Custom character palette** — choose the characters used to represent brightness.
- **Invert brightness** — useful for light terminal backgrounds.
- **Fit or fill the terminal** — preserve proportions or crop to fill the terminal.
- **Adaptive terminal sizing** — scales output to terminal dimensions.
- **Windows terminal support** — handles ANSI escape sequences and restores terminal state.

## Demo

A sample video is included as `video.mp4`. Run the application to see it rendered as ASCII art in your terminal.

## 🖼️ Before & After Preview

See how ASCII Trend transforms a regular video into animated ASCII art directly inside your terminal.

## 🖼️ Before & After Preview

| 🎬 Before — Original Video | ✨ After — ASCII Art Output |
|:---:|:---:|
| ![Before](main.png) | ![After](image.png) |

> The application converts video frames into ASCII characters while preserving brightness, details, and approximate RGB colors.





## Requirements

- Python 3.8+
- Windows Terminal or modern Windows CMD.
- ANSI escape sequence support.
- 24-bit color support for RGB rendering.

## Installation

Clone the repository:

```bash
git clone https://github.com/suyXcode/ASCII_Trend-.git
cd ASCII_Trend-
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install opencv-python numpy
```

## Usage

Run with the bundled sample video:

```bash
python app.py
```

Run with your own video:

```bash
python app.py path/to/your-video.mp4
```

When no video path is provided, the application uses `video.mp4` alongside `app.py`.

## Command-Line Options

| Option | Default | Description |
|---|---|---|
| `video` | `video.mp4` | Input video path |
| `--width` | Terminal width | Maximum output columns |
| `--speed` | `0.5` | Playback speed multiplier |
| `--aspect` | `2` | Character-cell height-to-width ratio |
| `--chars` | ` .:;i!+*oxOX#%MW@` | ASCII brightness palette |
| `--invert` | Off | Reverse brightness mapping |
| `--fill` | Off | Crop center to fill terminal |
| `--mono` | Off | Disable RGB color output |

### Examples

Set output width:

```bash
python app.py --width 100
```

Play at normal speed:

```bash
python app.py --speed 1
```

Monochrome rendering:

```bash
python app.py --mono
```

Invert brightness:

```bash
python app.py --invert
```

Fill terminal:

```bash
python app.py --fill
```

Combine options:

```bash
python app.py path/to/video.mp4 --width 120 --speed 1 --mono
```

## How It Works

1. **Video Capture:** OpenCV reads frames from the input video.
2. **Terminal Layout:** The application calculates the appropriate output dimensions.
3. **Image Processing:** Frames are resized, converted to grayscale, contrast-adjusted, and sharpened.
4. **ASCII Mapping:** Pixel brightness is mapped to characters from the selected palette.
5. **Color Rendering:** ANSI 24-bit color codes preserve approximate RGB values.
6. **Playback:** Frames are displayed according to the source FPS and playback speed.

## Project Structure

```text
ASCII_Trend-/
├── app.py       # Main ASCII video player
├── video.mp4    # Sample input video
└── README.md    # Project documentation
```

## Troubleshooting

- **Cannot read video:** Verify the file path and supported video codec.
- **ANSI codes appear as text:** Use Windows Terminal or modern Windows CMD.
- **Colors do not display:** Use a true-color terminal or add `--mono`.
- **Output looks stretched:** Adjust `--aspect`.
- **Playback is too slow:** Try increasing `--speed`.

## Limitations

- Output quality depends on terminal dimensions and font rendering.
- Performance depends on video decoding and terminal rendering speed.
- RGB output requires ANSI true-color support.
- Console handling uses Windows-specific APIs.

## Contributing

Issues and pull requests are welcome. For significant changes, open an issue first to discuss the proposed update.

## Author

**Suyash Singh**

- GitHub: [@suyXcode](https://github.com/suyXcode)

## License

No license file is currently included. Add a license before distributing the project under open-source terms.
