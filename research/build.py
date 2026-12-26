from pathlib import Path
Path('ThaparSathi.html').write_text(Path('screen.html').read_text().replace('MODEL_DATA',Path('model.json').read_text().replace('<',r'\u003c')))
