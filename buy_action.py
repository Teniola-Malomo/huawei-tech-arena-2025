import hashlib
import csv
import os
import json
import numpy as np
from utils import append_action_solution_file
from scipy.stats import truncweibull_min

# Function to add the server to the metrics table
def add_server_to_metrics_table(details):
  metric_directory = 'metric_tables'
  server_metrics_file_path = os.path.join(metric_directory, f'server_data_center{details["data_center_id"][-1]}_metrics.csv')

  file_exists = os.path.exists(server_metrics_file_path)
  with open(server_metrics_file_path, mode='a', newline='') as metrics_file:
    writer = csv.writer(metrics_file)
    writer.writerow([
      details['server_id'],
      details['server_type'],
      details['data_center_id'],
      details['current_utilization'],
      details['capacity'],
      details['energy_consumption'],
      details['operational_cost'],
      details['server_age'],  # This is the server creation time
      details['status'],
      details['lifespan_remaining'],
      details['failure_rate'],
      details['purchase_price'],
      details['slots_size'],
      details['cost_of_moving'],
      details['server_generation'],
      details['release_time'],
      details['average_maintenance_fee']
    ])

  print(f"Server {details['server_id']} added to metrics table for Data Center ID {details['data_center_id']}.")

# Function to calculate failure rate using Weibull distribution
def calculate_failure_rate(server_age, life_expectancy, current_timestep):
  shape = 0.3
  failure_rate = truncweibull_min.cdf(current_timestep - server_age, shape, 0, life_expectancy)
  return failure_rate * 100  # As a percentage

# Function to calculate utilization
def calculate_utilization(demand, capacity):
  return min((demand / capacity) * 100, 100)  # Utilization as percentage

# Function to create server details with creation time (server_age is the creation timestep)
def create_server_details(server_id, server_generation, data_center_id, demand, server_creation_time, status, life_expectancy, failure_rate):
  data_directory = 'data'
  servers_file_path = os.path.join(data_directory, 'servers.csv')

  details = {}

  with open(servers_file_path, mode='r') as servers_file:
    reader = csv.DictReader(servers_file)
    for row in reader:
      if row['\ufeffserver_generation'] == server_generation:
        capacity = int(row['capacity'])
        current_utilization = calculate_utilization(demand, capacity)

        details = {
          'server_id': server_id,
          'server_generation': row['\ufeffserver_generation'],
          'server_type': row['server_type'],
          'data_center_id': data_center_id,
          'current_utilization': current_utilization,
          'capacity': capacity,
          'energy_consumption': float(row['energy_consumption']),
          'operational_cost': 0.0,  # Can be calculated based on usage
          'server_age': server_creation_time,  # Track server creation time
          'status': status,
          'lifespan_remaining': (1 - (server_creation_time / life_expectancy)) * 100,  # Set initial lifespan
          'failure_rate': failure_rate,
          'purchase_price': float(row['purchase_price']),
          'slots_size': int(row['slots_size']),
          'cost_of_moving': float(row['cost_of_moving']),
          'release_time': row['release_time'],
          'average_maintenance_fee': float(row['average_maintenance_fee'])
        }
        break

  return details


# Function to buy N servers
def buy_N_servers(data_center_id, server_generation, demand, num_servers, timestep):
  for i in range(num_servers):
    # Create a unique server ID using server_generation and timestep
    unique_string = f"{server_generation}_{timestep}_{i}"
    server_id = hashlib.md5(unique_string.encode()).hexdigest()[:10]

    # Calculate the failure rate based on the server's age
    server_age = timestep
    failure_rate = calculate_failure_rate(server_age, 96, timestep)

    # Create the server details
    server_details = create_server_details(
        server_id=server_id,
        server_generation=server_generation,
        data_center_id=data_center_id,
        demand=demand,  # Pass demand to calculate utilization
        server_creation_time=server_age,
        status='Active',
        life_expectancy=100.00,
        failure_rate=failure_rate
    )

    # Add the server to the metrics table
    add_server_to_metrics_table(server_details)

    append_action_solution_file(
        time_step=timestep,
        datacenter_id=data_center_id,
        server_generation=server_generation,
        server_id=server_id,
        action="buy",
    )

  print(f"{num_servers} servers of generation {server_generation} added to Data Center {data_center_id}.")

# # Example usage
# buy_N_servers(
#     data_center_id='DC1',
#     server_generation='CPU.S1',
#     demand=500,  # Example demand for utilization calculation
#     num_servers=3,
#     timestep=37
# )
