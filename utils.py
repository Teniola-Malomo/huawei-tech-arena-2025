

import json
import pandas as pd
import os
from os.path import abspath, join


def load_json(path):
    return json.load(open(path, encoding='utf-8'))


def save_json(path, data):
    with open(path, 'w', encoding='utf-8') as out:
        json.dump(data, out, ensure_ascii=False, indent=4)


def load_solution(path):
    # Loads a solution from a json file to a pandas DataFrame.
    return pd.read_json(path)


def save_solution(solution, path):
    # Saves a solution into a json file.
    if isinstance(solution, pd.DataFrame):
        solution = solution.to_dict('records')
    return save_json(path, solution)


def load_problem_data(path=None):
    if path is None:
        path = './data/'

    # LOAD DEMAND
    p = abspath(join(path, 'demand.csv'))
    demand = pd.read_csv(p)    
    
    # LOAD DATACENTERS DATA
    p = abspath(join(path, 'datacenters.csv'))
    datacenters = pd.read_csv(p)
    
    # LOAD SERVERS DATA
    p = abspath(join(path, 'servers.csv'))
    servers = pd.read_csv(p)
    
    # LOAD SELLING PRICES DATA
    p = abspath(join(path, 'selling_prices.csv'))
    selling_prices = pd.read_csv(p)
    return demand, datacenters, servers, selling_prices

def get_known(key):
    # STORE SOME CONFIGURATION VARIABLES
    if key == 'datacenter_id':
        return ['DC1',
                'DC2',
                'DC3',
                'DC4']
    elif key == 'actions':
        return ['buy',
                'hold',
                'move',
                'dismiss']
    elif key == 'server_generation':
        return ['CPU.S1',
                'CPU.S2',
                'CPU.S3',
                'CPU.S4',
                'GPU.S1',
                'GPU.S2',
                'GPU.S3']
    elif key == 'latency_sensitivity':
        return ['high',
                'medium',
                'low']
    elif key == 'required_columns':
        return ['time_step',
                'datacenter_id',
                'server_generation',
                'server_id',
                'action']
    elif key == 'time_steps':
        return 168

# Function to append server action to solution file
def append_action_solution_file(time_step, datacenter_id, server_generation, server_id, action, file_path='solution.json'):
  """
  Appends an action to the solution.json file.

  :param time_step: Current timestep of the action
  :param datacenter_id: Data center ID where the action takes place
  :param server_generation: Generation of the server involved
  :param server_id: Unique ID of the server
  :param action: Action performed (e.g., 'buy', 'dismiss')
  :param file_path: Path to the solution file (default: solution.json)
  """
  # Check if the file already exists
  if os.path.exists(file_path):
    try:
      # Attempt to read the existing data
      with open(file_path, 'r') as file:
        file_content = file.read().strip()  # Remove leading/trailing whitespace
        if file_content:  # Check if file is not empty
          solution_data = json.loads(file_content)
        else:
          solution_data = []  # Empty file, start with empty list
    except json.JSONDecodeError:
      print(f"Error reading {file_path}. The file might be corrupted. Starting with an empty solution list.")
      solution_data = []  # Start with empty list if there's a JSON decode error
  else:
    # If the file doesn't exist, start with an empty list
    solution_data = []

  # Create the new entry
  new_entry = {
    "time_step": time_step,
    "datacenter_id": datacenter_id,
    "server_generation": server_generation,
    "server_id": server_id,
    "action": action
  }

  # Append the new entry to the list
  solution_data.append(new_entry)

  # Write the updated data back to the file
  with open(file_path, 'w') as file:
    json.dump(solution_data, file, indent=2)

  print(f"Added new action to solution file: {new_entry}")


if __name__ == '__main__':


    # Load solution
    path = './data/solution_example.json'

    solution = load_solution(path)

    print(solution)


    # Save solution
    # path = './data/solution_example_test.json'
    # save_solution(solution, path)






