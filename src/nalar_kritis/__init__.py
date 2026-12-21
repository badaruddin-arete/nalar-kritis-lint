"""nalar-kritis-lint: pemeriksa struktur argumen teks berbahasa Indonesia berdasarkan Model Toulmin.

Contoh pemakaian sebagai pustaka::

    from nalar_kritis import periksa

    laporan = periksa("Sekolah sebaiknya ... karena ...")
    print(laporan.profil.tingkat, [t.kode for t in laporan.temuan])
"""

from nalar_kritis._versi import VERSI
from nalar_kritis.inti.analisis import periksa
from nalar_kritis.inti.model import Keparahan, Laporan, Peran, Temuan

__version__ = VERSI
__all__ = ["Keparahan", "Laporan", "Peran", "Temuan", "__version__", "periksa"]
