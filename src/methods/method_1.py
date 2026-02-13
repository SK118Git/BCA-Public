import pandas as pd
import numpy as np
import numpy_financial as npf

from libs.extra import coerce_byte, safe_irr
from modify.bca_class import Business_Case


def method_1(business_case: Business_Case, scenario_index: int, debug_mode:bool):
    # %% Generate Intra-Day Prices

    # Manipulate Imbalance prices to get an approxiamtion for Intraday prices (from ChatGPT):
    # Using imbalance prices as a proxy for intraday prices is possible, but it comes with significant limitations.
    # But you can use imbalance prices as a proxy, but you must adjust for volatility, timing, and liquidity differences.
    # Here’s how you can approach it and improve accuracy:
    # Method 4 Incorporate Historical Day-Ahead Prices: If you have day-ahead prices, you can use them as an anchor to estimate intraday spreads.
    # This assumes intraday prices move toward the imbalance price but don’t fully reach it:

    business_case.df["Intra-Day Prices [Euro/MWh]"] = (
        business_case.df["Day-Ahead Prices [Euro/MWh]"]
        + (
            business_case.df["Imbalance Prices [Euro/MWh]"]
            - business_case.df["Day-Ahead Prices [Euro/MWh]"]
        )
        * 0.5
    )

    # %% Generate Available Power with storage in place
    # This corresponds to the "Potential Generation" - "Generation Constraint"

    business_case.df["Available Power [MW]"] = (
        business_case.df["Potential Generation [MW]"]
        - business_case.df["Generation Constraint [MW]"]
    )
    business_case.df["Available Power [MW]"] = np.where(
        business_case.df["Available Power [MW]"] < 0,
        0,
        business_case.df["Available Power [MW]"],
    )

    # %% Compute Transmisstion Capacity
    transformer_rating = 9.5 * 2  # MW

    # maximum power: "+ df['Available Power [MW]']" is included since the curtailment figures provided by the developer are relative to the Available Power not the transmission capacity:
    # E.g. Transmission Capacity = 19MW:
    # Available Power = 10WM
    # Curtailment = 2MW (realtive to Available Power)
    # Effective Transmission Capacity = 19 - ((19 - 10) + 2) = 8MW
    business_case.df["Available Transmission Capacity [MW]"] = np.where(
        business_case.df["Capacity Constraint [MW]"] == 0,
        transformer_rating,
        business_case.df["Actual Generation [MW]"],
    )  # effective transmission power rating

    business_case.df["Available Transmission Capacity [MW]"] = np.where(
        business_case.df["Available Transmission Capacity [MW]"] < 0,
        0,
        business_case.df["Available Transmission Capacity [MW]"],
    )

    # %% Calculate number of years covered by the timeseries dataset (for annualising results where needed)

    # Convert "Date" column to datetime format
    business_case.df["Date"] = pd.to_datetime(
        business_case.df["Date"], format="%d/%m/%Y"
    )

    # Compute total days covered
    days_covered = (
        business_case.df["Date"].max() - business_case.df["Date"].min()
    ).days

    # Convert to years
    years_covered = days_covered / 365.25  # Using 365.25 to account for leap years

    # %% Run Parametric Analysis

    # Run only a specific analysis
    # Function to find index of a specific scenario label
    # ____
    # #Specify single Scenario
    # scenario_label = "B7"
    # index_result = find_scenario_index(param_df, scenario_label)
    # for i in range(index_result, index_result + 1):  # Ensures it runs only for index_result
    # ____
    ##Run Full Analysis
    # ____
    ppa_price = business_case.param_df.loc[scenario_index, "PPA Price"]
    bal_per = business_case.param_df.loc[
        scenario_index, "Balancing Market Participation"
    ]
    price_type = business_case.param_df.loc[scenario_index, "Market Type"]
    power_level = business_case.param_df.loc[scenario_index, "Storage Power Rating"]
    business_case.power_level = coerce_byte(power_level, [int, float])
    storage_time_hr = business_case.param_df.loc[scenario_index, "Duration"]

    result = run_bus_case(
        business_case,
        ppa_price,
        bal_per,
        price_type,
        power_level,
        storage_time_hr,
        years_covered,
    )

    business_case.param_df.iloc[scenario_index, 7:24] = result  # type: ignore

    return


def run_bus_case(
    business_case: Business_Case,
    ppa_price,
    bal_per,
    price_type,
    power_level,
    storage_time_hr,
    years_covered,
):
    ### The actual code was redacted
    return 

