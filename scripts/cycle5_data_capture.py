"""New output namespace for the unchanged, guarded cycle4 data journey."""
from pathlib import Path
from scripts import cycle4_data_capture as capture


def main():
    capture.OUT = capture.ROOT / 'experiments/runs/cycle5-iteration10-data-journey-v1'
    if capture.OUT.exists():
        raise FileExistsError(capture.OUT)
    capture.main()
    (capture.OUT / 'cycle5-wrapper.py').write_bytes(Path(__file__).read_bytes())


if __name__ == '__main__':
    main()
