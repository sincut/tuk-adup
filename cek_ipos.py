import re
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import ProxyHandler, Request, build_opener


BLOCK_HOSTS = ("internetpositif.id", "trustpositif.komdigi.go.id", "trustpositif.kominfo.go.id")


def check_link(link, opener):
    url = link if "://" in link else "https://" + link
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname or any(c.isspace() for c in url):
        raise ValueError("Masukkan domain atau URL HTTP/HTTPS yang valid.")

    request = Request(url, headers={"User-Agent": "Cek-IPOS-Lokal/1.0"})
    try:
        response = opener.open(request, timeout=10)
    except HTTPError as error:
        response = error

    with response:
        status = response.code
        host = (urlsplit(response.geturl()).hostname or "").lower().rstrip(".")
        if any(host == marker or host.endswith("." + marker) for marker in BLOCK_HOSTS):
            return "Link Ipos"
        body = response.read(256 * 1024).decode("utf-8", errors="replace").lower()
        body = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", body))
        filter_name = re.search(r"internet\s*positif|trust\s*positif|internet baik", body)
        blocked = re.search(r"diblokir|pemblokiran|akses ditolak|access blocked", body)
        if filter_name and blocked:
            return "Link Ipos"
        if 200 <= status < 300:
            return "Link Aman"
        raise ValueError(f"HTTP {status} tanpa penanda blokir IPOS. Status belum diketahui.")


def main(brand_dir=None):
    if brand_dir is None:
        brand_dir = Path(__file__).resolve().parent / "brand"
    files = sorted(
        (path for path in brand_dir.glob("*.txt") if path.is_file()),
        key=lambda path: path.name.casefold(),
    )
    output_dir = Path(__file__).resolve().parent / "hasil"
    try:
        if output_dir.is_symlink() or output_dir.resolve() != output_dir:
            raise OSError("Folder hasil harus berada langsung di folder v2.")
        output_dir.mkdir(exist_ok=True)
        for old_result in output_dir.glob("*.txt"):
            if old_result.is_file() or old_result.is_symlink():
                old_result.unlink()
    except OSError as error:
        print(f"Gagal membersihkan folder hasil ({error})")
        return 1

    if not files:
        print(f"Tidak ada file .txt di {brand_dir}")
        return 1

    opener = build_opener(ProxyHandler({}))
    total = {"Link Aman": 0, "Link Ipos": 0, "Belum diketahui": 0}
    failed_files = 0
    failed_exports = 0
    print(f"CEK IPOS LOKAL | {len(files)} brand")
    for path in files:
        print(f"\n=== {path.stem} ===", flush=True)
        try:
            lines = path.read_text(encoding="utf-8-sig").splitlines()
        except (OSError, UnicodeError) as error:
            failed_files += 1
            print(f"Gagal membaca file ({error})")
            continue
        links = [line for line in map(str.strip, lines) if line]
        if not links:
            print("File kosong.")

        counts = dict.fromkeys(total, 0)
        safe_links = []
        for number, link in enumerate(links, 1):
            detail = ""
            try:
                status = check_link(link, opener)
            except (ValueError, URLError, OSError) as error:
                status = "Belum diketahui"
                detail = f" ({getattr(error, 'reason', error)})"
            except KeyboardInterrupt:
                print("\nPengecekan dihentikan.")
                return 130
            counts[status] += 1
            if status == "Link Aman":
                safe_links.append(link)
            print(f"{number:>3}. {status:<15} | {link}{detail}", flush=True)
        output_file = output_dir / path.name
        try:
            output_file.write_text("".join(f"{link}\n" for link in safe_links), encoding="utf-8")
        except OSError as error:
            failed_exports += 1
            print(f"Gagal menyimpan {output_file.name} ({error})")
        else:
            print(f"Disimpan | hasil/{output_file.name} | {len(safe_links)} link aman")
        print(
            f"\nRingkasan | Aman: {counts['Link Aman']} | IPOS: {counts['Link Ipos']}"
            f" | Belum diketahui: {counts['Belum diketahui']}"
        )
        for status, count in counts.items():
            total[status] += count
    print(
        f"\nTOTAL | Aman: {total['Link Aman']} | IPOS: {total['Link Ipos']}"
        f" | Belum diketahui: {total['Belum diketahui']} | File gagal dibaca: {failed_files}"
    )
    return int(failed_files > 0 or failed_exports > 0)


if __name__ == "__main__":
    raise SystemExit(main())
