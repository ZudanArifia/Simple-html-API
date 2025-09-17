from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

# Aplikasi sederhana untuk melayani halaman HTML dengan ukuran tertentu
# Ukuran total respons dikendalikan dengan menambahkan padding karakter
# sehingga mudah diuji melalui Network tab di browser.
app = FastAPI(title="Simple HTML Size API")

# Ukuran target (dalam byte) untuk masing-masing halaman
SIZES = {
	"10kb": 10 * 1024,
	"100kb": 100 * 1024,
	"1mb": 1 * 1024 * 1024,
	"5mb": 5 * 1024 * 1024,
	"10mb": 10 * 1024 * 1024,
}

# Folder berisi file deskripsi (fisik), mis. html/10kb.html
HTML_DIR = Path(__file__).parent / "html"


def read_description_text(label: str) -> str:
	"""Baca teks deskripsi dari file html/{label}.html.
	Jika file tidak ada, gunakan fallback sederhana.
	"""
	file_path = HTML_DIR / f"{label}.html"
	if file_path.exists():
		return file_path.read_text(encoding="utf-8")
	return f"ini pengujian untuk file ukuran {label.upper()}"


def build_padded_html(label: str, target_bytes: int) -> str:
	"""Bangun HTML dengan konten deskripsi, lalu padding sampai target_bytes.

	Langkah:
	1) Buat header + footer HTML sederhana.
	2) Hitung ukuran header+footer (overhead) dalam byte.
	3) Tambahkan karakter 'x' secukupnya agar total bytes ~ target_bytes.
	"""
	description = read_description_text(label)

	# Header berisi judul dan keterangan deskripsi
	header = (
		"<!DOCTYPE html><html><head><meta charset=\"utf-8\">"
		f"<title>{label.upper()} HTML</title></head><body>"
		f"<h1>Halaman {label.upper()}</h1>"
		f"<p>{description}</p>"
		"<!-- padding below --><pre>"
	)
	# Footer menutup elemen <pre> dan struktur HTML
	footer = "</pre></body></html>"

	# Hitung overhead (header + footer) sebagai UTF-8 bytes
	overhead = len(header.encode("utf-8")) + len(footer.encode("utf-8"))
	# Banyaknya padding yang dibutuhkan agar total ~ target_bytes
	padding_len = max(target_bytes - overhead, 0)
	# Gunakan karakter ASCII agar 1 char = 1 byte
	padding = "x" * padding_len

	return header + padding + footer


def register_size_routes() -> None:
	"""Daftarkan route dinamis untuk setiap ukuran di SIZES.

	Masing-masing route akan membaca teks dari file html/{label}.html
	dan menambahkan padding agar ukuran respons mendekati target.
	"""
	for label, size_bytes in SIZES.items():
		path = f"/html/{label}.html"

		async def handler(_label=label, _size=size_bytes):
			return HTMLResponse(build_padded_html(_label, _size))

		# Tambahkan route GET untuk path terkait ukuran
		app.add_api_route(path, handler, methods=["GET"], response_class=HTMLResponse)


# Registrasi semua route ukuran saat startup
register_size_routes()


@app.get("/", response_class=HTMLResponse)
async def index() -> str:
	"""Halaman indeks berisi daftar tautan untuk semua ukuran yang tersedia."""
	# Bangun daftar link ke masing-masing halaman ukuran
	links = "".join(
		f'<li><a href="/html/{label}.html">/html/{label}.html</a></li>'
		for label in SIZES
	)
	# HTML sederhana untuk menampilkan daftar tautan
	return (
		"<!DOCTYPE html><html><head><meta charset=\"utf-8\">"
		"<title>HTML Size Demo</title></head><body>"
		"<h1>HTML Size Demo</h1>"
		"<p>Pilih salah satu ukuran untuk menguji payload HTML:</p>"
		f"<ul>{links}</ul>"
		"</body></html>"
	)
