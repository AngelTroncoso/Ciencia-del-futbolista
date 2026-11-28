import pandas as pd
import streamlit as st

from utils.players import PLAYERS


@st.cache_data(ttl="1d", max_entries=4)
def load_players() -> pd.DataFrame:
    df = pd.DataFrame(PLAYERS)
    df["cond_fisica"] = ((df["velocidad"] + df["resistencia"] + df["fuerza"]) / 3).round(1)
    return df
