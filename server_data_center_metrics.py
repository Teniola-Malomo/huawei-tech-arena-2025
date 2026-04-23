import csv
import os

def create_server_data_center_csv(file_name):
  directory = 'metric_tables'
  if not os.path.exists(directory):
    os.makedirs(directory)

  headers = [
    "Server ID",
    "Server Type",
    "Data Center ID",
    "Current Utilization (%)",
    "Capacity (units)",
    "Energy Consumption (kWh)",
    "Operational Cost ($/hour)",
    "Server Age (time steps)",
    "Status",
    "Lifespan Remaining (%)",
    "Failure Rate (%)",
    "Purchase Price ($)",
    "Slots Size",
    "Cost of Moving ($)",
    "Server Generation",
    "Release Time",
    "Average Maintenance Fee"
  ]

  file_path = os.path.join(directory, file_name)

  with open(file_path, mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(headers)

  print(f"CSV file '{file_path}' created successfully with the specified headers.")

def add_server_to_csv(file_name, server_id, server_type, data_center_id, current_utilization, capacity,
    energy_consumption, operational_cost, server_age, status,
    lifespan_remaining, failure_rate, purchase_price, slots_size, cost_of_moving,
    server_generation, release_time, avg_maintenance_fee):
  directory = 'metric_tables'
  file_path = os.path.join(directory, file_name)

  row = [
    server_id,
    server_type,
    data_center_id,
    current_utilization,
    capacity,
    energy_consumption,
    operational_cost,
    server_age,
    status,
    lifespan_remaining,
    failure_rate,
    purchase_price,
    slots_size,
    cost_of_moving,
    server_generation,
    release_time,
    avg_maintenance_fee
  ]

  with open(file_path, mode='a', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(row)

  print(f"Server {server_id} added successfully to '{file_path}'.")


# Example usage
# total_servers_dc1 = get_total_servers_in_data_center('servers_data_center.csv', 'DC1')
# print(f"Total servers in DC1: {total_servers_dc1}")

def get_all_server_ids_in_data_center(file_name, data_center_id):
  # Define the directory and file path
  directory = 'metric_tables'
  file_path = os.path.join(directory, file_name)

  # List to store server IDs
  server_ids = []

  # Open and read the CSV file
  with open(file_path, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
      if row['Data Center ID'] == data_center_id:
        server_ids.append(row['Server ID'])

  return server_ids

# Example usage
# server_ids_dc1 = get_all_server_ids_in_data_center('servers_data_center.csv', 'DC1')
# print(f"Server IDs in DC1: {server_ids_dc1}")
def read_server_specifications(file_name):

  metric_directory = 'metric_tables'
  metrics_file_name = os.path.join(metric_directory, file_name)

  specifications = {}
  with open(metrics_file_name, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
      server_id = row['server_generation']
      specifications[server_id] = {
        'server_type': row['server_type'],
        'purchase_price': row['purchase_price'],
        'slots_size': row['slots_size'],
        'cost_of_moving': row['cost_of_moving'],
        'release_time': row['release_time'],
        'server_generation': row['server_generation']
      }
  return specifications





# # Example usage
# for i in range(1,5):
#   create_server_csv(f'server_data_center{i}_metrics.csv')
#
# for i in range(1,5):
#   add_server_to_csv(f'server_center{i}_metrics.csv', 'Server001', 'CPU', 'DC1', 75, 100, 25, 10, 0.5, 50, 'Active', 80, '2024-12-01', 0.02)
