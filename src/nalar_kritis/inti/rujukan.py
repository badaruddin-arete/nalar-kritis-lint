"""Daftar rujukan ilmiah yang menjadi dasar aturan dan profil argumen.

Setiap DOI sudah dicocokkan dengan metadata Crossref. Kunci rujukan dipakai oleh
katalog aturan, perintah ``nalar jelaskan``, dan laporan HTML.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Rujukan:
    """Satu karya ilmiah."""

    kunci: str
    sitasi: str
    doi: str

    @property
    def tautan(self) -> str:
        """URL resolver DOI."""
        return f"https://doi.org/{self.doi}"


RUJUKAN: dict[str, Rujukan] = {
    r.kunci: r
    for r in (
        Rujukan(
            "toulmin2003",
            "Toulmin, S. E. (2003). The Uses of Argument (edisi mutakhir). "
            "Cambridge University Press.",
            "10.1017/CBO9780511840005",
        ),
        Rujukan(
            "stab2017",
            "Stab, C., & Gurevych, I. (2017). Parsing Argumentation Structures in Persuasive "
            "Essays. Computational Linguistics, 43(3), 619–659.",
            "10.1162/coli_a_00295",
        ),
        Rujukan(
            "lawrence2019",
            "Lawrence, J., & Reed, C. (2019). Argument Mining: A Survey. Computational "
            "Linguistics, 45(4), 765–818.",
            "10.1162/coli_a_00364",
        ),
        Rujukan(
            "chuang2022",
            "Chuang, P.-L., & Yan, X. (2022). An investigation of the relationship between "
            "argument structure and essay quality in assessed writing. Journal of Second "
            "Language Writing, 56, 100892.",
            "10.1016/j.jslw.2022.100892",
        ),
        Rujukan(
            "turos2025",
            "Turós, M., Kenyeres, A. Z., Balla, G., Gazdag, E., Szabó, E., & Szűts, Z. (2025). "
            "A Toulmin Model Analysis of Student Argumentation on Artificial Intelligence. "
            "Education Sciences, 15(9), 1226.",
            "10.3390/educsci15091226",
        ),
        Rujukan(
            "sundari2021",
            "Sundari, H., & Febriyanti, R. H. (2021). The Analysis of Indonesian EFL "
            "Argumentative Writing Using Toulmin's Model: The Structure and Struggles from the "
            "Learners. Scope: Journal of English Language Teaching, 5(2), 67.",
            "10.30998/scope.v5i2.8544",
        ),
        Rujukan(
            "osborne2004",
            "Osborne, J., Erduran, S., & Simon, S. (2004). Enhancing the quality of "
            "argumentation in school science. Journal of Research in Science Teaching, "
            "41(10), 994–1020.",
            "10.1002/tea.20035",
        ),
    )
}
