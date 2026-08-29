from datetime import datetime
from app.db.models import Recommendation

class RecommendationEngine:
    """
    Model 4: Corrective Action Recommender & What-If Optimizer
    Generates structured, high-impact operational mitigations based on:
    - Dominant shortfall root causes (weather, equipment, blasting, grade drop, supply chain)
    - Active alert priority and severity
    - Real-time what-if scenario simulations (equipment redeployment, shift modifications, blast adjustments)
    """
    def __init__(self):
        self.rules = {
            "weather": [
                ("Deploy High-Volume Dewatering Pumps", "Deploy 2x 150HP submersible pumps to lowest pit benches to resume haulage.", "weather", 5, "Recovers 500-700 t/day output; drains standing pit water in 18 hours"),
                ("Reschedule Blasting to Dry Window", "Shift charge loading to morning dry slot (09:00 - 11:30 AM) to avoid hole flooding.", "weather", 4, "Prevents misfires and achieves uniform 15cm rock fragmentation"),
                ("Divert Haulage to High-Elevation Stockpiles", "Route CAT 777G dumpers to hard-paved bench ramp to bypass muddy pit floor.", "weather", 3, "Maintains 75% fleet cycle speed without slip hazards")
            ],
            "equipment": [
                ("Redeploy Standby Dumper Fleet", "Mobilize idle Komatsu HD785 dumper and reallocate CAT 390F excavator to Face C.", "equipment", 5, "Recovers 600-800 t/day; closes 85% of excavator downtime deficit"),
                ("Fast-Track Hydraulic Seal Overhaul", "Dispatch emergency mobile maintenance van to replace Hitachi EX1200 hydraulic pack.", "equipment", 5, "Reduces mean downtime from 36h to 8h"),
                ("Authorize Extended Staggered Shifts", "Implement 2-hour operator overtime schedule across active drilling and loading teams.", "equipment", 3, "Yields an extra 250 t/day throughput")
            ],
            "blasting": [
                ("Reoptimize Burden & Spacing Pattern", "Tighten drill pattern to 3.2m x 3.8m with electronic delay detonators for finer fragmentation.", "exploration", 4, "Boosts shovel digging rate by 18% and reduces crusher jams"),
                ("Expedite Emulsion Explosive Delivery", "Reroute explosive supplier tanker via all-weather bypass corridor.", "supply_chain", 4, "Averts 3-day blasting moratorium")
            ],
            "grade_drop": [
                ("3-Face Blending Strategy", "Blend 60% high-grade Joda ore (38% Mn) with 40% Barbil low-grade stockpile (26% Mn).", "blending", 5, "Stabilizes primary crusher feed at contractual 33.5% Mn grade"),
                ("Fine-Tune Beneficiation Dense Media Separation", "Adjust ferrosilicon medium density to 3.1 g/cm3 to recover fine manganese tailings.", "blending", 3, "Improves overall recovery yield by 4.8%")
            ],
            "supply_chain": [
                ("Mobilize Emergency Fuel Tanker", "Dispatch auxiliary diesel bowser to keep haul trucks operating uninterrupted.", "equipment", 4, "Eliminates fuel starvation risk for 8 dumpers")
            ],
            "new_reserve": [
                ("Prioritize Infill Core Drilling", "Mobilize Sandvik drill rig to verify 45 MT high-probability anomaly in Kasia sector.", "exploration", 4, "Converts inferred resource into measured reserves")
            ]
        }

    def generate_recommendations(self, shortfall_result: dict, alerts: list = None, equipment_status: list = None) -> list[Recommendation]:
        recs = []
        root_cause = shortfall_result.get("root_cause", "weather")
        
        # Add primary action from root cause rules
        if root_cause in self.rules:
            for rule in self.rules[root_cause]:
                recs.append(Recommendation(
                    title=rule[0],
                    description=rule[1],
                    category=rule[2],
                    priority=rule[3],
                    impact_estimate=rule[4],
                    status="pending",
                    created_at=datetime.now()
                ))
                
        # Supplement with alert-specific recommendations
        if alerts:
            for alert in alerts:
                if alert.severity in ["critical", "high"] and alert.root_cause in self.rules:
                    rule = self.rules[alert.root_cause][0]
                    recs.append(Recommendation(
                        title=f"{rule[0]} (Priority Action for: {alert.title})",
                        description=rule[1],
                        category=rule[2],
                        priority=rule[3],
                        impact_estimate=rule[4],
                        status="pending",
                        created_at=datetime.now()
                    ))
                    
        # If still few recs, add exploration and blending best practices
        if len(recs) < 3:
            for cat in ["blending", "new_reserve"]:
                if cat in self.rules:
                    rule = self.rules[cat][0]
                    recs.append(Recommendation(
                        title=rule[0],
                        description=rule[1],
                        category=rule[2],
                        priority=rule[3],
                        impact_estimate=rule[4],
                        status="pending",
                        created_at=datetime.now()
                    ))
                    
        return recs

    def simulate_whatif(self, scenario: dict) -> dict:
        """
        Simulates what-if scenarios (slider adjustments from UI):
        - excavators: 0-4
        - delay_blasting_days: 0-7
        - extra_shift: bool
        - current_gap_tons: float
        """
        excavators = int(scenario.get("excavators", 0))
        delay_blasting_days = int(scenario.get("delay_blasting_days", 0))
        extra_shift = bool(scenario.get("extra_shift", False))
        original_shortfall = float(scenario.get("current_gap_tons", 1500.0))
        
        # Recovery model logic
        recovered_excavators = excavators * 280.0
        recovered_shift = 450.0 if extra_shift else 0.0
        blast_penalty = delay_blasting_days * 65.0
        
        total_recovery = max(0.0, recovered_excavators + recovered_shift - blast_penalty)
        new_shortfall = max(0.0, round(original_shortfall - total_recovery, 1))
        improvement_pct = round(((original_shortfall - new_shortfall) / max(1.0, original_shortfall)) * 100.0, 1)
        
        if improvement_pct > 65.0:
            new_risk = "low"
        elif improvement_pct > 30.0:
            new_risk = "medium"
        elif improvement_pct > 10.0:
            new_risk = "high"
        else:
            new_risk = "critical"
            
        return {
            "original_shortfall": original_shortfall,
            "new_shortfall": new_shortfall,
            "predicted_recovery_tons": round(total_recovery, 1),
            "improvement_pct": improvement_pct,
            "new_risk_level": new_risk,
            "confidence": 0.88,
            "details": f"Redeploying {excavators} excavators and {'adding an extra shift' if extra_shift else 'regular shifts'} recovers {round(total_recovery, 1)} tons ({improvement_pct}% improvement)."
        }
