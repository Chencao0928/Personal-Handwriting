# Personal Handwriting

**English** · [简体中文](README.zh-CN.md) · [Copy the install prompt](#install) · v0.0.1 · [MITNC-1.1](LICENSE)

Give your agent a few lines of your handwriting and a new passage. Preview the first page, adjust the writing, then export a **vector PDF** for printing or a **Word document** with one image per page.

## See it work

**Image model** OpenAI GPT Image (`gpt-image`) · **Codex reasoning effort** High (`high`)

Codex supported [Images 2.6](https://openai.com/index/introducing-images-2-6/) when we generated these samples. The files record only `gpt-image`, so the exact version is unconfirmed.

**Left** shows the original handwriting. **Top right** shows what the image model produced with a short request to imitate it. **Bottom right** shows the Skill’s PDF output. Both runs use the same image tool, reference photo and two lines of text. For the second run, Personal Handwriting analyzes the sample, prepares a detailed prompt and lays out the new handwriting as vector paths.

### Chinese handwriting

> 七点刚过，我们就离开了村子。<br>
> 一只小狗跟着我们走到了河边。

Look at the space between the two characters in 我们 and how the distance between the lines changes across the page.

![Compact regular script with the original at left, direct image generation above the Skill output at right](examples/comparisons/zh-regular.en.jpg)

![Open running script with the original at left, direct image generation above the Skill output at right](examples/comparisons/zh-running.en.jpg)

![Rapid slanted script with the original at left, direct image generation above the Skill output at right](examples/comparisons/zh-fast.en.jpg)

### English handwriting

> We left the village just after seven.<br>
> A little dog followed us to the river.

Compare the two *l*s in *village*, the descending loop in *dog* and the gap between *followed* and *us*.

![Upright print with the original at left, direct image generation above the Skill output at right](examples/comparisons/en-upright.en.jpg)

![Loose print with the original at left, direct image generation above the Skill output at right](examples/comparisons/en-loose.en.jpg)

![Slanted cursive with the original at left, direct image generation above the Skill output at right](examples/comparisons/en-joined.en.jpg)

[Generation prompts and layout settings](examples/comparisons/NOTES.md) · The offline installation demos use separate synthetic samples.

## Why we built it

When you write quickly, the same letter can look different twice in one word. A few words bunch together, then there’s a little more room after a pause. Personal Handwriting uses those details to help an agent lay out new text in a style that feels familiar.

- **Chinese and English.** Tune stroke connections and character spacing in Chinese. In English, keep words together and account for the loops above and below the line.
- **Review a page at a time.** Compare the preview with the original, check local OCR flags, and replace a single line if needed.
- **Choose your paper.** Use plain, ruled or grid paper, or supply a portrait A4 template. Approve longer jobs in batches and pick up where you left off.

## Install

### Option 1 · Copy this prompt into your agent

Use an agent that can download files and run local commands. Copy the entire block. The installation check uses only the included samples and needs no API key.

```text
Install Personal Handwriting for me from https://github.com/Chencao0928/Personal-Handwriting.
Do the installation and verify it on this machine.

1. Use your user-level skills directory. For Codex, use ~/.agents/skills/personal-handwriting.
   Keep SKILL.md at the top of that folder. Preserve any existing installation and local edits.
   If GitHub is unavailable, use the project ZIP I attached or ask me for it.
2. Read README.md and SKILL.md. Check Python, Node.js and npm. Prefer Python 3.12 and Node.js 22.
   Create a dedicated virtual environment, install requirements-ocr.txt with its Python, and run
   npm ci in the skill directory. Use that Python for the skill's scripts.
3. Run python scripts/notes.py --version and the offline English demo in README.md.
   Use a fresh work directory. Open the preview and check that it contains a page of handwriting.
   Do not upload files, request an API key or call an image generation service.
4. Tell me the installed path, version, preview location and how to invoke the skill.
   If anything fails, report the failed step and the error.
```

### Option 2 · Install manually

For [Codex](https://developers.openai.com/codex/skills/), run the following with Git, Python 3.12, Node.js 22 and npm available. For another agent, substitute its skills directory. If you downloaded a ZIP, extract it to the same location and skip the clone command.

```sh
git clone https://github.com/Chencao0928/Personal-Handwriting.git "$HOME/.agents/skills/personal-handwriting"
cd "$HOME/.agents/skills/personal-handwriting"
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash or Zsh. Then run these commands from the skill directory.

```sh
python -m pip install -r requirements-ocr.txt
npm ci
python scripts/notes.py --version
```

If the skill does not appear in Codex, restart it. For manual proofreading, install `requirements.txt` instead and omit `--ocr local` below.

## Use your own handwriting

Attach one to five clear photos or scans of your writing and a separate text file, Word document or PDF. You can also paste the text into chat. Try this request.

```text
Use $personal-handwriting. The photo is my handwriting sample. The Word document is the text.
Keep the wording and punctuation. Match my quick joins and uneven word spacing.
Show me one page on plain A4 paper. Wait for my approval before generating the rest.
Export both a vector PDF and a Word document.
```

**New handwriting requires an image generator that accepts reference images.** The skill prepares the request, lays out the returned writing and checks the result. It includes no image model. If your agent has no image tool, you can supply a white-background handwriting image yourself.

Use samples you own or have permission to use. Remove signatures and personal identifiers. Check how your agent handles images before sharing them. Optional external services require explicit approval. [Provider details in Chinese](references/providers.md).

## Try the offline English demo

Once dependencies are installed, these commands lay out the included [passage](examples/english.txt) on [paper-plane stationery](examples/airmail.pdf). They reuse a prepared handwriting image. Run from the skill directory with the environment active. Use fresh paths on repeat runs.

```sh
python scripts/notes.py init work/en --language en --mode cursive --samples examples/english-sample.png --text examples/english.txt --template examples/airmail.pdf --top 52 --width 170 --gap 16
python scripts/notes.py render work/en --page 1 --plate examples/english-ink.png --ocr local
python scripts/notes.py export work/en --batch 1 --pdf work/english-preview.pdf
```

Open `work/english-preview.pdf` and compare it with `examples/english.txt`. Check `work/en/p001-v001/review.txt` for possible errors. A message like `OCR review differences 8` means the page needs a visual check. The installation succeeded if the PDF opens and shows the handwriting. In this example, OCR can skip the line beginning “and took the narrow path” even when it appears in full.

After comparing every line with the source, run the commands below. Use `--accept-diff` only if you confirmed that the flagged differences are OCR errors or checked the page manually. If the handwriting contains a real error, correct the image before approval.

```sh
python scripts/notes.py review work/en --page 1 --accept-diff
python scripts/notes.py approve work/en --batch 1
python scripts/notes.py export work/en --pdf work/notes.pdf --word work/notes.docx
```

## Make it yours

| If you want… | Try this when starting a job |
| --- | --- |
| Everyday notes | `--mode daily` |
| Fast, connected writing | `--mode cursive` starts at 85 out of 100 |
| Looser notes with room for long loops | `--mode cursive --cursiveness 95 --gap 17` |
| Handwriting on printed lines | `--paper ruled` |
| A recurring detail from your sample | `--details "Short t bars, open loops and a slight right lean."` |

The gap is in millimetres. To change how letters join, generate a fresh handwriting image. To change line spacing, reuse the image in a new layout. Keep the original text for edits. The PDF contains vector paths and the Word document contains page images.

## How it works

[SKILL.md](SKILL.md) guides the agent through sample analysis, text preparation and approval. The scripts trace the handwriting into curves, position the lines on the page and optionally compare local OCR with the source text. Check names, numbers and punctuation before printing.

[Chinese demo](README.zh-CN.md) · [Workflow](references/workflow.md) · [English writing settings](references/english.md) · [Development](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

The detailed guides are in Chinese.

## License

Original project files are available under the [MIT + No Capture License 1.1](LICENSE) (`LicenseRef-MITNC-1.1`), a source-available license with exclusions. Commercial use is permitted for eligible users under its terms. Keep the copyright notice, identifier and full license when redistributing. See the [upstream license](https://github.com/the-shop/mitnc/tree/v1.1).

Third-party dependencies retain their own licenses and are installed separately. In particular, `potrace` 2.1.8 declares GPL-2.0. See [third-party notices](THIRD_PARTY.md).
