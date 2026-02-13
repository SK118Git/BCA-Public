import numpy as np
import pandas as pd
import numpy_financial as npf
from libs.extra import coerce_byte
from modify.bca_class import Business_Case


def method_0(business_case: Business_Case, scenario_index: int, debug_mode:bool):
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

    # %% Generate Available Power

    # Using Wind Data and a wind tubrine power curve
    def calculate_turbine_power(
    wind_speed: float, 
    cut_in: float = 3.0, 
    rated_speed: float = 13.0, 
    cut_out: float = 32.0, 
    max_power: float = 14.0) -> float:
        """
        Calculates the approximate power output of a wind turbine using a 
        logistic growth model to simulate the power curve ramp-up.
        """
        if wind_speed < cut_in or wind_speed >= cut_out:
            return 0.0
        
        if wind_speed >= rated_speed:
            return max_power
        
        # Sigmoid approximation for the transition from cut-in to rated speed
        midpoint = (cut_in + rated_speed) / 2
        return max_power / (1 + np.exp(-0.5 * (wind_speed - midpoint)))
    
    num_turbines = 72  # 1000MW / 14MW = 71.42

    # wake_loss = 0.1 #Wake loss fraction (typically 5-15% offshore)
    # blockage_loss = 0.02 #Blockage loss fraction (typically 1-3% offshore)

    # df['Available Power [MW]'] = (1-wake_loss)*(1-blockage_loss)*num_turbines*df['Wind Speed [m/s]'].apply(siemens_gamesa_power_curve)
    business_case.df["Available Power [MW]"] = num_turbines * business_case.df[
        "Wind Speed [m/s]"
    ].apply(calculate_turbine_power)

    # %% Compute Transmisstion Capacity
    transformer_rating = 1000  # MW

    # maximum power
    business_case.df["Available Transmission Capacity [MW]"] = (
        transformer_rating - business_case.df["Capacity Constraint [MW]"]
    )  # transmission power rating

    # %% Calculate number of years coverd by the timeseries dataset (for annualising results where needed)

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

    business_case.param_df.iloc[scenario_index, 7:22] = result  # type: ignore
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
    ### The actual code was redacted.
    return 
