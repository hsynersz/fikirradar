"""Uygulamanın katmanlar arasında paylaştığı veri modelleri."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentSection:
    """Bir belgeden çıkarılan, sayfa bilgisi korunmuş metin bölümü."""

    source_name: str
    file_type: str
    page_number: int | None
    text: str


@dataclass(frozen=True)
class TextChunk:
    """İndekslenebilir belge parçası ve kaynak metaverileri."""

    source_name: str
    file_type: str
    page_number: int | None
    chunk_index: int
    text: str
    id: int | None = None


@dataclass(frozen=True)
class RetrievedChunk:
    """Bir sorgu için benzerlik puanıyla getirilen belge parçası."""

    chunk: TextChunk
    similarity: float


@dataclass(frozen=True)
class IdeaContext:
    """Kullanıcının analiz için sağladığı girişim bağlamı."""

    idea: str
    target_customer: str
    problem: str
    alternatives: str = ""

    @classmethod
    def from_raw(
        cls,
        idea: str,
        target_customer: str,
        problem: str,
        alternatives: str = "",
    ) -> "IdeaContext":
        """Ham form değerlerini kırparak güvenli bir bağlam oluşturur."""

        return cls(
            idea=idea.strip(),
            target_customer=target_customer.strip(),
            problem=problem.strip(),
            alternatives=alternatives.strip(),
        )

    def as_query(self) -> str:
        """Tüm alanları tek bir retrieval sorgusunda birleştirir."""

        parts = [self.idea, self.target_customer, self.problem]
        if self.alternatives:
            parts.append(self.alternatives)
        return " ".join(parts)


@dataclass(frozen=True)
class ScoreDetail:
    """Bir değerlendirme ölçütünün puanı ve açıklaması."""

    criterion: str
    score: int
    reason: str


@dataclass(frozen=True)
class AnalysisReport:
    """Kural tabanlı analiz motorunun yapılandırılmış çıktısı."""

    summary: str
    problem_definition: str
    target_analysis: str
    value_proposition: str
    riskiest_assumption: str
    risks: list[str]
    interview_questions: list[str]
    mvp_experiments: list[str]
    next_step: str
    scores: list[ScoreDetail]
    source_note: str
