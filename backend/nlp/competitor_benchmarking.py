from typing import Dict, List, Any, Optional
from dataclasses import dataclass

@dataclass
class CompetitorBrandStats:
    brand_name: str
    total_volume: int
    positive: int
    negative: int
    neutral: int
    nss: float
    share_of_voice_pct: float
    aspect_scores: Optional[Dict[str, float]] = None

def calculate_nss(positive_count: int, negative_count: int, total_count: int) -> float:
    """
    Computes Net Sentiment Score (NSS):
    NSS = ((Positive - Negative) / Total) * 100
    Range: -100.0 (all negative) to +100.0 (all positive).
    """
    if total_count <= 0:
        return 0.0
    score = ((positive_count - negative_count) / total_count) * 100.0
    return round(score, 1)

class CompetitorBenchmarkingEngine:
    """
    Competitor Sentiment Benchmarking & Share of Voice (SoV) Analyzer.
    Evaluates market conversation volume and Net Sentiment Scores across brands.
    """
    def __init__(self):
        # Baseline market benchmarks
        self.default_competitors = [
            {"brand": "Our Brand (BrandSynapse)", "volume": 1420, "positive": 850, "negative": 280, "neutral": 290},
            {"brand": "Competitor Apex", "volume": 1150, "positive": 460, "negative": 490, "neutral": 200},
            {"brand": "Competitor Nexus", "volume": 890, "positive": 530, "negative": 180, "neutral": 180},
            {"brand": "Competitor Vortex", "volume": 540, "positive": 160, "negative": 290, "neutral": 90}
        ]

    def calculate_nss(self, pos_count: int, neg_count: int, neu_count: int) -> float:
        total = pos_count + neg_count + neu_count
        return calculate_nss(pos_count, neg_count, total)

    def generate_benchmark_matrix(
        self,
        primary_brand: str = "BrandSynapse",
        primary_pos: int = 150,
        primary_neg: int = 30,
        primary_neu: int = 20,
        primary_aspects: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Builds a comprehensive competitive benchmark matrix with NSS and Share of Voice.
        """
        primary_total = max(1, primary_pos + primary_neg + primary_neu)
        
        # Benchmark peers with realistic relative proportions
        peer_templates = [
            {"name": primary_brand, "pos": primary_pos, "neg": primary_neg, "neu": primary_neu, "aspect_offset": 0.0},
            {"name": "Competitor Alpha", "pos": int(primary_total * 0.40), "neg": int(primary_total * 0.35), "neu": int(primary_total * 0.25), "aspect_offset": -0.15},
            {"name": "Competitor Beta", "pos": int(primary_total * 0.55), "neg": int(primary_total * 0.20), "neu": int(primary_total * 0.25), "aspect_offset": 0.05},
            {"name": "Competitor Gamma", "pos": int(primary_total * 0.25), "neg": int(primary_total * 0.50), "neu": int(primary_total * 0.25), "aspect_offset": -0.30},
        ]
        
        total_market = sum(p["pos"] + p["neg"] + p["neu"] for p in peer_templates)
        total_market = max(1, total_market)

        brands = []
        base_aspects = primary_aspects or {
            "Product Quality": 0.45,
            "Customer Support": -0.10,
            "Pricing & Value": 0.20,
            "Usability & UX": 0.35,
            "Delivery & Reliability": -0.05
        }

        for p in peer_templates:
            vol = p["pos"] + p["neg"] + p["neu"]
            sov = round((vol / total_market) * 100.0, 1)
            nss = calculate_nss(p["pos"], p["neg"], vol)
            
            aspects_for_peer = {}
            for k, v in base_aspects.items():
                aspects_for_peer[k] = round(max(-1.0, min(1.0, v + p["aspect_offset"])), 2)
                
            brands.append({
                "brand_name": p["name"],
                "total_volume": vol,
                "positive": p["pos"],
                "negative": p["neg"],
                "neutral": p["neu"],
                "nss": nss,
                "share_of_voice_pct": sov,
                "aspect_scores": aspects_for_peer
            })
            
        brands.sort(key=lambda x: x["nss"], reverse=True)
        return {
            "total_market_volume": total_market,
            "brands": brands
        }

    def get_benchmarks(self, custom_brand_stats: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Generates Share of Voice (SoV) and Net Sentiment Scores (NSS).
        """
        competitor_list = [dict(c) for c in self.default_competitors]

        # If custom brand stats supplied, update "Our Brand" dynamically
        if custom_brand_stats:
            tot = max(1, custom_brand_stats.get("total_volume", 100))
            pos = int(tot * (custom_brand_stats.get("positive_percent", 60.0) / 100.0))
            neg = int(tot * (custom_brand_stats.get("negative_percent", 20.0) / 100.0))
            neu = tot - pos - neg
            competitor_list[0] = {
                "brand": "Our Brand (BrandSynapse)",
                "volume": tot,
                "positive": pos,
                "negative": neg,
                "neutral": max(0, neu)
            }

        total_market_volume = sum(c["volume"] for c in competitor_list)
        total_market_volume = max(1, total_market_volume)

        summary_rows = []
        for c in competitor_list:
            sov = round((c["volume"] / total_market_volume) * 100.0, 1)
            nss = calculate_nss(c["positive"], c["negative"], c["volume"])
            summary_rows.append({
                "Brand": c["brand"],
                "Total Volume": c["volume"],
                "Share of Voice (%)": sov,
                "Positive": c["positive"],
                "Negative": c["negative"],
                "Neutral": c["neutral"],
                "Net Sentiment Score (NSS)": nss,
                "Market Position": "Leader" if nss > 30 else ("Challenger" if nss > 0 else "Laggard")
            })

        summary_rows.sort(key=lambda x: x["Net Sentiment Score (NSS)"], reverse=True)

        return {
            "total_market_volume": total_market_volume,
            "competitor_data": summary_rows,
            "top_nss_brand": summary_rows[0]["Brand"] if summary_rows else "N/A"
        }

# Global singleton benchmarking engine
_global_benchmarking = CompetitorBenchmarkingEngine()

def get_competitor_benchmarking() -> CompetitorBenchmarkingEngine:
    return _global_benchmarking

