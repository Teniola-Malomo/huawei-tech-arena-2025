import csv
import os

def create_data_center_metrics_csv():
  # Define the directories and file paths
  data_directory = 'data'
  metric_directory = 'metric_tables'
  datacenters_file = os.path.join(data_directory, 'datacenters.csv')
  metrics_file = os.path.join(metric_directory, 'data_center_metrics.csv')

  # Ensure the metric_tables directory exists
  if not os.path.exists(metric_directory):
    os.makedirs(metric_directory)

  # Define the headers for the data center metrics CSV
  headers = [
    "Data Center ID",
    "Total Capacity (units)",
    "Current Utilization (%)",
    "Available Capacity (units)",
    "Energy Cost ($/kWh)",
    "Total Energy Consumption (kWh)",
    "Operational Cost ($/hour)",
    "Number of Active Servers",
    "Average Server Age (time steps)",
    "Average Failure Rate (%)",
    "Average Maintenance Cost ($)",
    "Current Demand (units)",
    "Latency Level (ms)"
  ]

  # Create and open the data center metrics CSV file
  with open(metrics_file, mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(headers)  # Write the headers

    # Read data from the datacenters.csv file and populate initial rows
    with open(datacenters_file, mode='r') as data_file:
      reader = csv.DictReader(data_file)
      for row in reader:
        data_center_id = row['\ufeffdatacenter_id']
        energy_cost = float(row['cost_of_energy'])
        latency_level = row['latency_sensitivity']
        total_capacity = int(row['slots_capacity'])

        # Initialize values for the metrics that require dynamic calculation
        current_utilization = 0.0
        available_capacity = total_capacity
        total_energy_consumption = 0.0
        operational_cost = 0.0
        active_servers = 0
        avg_server_age = 0.0
        avg_failure_rate = 0.0
        avg_maintenance_cost = 0.0
        current_demand = 0

        # Write the initial row with known and placeholder data
        writer.writerow([
          data_center_id, total_capacity, current_utilization, available_capacity,
          energy_cost, total_energy_consumption, operational_cost, active_servers,
          avg_server_age, avg_failure_rate, avg_maintenance_cost,
          current_demand, latency_level
        ])

  print(f"CSV file '{metrics_file}' created and initialized with known data.")


def update_data_center_metrics(data_center_ids=None):
  """
  Updates the metrics for specific data centers or all data centers if none are specified.

  :param data_center_ids: A list of data center IDs to update. If None, all data centers are updated.
  """
  # Define the directories and file paths
  metric_directory = 'metric_tables'
  metrics_file_name = os.path.join(metric_directory, 'data_center_metrics.csv')

  # Read the existing data from the data_center_metrics.csv file
  with open(metrics_file_name, mode='r') as metrics_file:
    reader = csv.DictReader(metrics_file)
    data_centers = list(reader)

  # If data_center_ids is None, update all data centers
  if data_center_ids is None:
    data_center_ids = [dc['Data Center ID'] for dc in data_centers]

  # Update each specified data center's metrics
  for data_center in data_centers:
    data_center_id = data_center['Data Center ID']
    if data_center_id in data_center_ids:
      # Construct the file path specific to the data center's server metrics
      servers_file_name = os.path.join(metric_directory, f'server_data_center{data_center_id[-1]}_metrics.csv')

      # Calculate updated metrics using the helper functions
      total_capacity = int(data_center['Total Capacity (units)'])  # This doesn't change
      current_utilization = get_average_utilization_in_data_center(servers_file_name, data_center_id)
      available_capacity = total_capacity - (current_utilization / 100) * total_capacity
      energy_cost = float(data_center['Energy Cost ($/kWh)'])  # This doesn't change
      total_energy_consumption = get_total_energy_consumption_in_data_center(servers_file_name, data_center_id)
      operational_cost = total_energy_consumption * energy_cost
      active_servers = get_total_servers_in_data_center(servers_file_name, data_center_id)
      avg_server_age = get_average_server_age_in_data_center(servers_file_name, data_center_id)
      avg_failure_rate = get_average_failure_rate_in_data_center(servers_file_name, data_center_id)
      avg_maintenance_cost = calculate_avg_maintenance_cost(servers_file_name, data_center_id)

      # Update the data center metrics in the data_centers list
      data_center['Current Utilization (%)'] = current_utilization
      data_center['Available Capacity (units)'] = available_capacity
      data_center['Total Energy Consumption (kWh)'] = total_energy_consumption
      data_center['Operational Cost ($/hour)'] = operational_cost
      data_center['Number of Active Servers'] = active_servers
      data_center['Average Server Age (time steps)'] = avg_server_age
      data_center['Average Failure Rate (%)'] = avg_failure_rate
      data_center['Average Maintenance Cost ($)'] = avg_maintenance_cost

  # Write the updated data back to the data_center_metrics.csv file
  with open(metrics_file_name, mode='w', newline='') as metrics_file:
    writer = csv.DictWriter(metrics_file, fieldnames=data_centers[0].keys())
    writer.writeheader()
    writer.writerows(data_centers)

  updated_centers = ', '.join(data_center_ids)
  print(f"Data center metrics updated for: {updated_centers}")


# # Example usage: Update specific data centers
# update_data_center_metrics(['DC1', 'DC2'])
#
# # Example usage: Update all data centers
# update_data_center_metrics()

def get_data_center_metrics(data_center_id="all"):
  """
  Retrieves the metrics for a specific data center by its ID, or for all data centers if "all" is specified.

  :param data_center_id: The ID of the data center to retrieve metrics for, or "all" to retrieve all data centers.
  :return: A dictionary containing the data center's metrics, or None if not found.
  """
  metric_directory = 'metric_tables'
  metrics_file_name = os.path.join(metric_directory, 'data_center_metrics.csv')

  all_data_center_metrics = {}

  with open(metrics_file_name, mode='r') as metrics_file:
    reader = csv.DictReader(metrics_file)
    if data_center_id == "all":
      for row in reader:
        dc_id = row['Data Center ID']
        all_data_center_metrics[dc_id] = row
      return all_data_center_metrics
    else:
      for row in reader:
        if row['Data Center ID'] == data_center_id:
          return row

  print(f"Data center {data_center_id} not found.")
  return None


# # Example usage: Get metrics for a specific data center
# dc1_metrics = get_data_center_metrics('DC1')
# print(dc1_metrics)


def get_average_server_age_in_data_center(file_path, data_center_id):
  total_age = 0
  server_count = 0

  with open(file_path, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
      if row['Data Center ID'] == data_center_id:
        total_age += int(row['Server Age (time steps)'])
        server_count += 1

  return total_age / server_count if server_count > 0 else 0

def get_average_failure_rate_in_data_center(file_path, data_center_id):
  total_failure_rate = 0
  server_count = 0

  with open(file_path, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
      if row['Data Center ID'] == data_center_id:
        total_failure_rate += float(row['Failure Rate (%)'])
        server_count += 1

  return total_failure_rate / server_count if server_count > 0 else 0

def calculate_avg_maintenance_cost(file_path, data_center_id):
  total_maintenance_cost = 0
  server_count = 0

  with open(file_path, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
      if row['Data Center ID'] == data_center_id:
        # Assuming 'Maintenance Fee' is a field in your servers CSV
        total_maintenance_cost += float(row['Average Maintenance Fee'])

  return total_maintenance_cost / server_count if server_count > 0 else 0


# PROBABLY CHANGED TO FORCASTED DEMAND
# def get_current_demand_in_data_center(file_name, data_center_id):
#   # This is a placeholder function. Replace with your logic to get the current demand in the data center.
#   return 800  # Example value
#
def get_total_servers_in_data_center(file_path, data_center_id):
  total_servers = 0

  with open(file_path, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
      if row['Data Center ID'] == data_center_id:
        total_servers += 1

  return total_servers

def get_average_utilization_in_data_center(file_path, data_center_id):
  total_utilization = 0
  server_count = 0

  with open(file_path, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
      if row['Data Center ID'] == data_center_id:
        total_utilization += float(row['Current Utilization (%)'])
        server_count += 1

  return total_utilization / server_count if server_count > 0 else 0

def get_total_energy_consumption_in_data_center(file_path, data_center_id):
  total_energy_consumption = 0

  with open(file_path, mode='r') as file:
    reader = csv.DictReader(file)
    for row in reader:
      if row['Data Center ID'] == data_center_id:
        total_energy_consumption += float(row['Energy Consumption (kWh)'])

  return total_energy_consumption

