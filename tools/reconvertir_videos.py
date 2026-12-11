r"""Rehace los MP4 dañados de la estación (los de ~260 bytes) a partir del video.h264 original.

Uso (con la estación parada o encendida, no toca la base de datos):
    backend\.venv\Scripts\python tools\reconvertir_videos.py            # busca en backend/storage/recorridos
    backend\.venv\Scripts\python tools\reconvertir_videos.py --dir RUTA # otra carpeta
Solo reescribe los MP4 que no sirven; los que ya están bien no se tocan.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.config import RECORRIDOS_DIR  # noqa: E402
from app.services.recorrido_service import h264_a_mp4, mp4_valido  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", type=Path, default=RECORRIDOS_DIR)
    args = ap.parse_args()

    hechos = fallidos = bien = 0
    for src in sorted(args.dir.rglob("video.h264")):
        dst = src.with_name("video.mp4")
        if mp4_valido(src, dst):
            bien += 1
            continue
        try:
            h264_a_mp4(src, dst)
            print(f"OK    {src.parent.name}: {dst.stat().st_size / 1e6:.1f} MB")
            hechos += 1
        except Exception as e:  # noqa: BLE001
            print(f"FALLÓ {src.parent.name}: {e}")
            fallidos += 1
    print(f"Listo: {hechos} reconvertidos, {bien} ya estaban bien, {fallidos} con error.")
    return 1 if fallidos else 0


if __name__ == "__main__":
    sys.exit(main())
