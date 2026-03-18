# %% 
# import packages
import pypsa
import pandas as pd
import matplotlib
import os

# go one level up in cwd
os.chdir('..')

# %%
n = pypsa.Network()

# add buses - five regions
for region in ['Banten', 'Jakarta', 'Jabar', 'Jateng', 'Jatim', 'Bali']:
    n.add('Bus', region, carrier='AC')
    n.add('Load', region + '_load', bus=region, p_set = 1000)

# add connections 
n.add('Line', 'Banten_Jakarta', bus0='Banten', bus1='Jakarta')
n.add('Line', 'Banten_Jabar', bus0='Banten', bus1='Jabar')
n.add('Line', 'Jakarta_Jabar', bus0='Jakarta', bus1='Jabar')
n.add('Line', 'Jabar_Jateng', bus0='Jabar', bus1='Jateng')
n.add('Line', 'Jateng_Jatim', bus0='Jateng', bus1='Jatim')
n.add('Line', 'Jatim_Bali', bus0='Jatim', bus1='Bali')

for line in n.lines.index:
    n.lines.at[line, 's_nom'] = 500
    n.lines.at[line, 'x'] = 0.01
    n.lines.at[line, 'r'] = 0.01

# read capacity factor
p_max_pu = pd.read_csv('inputs/time-series-pypsa-solar-wind.csv')

# add snapshot horizon
n.set_snapshots(p_max_pu.index)

# add generators - capacity, opex
for region in ['Banten', 'Jakarta', 'Jabar', 'Jateng', 'Jatim', 'Bali']:
    n.add('Generator', region + '_coal_gen', bus=region, p_nom=500, carrier = 'coal', marginal_cost=20)
    n.add('Generator', region + '_gas_gen', bus=region, p_nom=500, carrier = 'gas', marginal_cost=100)
    n.add('Generator', region + '_solar_gen', bus=region, p_nom = 500, p_max_pu=p_max_pu['solar'], carrier = 'solar', marginal_cost=0)
    n.add('Generator', region + '_onwind_gen', bus=region, p_nom = 500, p_max_pu=p_max_pu['onwind'], carrier = 'onwind', marginal_cost=0)

# sanitize network and add carriers
n.sanitize()

# %%
# optimize for snapshot
n.optimize()

# %%
n.statistics().T
# %%
