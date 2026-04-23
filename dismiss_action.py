import hashlib
import csv
import os
import json
from utils import append_action_solution_file

# Function to dismiss N servers and remove them from the metrics table
def dismiss_N_servers(time_step, data_center_id, server_ids, server_generation, file_path='solution.json'):
  # Dismiss N servers by server_id
  metric_directory = 'metric_tables'
  server_metrics_file_path = os.path.join(metric_directory, f'server_data_center{data_center_id[-1]}_metrics.csv')

  # Read the existing data from the metrics table
  updated_rows = []
  dismissed_servers = []
  server_found = False

  with open(server_metrics_file_path, mode='r') as metrics_file:
    reader = csv.reader(metrics_file)
    headers = next(reader)  # Save the headers
    for row in reader:
      if row[0] not in server_ids:  # Keep rows that don't match the server_ids
        updated_rows.append(row)
      else:
        server_found = True
        dismissed_servers.append(row[0])

  # Write the updated rows back to the CSV file, excluding the dismissed servers
  if server_found:
    with open(server_metrics_file_path, mode='w', newline='') as metrics_file:
      writer = csv.writer(metrics_file)
      writer.writerow(headers)  # Write the headers back
      writer.writerows(updated_rows)  # Write the remaining rows
    print(f"Servers {dismissed_servers} dismissed and removed from metrics table.")
  else:
    print(f"No servers from the list {server_ids} were found in metrics table.")

  # Log the dismissal actions in the solution file
  for server_id in dismissed_servers:
    append_action_solution_file(
        time_step=time_step,
        datacenter_id=data_center_id,
        server_generation=server_generation,
        server_id=server_id,
        action="dismiss"
    )

# Example usage:
dismiss_N_servers(
    time_step=42,
    data_center_id="DC1",
    server_ids=["ddd38b205f", "dd8a41d9bb"],  # List of server IDs you want to dismiss
    server_generation="CPU.S1"
)
