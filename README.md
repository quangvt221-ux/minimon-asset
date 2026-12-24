# minimon-asset

Kho asset của game **Minimon**. **GitHub là bản chính**, Google Drive là bản sao.

## Cấu trúc
| Thư mục | Nội dung |
|---|---|
| `Field/` | Ảnh nền sân đấu |
| `Icon/` | Atlas icon |
| `Item/` | Icon vật phẩm, chỉ số |
| `VFX/` | Sprite sheet hiệu ứng (kỹ năng, trạng thái, hệ) |
| `manifest.json` | Danh sách file: `size`, `sha256`, `v` (8 ký tự đầu sha), `w`/`h` (PNG). **Tự sinh, không sửa tay.** |
| `tools/build_manifest.py` | Script sinh manifest (chỉ dùng Python chuẩn) |
| `drive/AssetSync.gs` | Apps Script đồng bộ GitHub → Drive |
| `.github/workflows/manifest.yml` | Mỗi lần push, tự cập nhật `manifest.json` |

## Quy trình đổi asset
1. Thêm / thay file trong đúng thư mục, commit lên `main`.
2. GitHub Actions tự cập nhật `manifest.json` (hoặc chạy tay `python3 tools/build_manifest.py`).
3. Apps Script `syncAssets()` chạy mỗi 30 phút, chép file mới/đổi sang Drive (giữ nguyên ID file khi ghi đè).
4. **Không sửa asset trực tiếp trên Drive**: lần đồng bộ sau sẽ ghi đè.

## Dùng trong game
- URL gốc: `https://raw.githubusercontent.com/quangvt221-ux/minimon-asset/main/<đường dẫn>?v=<v trong manifest>`
- Hoặc CDN: `https://cdn.jsdelivr.net/gh/quangvt221-ux/minimon-asset@main/<đường dẫn>` (cache lâu, nên dùng tag/commit khi phát hành).
- Tham số `?v=` lấy từ `manifest.json` để trình duyệt tải lại khi file đổi.
- Dự phòng: nếu GitHub lỗi thì dùng link Drive (ID file lấy từ `assetDriveIds()`).

## Quy ước tên
Không dấu, không khoảng trắng; vật phẩm theo ID (`IT001.png`), sheet hiệu ứng theo mã (`F105_status2.png`).
File `Field/Gemini_Generated_Image_taij5htaij5htaij.png` nên đổi tên mô tả (ví dụ `Field/<TenSan>.png`) và cập nhật chỗ đang dùng.


## Minimon Pixel / HD Cartoon production

The Minimon-specific NB3 Pixel Character Craft integration is documented in
[`tools/pixelcraft/README.md`](tools/pixelcraft/README.md). It supports both True Pixel Art
and HD Cartoon while preserving the Minimon output contract: 8x6 grid, 300x300 cells,
2400x1800 RGBA sheet, 6px safe margins and a separate 128x128 avatar.

- [ChatGPT production workflow](tools/pixelcraft/CHATGPT_WORKFLOW.md)
- [Minimon production profile](tools/pixelcraft/minimon_profile.json)
- [SpriteSheet QC validator](tools/pixelcraft/qc_sprite.py)
- [Upstream dependency / license notes](tools/pixelcraft/UPSTREAM.md)

Run QC locally with Python and Pillow:

```bash
python -m pip install Pillow
python tools/pixelcraft/qc_sprite.py --sheet path/to/Character.png --avatar path/to/Character_avatar.png --report build/Character_qc.json
```

The NB3 upstream project is an external dependency; it is not copied into this repository.


## Minimon Pixel Craft — two workflows

The NB3 integration supports both new-character creation and parallel Pixel Art conversion of the existing library:

1. **New characters:** HD Cartoon or True Pixel Art, 8x6, 300x300 per frame, 2400x1800 RGBA master. The owner manually resizes for 256x256 game import.
2. **Existing library conversion:** AI redraw each `Minimon/*.png` into a same-named `Pixcelmon/*.png`, True Pixel Art, 8x6, 64x64 per frame, 512x384 RGBA. Never overwrite the HD source.

See [tools/pixelcraft/README.md](tools/pixelcraft/README.md), [profile](tools/pixelcraft/minimon_profile.json), [batch queue builder](tools/pixelcraft/prepare_pixel_batch.py) and [QC validator](tools/pixelcraft/qc_sprite.py).


### Mandatory Attack animation rule
All newly created Minimon spritesheets must show instrument actions in the Attack row only: holding the instrument, swinging/striking with it, and playing it. No energy beams, projectiles, energy waves, auras, magical effects or attack VFX are allowed. Existing legacy sheets with this issue are not bulk-modified; the Owner will repair them gradually.


## Zero-cost Windows NB3 workflow

Windows 10/11 users can install the upstream NB3 tools and dependencies without a paid API:

```powershell
powershell -ExecutionPolicy Bypass -File tools/pixelcraft/setup_windows.ps1
.\.venv-nb3\Scripts\python.exe tools\pixelcraft\minimon_nb3_relay.py --source Minimon\Bambi.png --name Bambi --style pixel
```

The relay prepares six manual Gemini web prompts. After saving six 2x4 results, run the same command with `--assemble`; it invokes the upstream NB3 extractor and assembles a 512x384 RGBA Minimon 8x6 sheet. See [Zero-cost Windows guide](tools/pixelcraft/ZERO_COST_WINDOWS.md). Gemini free quotas and availability vary; no API or quota bypass is used.
