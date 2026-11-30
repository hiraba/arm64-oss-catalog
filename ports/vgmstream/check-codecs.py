"""Exercise the optional Wwise Vorbis decoder with the catalog's generated tone."""
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

exe = Path(sys.argv[1]).resolve()
source = Path(__file__).resolve().parents[1] / "fixtures" / "tone.wem"
with tempfile.TemporaryDirectory() as temp:
    wav = Path(temp) / "tone.wav"
    subprocess.run([exe, "-o", wav, source], check=True)
    with wave.open(str(wav), "rb") as f:
        assert f.getframerate() == 22050 and f.getnchannels() == 1
        assert 0 < f.getnframes() <= 4096 and any(f.readframes(f.getnframes()))
print("ARM64 Wwise Vorbis decode passed")
