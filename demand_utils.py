import numpy as np
import pandas as pd
from utils import get_known

def get_random_walk(n, mu, sigma):
  # HELPER FUNCTION TO GET A RANDOM WALK TO CHANGE THE DEMAND PATTERN
  r = np.random.normal(mu, sigma, n)
  ts = np.empty(n)
  ts[0] = r[0]
  for i in range(1, n):
    ts[i] = ts[i - 1] + r[i]
  ts = (2 * (ts - ts.min()) / np.ptp(ts)) - 1
  return ts

def get_actual_demand(demand):
  # CALCULATE THE ACTUAL DEMAND AT TIME-STEP t
  actual_demand = []
  for ls in get_known('latency_sensitivity'):
    for sg in get_known('server_generation'):
      d = demand[demand['latency_sensitivity'] == ls]
      sg_demand = d[sg].values.astype(float)
      rw = get_random_walk(sg_demand.shape[0], 0, 2)
      sg_demand += (rw * sg_demand)

      ls_sg_demand = pd.DataFrame()
      ls_sg_demand['time_step'] = d['time_step']
      ls_sg_demand['server_generation'] = sg
      ls_sg_demand['latency_sensitivity'] = ls
      ls_sg_demand['demand'] = sg_demand.astype(int)
      actual_demand.append(ls_sg_demand)

  actual_demand = pd.concat(actual_demand, axis=0, ignore_index=True)
  actual_demand = actual_demand.pivot(index=['time_step', 'server_generation'], columns='latency_sensitivity')
  actual_demand.columns = actual_demand.columns.droplevel(0)
  actual_demand = actual_demand.loc[actual_demand[get_known('latency_sensitivity')].sum(axis=1) > 0]
  actual_demand = actual_demand.reset_index(['time_step', 'server_generation'], col_level=1, inplace=False)
  return actual_demand

def get_time_step_demand(demand, ts):
  # GET THE DEMAND AT A SPECIFIC TIME-STEP t
  d = demand[demand['time_step'] == ts]
  d = d.set_index('server_generation', drop=True, inplace=False)
  d = d.drop(columns='time_step', inplace=False)
  return d