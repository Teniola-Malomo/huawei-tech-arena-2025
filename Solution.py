import os
import csv
import ast
import numpy as np
import pandas as pd
from seeds import known_seeds
from utils import save_solution, get_known
from demand_utils import get_actual_demand, get_time_step_demand
from data_center_metrics import update_data_center_metrics, get_data_center_metrics, create_data_center_metrics_csv
from server_data_center_metrics import create_server_data_center_csv
from buy_action import buy_N_servers
from dismiss_action import dismiss_N_servers


def server_info():
  """
  Reads server information from the servers.csv file in the data directory.

  Returns:
  dict: A dictionary with server generation as the key and their corresponding details as the value.
  """
  server_specifications = {}
  file_path = os.path.join('data', 'servers.csv')  # Assuming servers.csv is in the 'data' directory

  with open(file_path, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
      server_gen = row['\ufeffserver_generation']
      release_time_range = ast.literal_eval(row['release_time'])  # Convert string representation of list to list
      server_specifications[server_gen] = {
        'server_type': row['server_type'],
        'release_time': release_time_range,  # List of [start, end] release time
        'purchase_price': int(row['purchase_price']),
        'slots_size': int(row['slots_size']),
        'energy_consumption': int(row['energy_consumption']),
        'capacity': int(row['capacity']),
        'life_expectancy': int(row['life_expectancy']),
        'cost_of_moving': int(row['cost_of_moving']),
        'average_maintenance_fee': int(row['average_maintenance_fee'])
      }

  return server_specifications

def apply_action(current_demand, average_forecast, current_timestep, total_timesteps, data_center_metrics):
  capacity_buffer_percentage = 0.2  # Data center buffer (e.g., 20% of total capacity)

  # Fetch server specifications once using the helper function
  server_specifications = server_info()

  # Iterate through the forecast to check the servers required for each data center and latency level
  for latency_level, server_generations in current_demand.items():
    for server_gen, demand in server_generations.items():
      # Check if the server generation is released within the current timestep
      release_start, release_end = server_specifications[server_gen]['release_time']
      if release_start <= current_timestep <= release_end:
        # Iterate over data centers and check matching latency levels
        for dc_id, metrics in data_center_metrics.items():
          if metrics["Latency Level (ms)"] == latency_level:
            total_capacity = float(metrics["Total Capacity (units)"])
            available_capacity = float(metrics["Available Capacity (units)"])

            # Step 1: Dismiss servers first based on server conditions (e.g., lifespan)
            server_ids = determine_servers_for_dismissal(dc_id, server_gen, current_timestep)
            if server_ids:
              dismiss_N_servers(current_timestep, dc_id, server_ids, server_gen)
              # Update metrics after dismissal
              update_data_center_metrics([dc_id])

            # Step 2: Buy servers if needed based on forecast and capacity
            forecasted_increase_percentage = average_forecast.get(server_gen, 0)

            # Only buy if the forecasted increase is positive
            if forecasted_increase_percentage > 0:
              # Calculate the number of servers needed based on the forecasted percentage
              num_servers_needed = int(demand * (1 + forecasted_increase_percentage / 100))  # Increase demand based on forecast
              # Ensure we don't exceed available capacity
              num_servers_to_buy = min(num_servers_needed, int(available_capacity))

              # Only proceed if the capacity is above the buffer threshold and there's room for more servers
              if available_capacity > total_capacity * capacity_buffer_percentage and num_servers_to_buy > 0:
                buy_N_servers(dc_id, server_gen, demand, num_servers_to_buy, current_timestep)
                # Update metrics after buying
                update_data_center_metrics([dc_id])
      else:
        print(f"Server generation {server_gen} not available in timestep {current_timestep}. Released between {release_start} and {release_end}.")

def determine_servers_for_dismissal(data_center_id, server_gen, current_time_step):
  """
  Determines which servers should be dismissed based on their age.

  Args:
  data_center_id (str): The ID of the data center to check.
  server_gen (str): The generation of the server.
  current_time_step (int): The current time step of the simulation.

  Returns:
  list: A list of server IDs that should be dismissed.
  """
  directory = 'metric_tables'
  file_name = f'server_data_center{data_center_id[-1]}_metrics.csv'
  file_path = os.path.join(directory, file_name)
  servers_to_dismiss = []

  with open(file_path, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
      if row['Server Generation'] == server_gen and row['Data Center ID'] == data_center_id:
        server_age = int(row['Server Age (time steps)'])
        if current_time_step - server_age >= 96:  # Check if the server's age meets the dismissal criteria
          servers_to_dismiss.append(row['Server ID'])

  return servers_to_dismiss

# Implement additional logging or updating functions as necessary

def get_forecasted_demand_average_increase(current_timestep, overall_demand, horizons):
  total_timesteps = get_known('time_steps')
  percentage_increase = {}

  # Get current demand for the given timestep
  current_demand = get_time_step_demand(overall_demand, current_timestep)

  for horizon in horizons:
    forecast_timestep = current_timestep + horizon
    if forecast_timestep > total_timesteps:
      print(f"Cannot forecast beyond available time steps ({total_timesteps}).")
      return None

    forecasted_demand = get_time_step_demand(overall_demand, forecast_timestep)

    # Align DataFrames
    current_demand_aligned, forecasted_demand_aligned = current_demand.align(forecasted_demand, fill_value=0)

    # Calculate the percentage increase for the current horizon
    for server_gen in forecasted_demand_aligned.index:
      current_count = current_demand_aligned.loc[server_gen]
      forecast_count = forecasted_demand_aligned.loc[server_gen]

      # Convert Series to scalar if necessary
      if isinstance(current_count, pd.Series):
        current_count = current_count.values[0]
      if isinstance(forecast_count, pd.Series):
        forecast_count = forecast_count.values[0]

      if current_count == 0 and forecast_count > 0:
        increase_percentage = 0.05
      elif current_count > 0:
        increase_percentage = ((forecast_count - current_count) / current_count)
      else:
        increase_percentage = 0.0

      if server_gen not in percentage_increase:
        percentage_increase[server_gen] = []
      percentage_increase[server_gen].append(increase_percentage)

  # Average the percentage increases for each server generation
  average_increase = {}
  for server_gen, increases in percentage_increase.items():
    average_increase[server_gen] = np.mean(increases)

  return average_increase


def get_my_solution(overall_demand):
  time_steps = get_known('time_steps') + 1
  horizons = [5, 10, 15, 35, 55]  # Forecasting horizons

  for ts in range(1,168):  # Iterate through all timesteps
    current_timestep_demand = get_time_step_demand(overall_demand, ts)
    average_forecast = get_forecasted_demand_average_increase(ts, overall_demand, horizons)
    # print(f"Average percentage increase for timesteps {ts + np.array(horizons)}: {average_forecast}")
    # print(f"Current demand for timestep {ts}: {current_timestep_demand}")
    data_center_metrics = get_data_center_metrics("all")  # Get all data center metrics
    apply_action(current_timestep_demand, average_forecast, ts, time_steps, data_center_metrics)

  return [{}]


seeds = known_seeds('training')
demand_data = pd.read_csv('./data/demand.csv')
create_data_center_metrics_csv()
for i in range(1,5):
  create_server_data_center_csv(f'server_data_center{i}_metrics.csv')

for seed in seeds:
  np.random.seed(seed)
  actual_demand = get_actual_demand(demand_data)
  # Create metric centers
  solution = get_my_solution(actual_demand)
  save_solution(solution, f'./output/{seed}.json')
