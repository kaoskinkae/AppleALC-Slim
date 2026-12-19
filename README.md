# AppleALC Slim · One codec, one layout

🇬🇧 English · [🇪🇸 Castellano](README.es.md)

**Original work** · [Acidanthera — AppleALC](https://github.com/acidanthera/AppleALC), [Lilu](https://github.com/acidanthera/Lilu) & [MacKernelSDK](https://github.com/acidanthera/MacKernelSDK) · **Mirone** — [ALC887 layout 7 & PlatformsM](https://github.com/acidanthera/AppleALC/blob/ff01db21749271916d44605503499ceaa61d94b2/Resources/ALC887/Info.plist)  
**Method and reference screenshots** · [5T33Z0 — Slimming AppleALC](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC) · [AppleALC Slim Builder](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC/AppleALC_Slim_Builder)  
**Video and worked example** · [Hackintosh España](https://www.youtube.com/watch?v=qc4vENYdiqw) · kaoskinkae

This guide follows the two edits in the video. The [script](slim.py) applies both in a fresh source tree and compiles a local Intel build. It checks the codec ID and layout together.

## Start with your own codec

On macOS with full Xcode configured, Python 3, Git, curl, unzip and Internet access, run these commands in Terminal to download the project and start the assistant.

```bash
git clone https://github.com/kaoskinkae/AppleALC-Slim.git
cd AppleALC-Slim
python3 slim.py
```

Check the suggestions in **Hackintool → Sound**. If detection is incomplete, choose your codec folder and a layout that already works. Each build keeps one combination. ALC887 layout 7 is the measured example.

**To adapt the screenshots to your board**, open Info.plist in your own codec folder under Resources. Find your Id in Layouts and Platforms and keep the XML files named by their Path fields, omitting the compression suffix `.zlib`. In HDAConfigDefault match your full codec ID and LayoutID. The assistant stops on missing or duplicate matches. Coverage depends on the resources in this AppleALC revision. Only the example build has been verified.

[![Hackintosh España · Sliming AppleALC.kext](https://i.ytimg.com/vi/qc4vENYdiqw/hqdefault.jpg)](https://www.youtube.com/watch?v=qc4vENYdiqw)

## Measured size of AppleALC.kext

**96.30% smaller** · 2,258,519 bytes saved across both steps.

| Build | Executable (B) | Info.plist (B) | Total (KB) | Saved in this step (KB) |
| --- | ---: | ---: | ---: | ---: |
| Full | 1,905,728 | 439,447 | 2,345.175 | — |
| A · Resources | 83,008 | 439,447 | 522.455 | 1,822.720 |
| B · Resources + pins | 83,008 | 3,648 | **86.656** | 435.799 |

Three local AppleALC 1.9.9 Release builds, Xcode 26.5, x86_64. Each total counts uncompressed file bytes (1 KB = 1,000 bytes). Check your own build with `python3 report.py path/to/AppleALC.kext`. File size alone cannot predict audio quality or boot time.

## 1 · Manual method · Example ALC887

First confirm working audio with full AppleALC. Open [Hackintool](https://github.com/benbaker76/Hackintool) → Sound and select the onboard Realtek row. Read **Codec** and **ALC Layout ID**. The Intel controller ID and the list of available layouts are different fields.

| Hackintool | Example |
| --- | --- |
| Controller | `0x8086A348` |
| Codec | Realtek ALC887 · `0x10EC0887` |
| ALC Layout ID | **7** |

Work in a disposable copy of [these sources](https://github.com/acidanthera/AppleALC/tree/ff01db21749271916d44605503499ceaa61d94b2). The screenshots by 5T33Z0 illustrate the file locations using a different codec. Follow the ALC887 values in the text.

### A · Resources — [04:46](https://www.youtube.com/watch?v=qc4vENYdiqw&t=286s) · [07:02](https://www.youtube.com/watch?v=qc4vENYdiqw&t=422s)

**Purpose** — Reduce the executable by limiting the audio resources compiled into it. The layout describes the audio endpoints. The platform supplies routing information for those endpoints.

1. Keep the shared files, PinConfigs.kext and the ALC887 folder. Remove the other codec folders from the working copy.
2. Open ALC887/Info.plist. Under Files → Layouts and Files → Platforms keep the entries with Id 7. Check the Path in both entries before removing unused XML files.
3. Keep the following tree. The build compresses the XML files. Layout 7 uses **PlatformsM.xml**.

```text
Resources/
├── Controllers.plist
├── Kexts.plist
├── Vendors.plist
├── PinConfigs.kext/
└── ALC887/
    ├── Info.plist
    ├── layout7.xml
    └── PlatformsM.xml
```

**A1** · Locate the codec folders under Resources. Keep your codec and the shared files.

![Resources](https://user-images.githubusercontent.com/76865553/174393266-55d3f7ff-9e97-46a0-bc8a-75c94c39eea5.png)

*Reference screenshot by [5T33Z0](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC) · The screenshot shows a different codec.*

**A2** · Under Files, check both Path values for Id 7 before removing unused XML files.

![Files · Layouts & Platforms](https://user-images.githubusercontent.com/76865553/174393502-7fe9556e-26f9-4c73-936a-3cc024db4741.png)

*Reference screenshot by [5T33Z0](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC) · The screenshot shows a different codec.*

### B · PinConfigs.kext — [09:47](https://www.youtube.com/watch?v=qc4vENYdiqw&t=587s) · [11:11](https://www.youtube.com/watch?v=qc4vENYdiqw&t=671s)

**Purpose** — Reduce the final Info.plist. Pin configurations contain commands that configure codec pins for the selected board layout. Several codecs share the number 7. Filtering by layout alone leaves 17 entries in this revision. Matching both values leaves one.

1. Open `Resources/PinConfigs.kext → Show Package Contents → Contents/Info.plist`.
2. Find `IOKitPersonalities → as.vit9696.AppleALC → HDAConfigDefault`.
3. Keep the entire matching dictionary, including ConfigData and wake properties. Stop if the match is missing or ambiguous.

```text
Codec       Mirone - Realtek ALC887-VD
CodecID     283904135 (0x10EC0887)
LayoutID    7
```

**B1** · Open the PinConfigs.kext package to locate Contents/Info.plist.

![PinConfigs.kext](https://user-images.githubusercontent.com/76865553/174393581-d361874f-4539-4407-b208-5eb505ee2d66.png)

*Reference screenshot by [5T33Z0](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC) · The screenshot shows a different codec.*

**B2** · Under HDAConfigDefault, match CodecID 283904135 and LayoutID 7 together.

![HDAConfigDefault](https://user-images.githubusercontent.com/76865553/174393627-6784074e-94fd-4cc7-aabc-6a18bb5bc4e8.png)

*Reference screenshot by [5T33Z0](https://github.com/5T33Z0/AppleALC-Guides/tree/main/Slimming_AppleALC) · The screenshot shows a different codec.*

For manual compilation place MacKernelSDK and Lilu.kext DEBUG in the AppleALC source root. From there run `xcodebuild -configuration Release -arch x86_64 CODE_SIGNING_ALLOWED=NO`. [▶ 12:56](https://www.youtube.com/watch?v=qc4vENYdiqw&t=776s)

## 2 · Automatic build in Terminal

Start here for automation. The script downloads its own sources and performs both edits. Requires macOS, full Xcode with initial setup complete, Python 3, Git, curl, unzip and Internet access.

From the project directory, run `python3 slim.py` again for another combination.

Check the IORegistry suggestions against Hackintool. Press Return to accept each correct value or type the codec folder name and decimal layout. Detection can be incomplete or reflect another driver. The script stops on unsupported or ambiguous resource matches.

**Direct command for this PC after cloning**

```bash
python3 slim.py --codec ALC887 --layout 7
```

```text
ALC887 0x10EC0887 layout 7 | 1 codec, 1 layout, 1 platform, 1 pin configuration
Verified final Info.plist: Mirone - Realtek ALC887-VD layout 7
```

Each run creates a new folder containing AppleALC.kext and BUILD.txt. The bundle keeps its original name and identifier. The script checks the final pin list and leaves your EFI untouched.

**Output** — GitHub’s source ZIP contains the project. Running the command builds a custom ZIP on your Mac with the kext and BUILD.txt. In Finder, select AppleALC.kext → Show Package Contents → Contents → Info.plist and look for `AppleALCSlimDescription`. This example reads `Realtek ALC887 only (0x10EC0887) - Layout ID 7 only`. The description adds 106 bytes to the table result. The labeled kext totals 86,762 bytes.

> **Test status** — Compilation and metadata verified for ALC887 layout 7. Audio and wake remain untested. This build still needs Lilu and a compatible AppleHDA installation. It does not restore AppleHDA on Tahoe. Test on a backup EFI with a working recovery option. Load only one AppleALC after Lilu. Check speakers, headphones, microphone and wake. Restore the full version if needed.

[AppleALC license](https://github.com/acidanthera/AppleALC/blob/ff01db21749271916d44605503499ceaa61d94b2/LICENSE.txt) · [Share your results](https://github.com/kaoskinkae/AppleALC-Slim/issues)

[![kaoskinkae · Hackintosh España](https://raw.githubusercontent.com/kaoskinkae/kaoskinkae/main/assets/signature.svg)](https://www.youtube.com/watch?v=qc4vENYdiqw)
