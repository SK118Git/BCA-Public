import pandas as pd
import numpy as np
import numpy_financial as npf

from libs.extra import coerce_byte, safe_irr
from libs.logger import log_print


def method_2(business_case, scenario_index, debug_mode:bool):
    ppa_price = business_case.param_df.loc[scenario_index, "PPA Price"]
    solar_MWp = business_case.param_df.loc[scenario_index, "Solar Installed (MWp)"]
    bal_per = business_case.param_df.loc[
        scenario_index, "Balancing Market Participation"
    ]
    power_level = business_case.param_df.loc[scenario_index, "Storage Power Rating"]
    business_case.power_level = coerce_byte(power_level, [int, float])
    storage_time_hr = business_case.param_df.loc[scenario_index, "Duration"]

    try:
        price_type = business_case.param_df.loc[scenario_index, "Market Type"]
        price_type = coerce_byte(price_type, [str])
    except Exception:
        log_print(f"An error has occured with price_type assignment: {Exception}")
        price_type = ""

    result = run_bus_case(
        business_case,
        ppa_price,
        solar_MWp,
        bal_per,
        power_level,
        storage_time_hr,
        price_type,
    )

    business_case.param_df.iloc[scenario_index, 7:18] = result
    return


def run_bus_case(
    business_case,
    ppa_price,
    solar_MWp,
    bal_per,
    power_level,
    storage_time_hr,
    price_type,
):
    ### The actual code has been redacted
    return 

