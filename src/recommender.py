"""
recommender.py
--------------
Hybrid attraction recommender.

1. **Collaborative filtering (item-item).** Builds a user x attraction matrix of
   ratings (multi-visit users only) and computes cosine similarity between attractions:
   "travellers who rated X highly also rated Y highly".
2. **Content-based.** Attractions sharing a type and/or a city with what the
   user liked score higher (solves sparsity: 76% of users visited only one
   attraction, which is too little history for pure CF).
3. **Cold start (new user).** Ranks attractions by a Bayesian-smoothed rating
   among travellers from the same continent who travel the same way
   (e.g. European couples), blended with overall popularity.

All three are combined with transparent weights so the app can *explain* why
each attraction was suggested.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class HybridRecommender:
    w_collab: float = 0.6
    w_content: float = 0.25
    w_quality: float = 0.15
    smoothing: int = 30

    # ------------------------------------------------------------------ fit
    def fit(self, master: pd.DataFrame, items: pd.DataFrame) -> "HybridRecommender":
        self.master = master
        self.items = items.set_index("AttractionId")
        # Rating-weighted co-visit matrix. NOTE: we deliberately do NOT
        # mean-centre: 68% of users have one visit and most of the rest have
        # two, so centring turns every pair into opposite signs (+0.5 / -0.5)
        # and destroys the "people who visited X also visited Y" signal.
        r = master.groupby(["UserId", "AttractionId"])["Rating"].mean().reset_index()
        mat = r.pivot(index="UserId", columns="AttractionId", values="Rating").fillna(0) / 5.0
        mat = mat[(mat > 0).sum(axis=1) >= 2]       # only multi-visit users carry co-visit info
        sim = cosine_similarity(mat.T.values)
        np.fill_diagonal(sim, 0)                  # an item is not "similar" to itself
        self.item_sim = pd.DataFrame(sim, index=mat.columns, columns=mat.columns)
        self.user_ratings = r.set_index(["UserId", "AttractionId"])["Rating"]

        # Quality score = Bayesian average rating (shrinks small samples)
        g = master.groupby("AttractionId")["Rating"].agg(["sum", "count"])
        mu = master["Rating"].mean()
        self.quality = (g["sum"] + self.smoothing * mu) / (g["count"] + self.smoothing)
        self.popularity = g["count"] / g["count"].sum()
        return self

    @staticmethod
    def _minmax(s: pd.Series) -> pd.Series:
        rng = s.max() - s.min()
        return (s - s.min()) / rng if rng else s * 0

    # ------------------------------------------------------------- existing user
    def recommend_for_user(self, user_id: int, n: int = 5) -> pd.DataFrame:
        """Top-n unvisited attractions for an existing user, with reasons."""
        if user_id not in self.user_ratings.index.get_level_values(0):
            raise KeyError(f"User {user_id} not found")
        hist = self.user_ratings.loc[user_id]
        liked = hist[hist >= 4].index.tolist() or hist.index.tolist()
        candidates = self.items.index.difference(hist.index)

        collab = self.item_sim.loc[candidates, liked].mean(axis=1)
        liked_types = set(self.items.loc[liked, "AttractionType"])
        liked_cities = set(self.items.loc[liked, "AttractionCityName"])
        content = pd.Series(
            [0.6 * (self.items.at[c, "AttractionType"] in liked_types)
             + 0.4 * (self.items.at[c, "AttractionCityName"] in liked_cities)
             for c in candidates], index=candidates)
        quality = self.quality.reindex(candidates).fillna(self.quality.mean())

        score = (self.w_collab * self._minmax(collab) + self.w_content * content
                 + self.w_quality * self._minmax(quality))
        top = score.sort_values(ascending=False).head(n)
        anchor = self.items.loc[liked, "Attraction"].iloc[0]
        return self._format(top, quality, reason_fn=lambda c: self._reason(
            c, collab, liked_types, liked_cities, anchor))

    def _reason(self, c, collab, liked_types, liked_cities, anchor) -> str:
        bits = []
        if collab[c] >= collab.quantile(0.7):
            bits.append(f"popular with fans of {anchor}")
        if self.items.at[c, "AttractionType"] in liked_types:
            bits.append(f"you enjoy {self.items.at[c, 'AttractionType'].lower()}")
        if self.items.at[c, "AttractionCityName"] in liked_cities:
            bits.append(f"also in {self.items.at[c, 'AttractionCityName']}")
        text = "; ".join(bits) or "highly rated by similar travellers"
        return text[0].upper() + text[1:]          # keep proper nouns' casing

    # ------------------------------------------------------------- cold start
    def recommend_for_profile(self, continent: str, visit_mode: str,
                              attraction_type: Optional[str] = None,
                              n: int = 5) -> pd.DataFrame:
        """Recommendations for a brand-new traveller described only by a profile."""
        seg = self.master[(self.master["Continent"] == continent)
                          & (self.master["VisitModeName"] == visit_mode)]
        if len(seg) < 50:                         # too thin -> fall back to mode only
            seg = self.master[self.master["VisitModeName"] == visit_mode]
        mu = self.master["Rating"].mean()
        g = seg.groupby("AttractionId")["Rating"].agg(["sum", "count"])
        seg_quality = (g["sum"] + self.smoothing * mu) / (g["count"] + self.smoothing)
        g = g[g["count"] >= 20]                   # need real evidence, not 3 reviews
        seg_pop = g["count"] / g["count"].sum()
        score = 0.7 * self._minmax(seg_quality) + 0.3 * self._minmax(np.log1p(seg_pop))
        if attraction_type and attraction_type != "Any":
            score = score[self.items.loc[score.index, "AttractionType"] == attraction_type]
        top = score.sort_values(ascending=False).head(n)
        who = {"Couples": "couples", "Family": "families", "Friends": "friend groups",
               "Solo": "solo travellers", "Business": "business travellers"}.get(visit_mode,
                                                                              "travellers")
        return self._format(top, seg_quality, reason_fn=lambda c: (
            f"Rated {seg_quality[c]:.2f} by {int(g.loc[c, 'count']):,} {who} "
            f"from {continent}"))

    # ------------------------------------------------------------- output
    def _format(self, top: pd.Series, quality: pd.Series, reason_fn) -> pd.DataFrame:
        rows = []
        for rank, (aid, s) in enumerate(top.items(), start=1):
            it = self.items.loc[aid]
            rows.append({"Rank": rank, "Attraction": it["Attraction"],
                         "Type": it["AttractionType"], "City": it["AttractionCityName"],
                         "Expected Rating": round(float(quality[aid]), 2),
                         "Match Score": round(float(s), 3), "Why": reason_fn(aid)})
        return pd.DataFrame(rows)

    # ------------------------------------------------------------- evaluation
    def hit_rate(self, k: int = 3, sample: int = 1500, seed: int = 42) -> float:
        """Leave-one-out HitRate@k on users with >=2 distinct attractions."""
        counts = self.user_ratings.groupby(level=0).size()
        users = counts[counts >= 2].sample(min(sample, (counts >= 2).sum()),
                                           random_state=seed).index
        hits = 0
        for u in users:
            hist = self.user_ratings.loc[u]
            held = hist.index[-1]
            rest = hist.drop(held)
            liked = rest[rest >= 4].index.tolist() or rest.index.tolist()
            cand = self.items.index.difference(rest.index)
            score = (self.w_collab * self._minmax(self.item_sim.loc[cand, liked].mean(axis=1))
                     + self.w_quality * self._minmax(self.quality.reindex(cand)))
            hits += held in score.nlargest(k).index
        return hits / len(users)

    def popularity_hit_rate(self, k: int = 3, sample: int = 1500, seed: int = 42) -> float:
        """Baseline: always recommend the k most popular unvisited attractions."""
        counts = self.user_ratings.groupby(level=0).size()
        users = counts[counts >= 2].sample(min(sample, (counts >= 2).sum()),
                                           random_state=seed).index
        hits = 0
        for u in users:
            hist = self.user_ratings.loc[u]
            held = hist.index[-1]
            cand = self.popularity.drop(hist.drop(held).index, errors="ignore")
            hits += held in cand.nlargest(k).index
        return hits / len(users)
