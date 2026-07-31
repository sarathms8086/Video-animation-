from pathlib import Path
import re

class TranscriptLoader:
    """Responsible ONLY for loading, cleaning, and saving subtitles/transcripts."""

    def __init__(self, subtitle_path: Path | str):
        self.subtitle_path = Path(subtitle_path)

    def load(self) -> str:
        """Loads the raw subtitle text from the file."""
        with self.subtitle_path.open("r", encoding="utf-8") as f:
            return f.read()

    def clean(self, raw_text: str) -> str:
        """Cleans the raw SRT text, resolving duplicates and formatting as a continuous transcript."""
        # Normalize newlines
        normalized_text = raw_text.replace("\r\n", "\n")
        
        # Split into blocks (separated by empty lines)
        blocks = re.split(r'\n\s*\n', normalized_text)
        
        cleaned_lines = []
        for block in blocks:
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            if len(lines) < 3:
                # Valid block needs index, timestamp, and text
                continue
            
            # Extract the actual subtitle text lines (ignoring index and timestamp)
            text_lines = lines[2:]
            for text_line in text_lines:
                # Remove extra spaces inside the text line
                text_line = re.sub(r'\s+', ' ', text_line).strip()
                if text_line:
                    # Sequentially deduplicate the lines
                    if not cleaned_lines or cleaned_lines[-1] != text_line:
                        cleaned_lines.append(text_line)
        
        # Merge sequential lines into a single fluid paragraph
        full_text = " ".join(cleaned_lines)
        
        # Clean up spacing around punctuation if any, and general whitespace
        full_text = re.sub(r'\s+', ' ', full_text).strip()
        
        return full_text

    def save(self, transcript: str, output_path: Path | str) -> str:
        """Saves the transcript to the target path and returns the text."""
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            f.write(transcript)
        return transcript
