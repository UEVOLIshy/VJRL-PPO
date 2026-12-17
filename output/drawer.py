import math
from scipy.signal import savgol_filter
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import sem, t
from scipy import stats
from scipy.signal import savgol_filter
from matplotlib.ticker import ScalarFormatter
from matplotlib.ticker import PercentFormatter
import os

from matplotlib import gridspec
# 创建输出目录
output_dir = "../../train_curve_draw/paper_figures"
os.makedirs(output_dir, exist_ok=True)
# 设置全局字体和绘图参数（符合期刊要求）
plt.rcParams.update({
    'font.family': 'sans-serif',
    "font.serif": ["Arial"],  # 指定首选字体
    # "font.serif": ["Times"],  # 指定首选字体
    "mathtext.fontset": "stix",    # 数学公式字体（兼容Times）
    "axes.unicode_minus": False,    # 解决负号显示问题
    'font.size': 7.5,
    'axes.labelsize': 10,
    'axes.titlesize': 10,
    'legend.fontsize': 10,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.dpi': 600,
    'savefig.dpi': 600,
    'figure.autolayout': True
})


window_size = 21
order = 3
# 计算95%置信区间 (考虑小样本修正)
confidence = 0.95
random_seed_num = 5
train_step_M = 90
n_seeds = 5
df = n_seeds - 1

############################### sar-ppo ################################
sar_file_num = random_seed_num
sar_data_length = 822
sar_window_size = window_size-0
sar_success_rate_file = []
sar_success_rate_list = []
for i in range(sar_file_num):
    sar_success_rate_file.append(pd.read_csv(f'sar_{i + 1}_value.csv'))
sar_x = (np.array(sar_success_rate_file[0]['Step'].tolist()[:sar_data_length]) / 1e6)

for i in range(sar_file_num):
    sar_success_rate_list.append(sar_success_rate_file[i]['Value'].tolist()[:sar_data_length])


sar_rate = np.clip(np.array(sar_success_rate_list), 0.0, 1.0)

sar_rate_mean = np.mean(sar_rate, axis=0)
sar_rate_std = np.std(sar_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * sar_rate_std / math.sqrt(n_seeds)

sar_rate_max = np.clip(sar_rate_mean + ci_half, 0.0, 1.0)
sar_rate_min = np.clip(sar_rate_mean - ci_half, 0.0, 1.0)

print(f"sar rate mean is: {100*np.mean(sar_rate_mean[sar_data_length-50:sar_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[sar_data_length-50:sar_data_length])}")

sar_rate_max = savgol_filter(sar_rate_max, sar_window_size, order)
sar_rate_min = savgol_filter(sar_rate_min, sar_window_size, order)
sar_rate_mean = savgol_filter(sar_rate_mean, sar_window_size, order)


############################### figar-ppo ################################
figar_file_num = random_seed_num
figar_data_length = 843
figar_window_size = window_size
figar_success_rate_file = []
figar_success_rate_list = []
for i in range(figar_file_num):
    figar_success_rate_file.append(pd.read_csv(f'figar_{i + 1}_value.csv'))
figar_x = (np.array(figar_success_rate_file[0]['Step'].tolist()[:figar_data_length]) / 1e6)

for i in range(figar_file_num):
    figar_success_rate_list.append(figar_success_rate_file[i]['Value'].tolist()[:figar_data_length])


figar_rate = np.clip(np.array(figar_success_rate_list), 0.0, 1.0)

figar_rate_mean = np.mean(figar_rate, axis=0)
figar_rate_std = np.std(figar_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * figar_rate_std / math.sqrt(n_seeds)

figar_rate_max = np.clip(figar_rate_mean + ci_half, 0.0, 1.0)
figar_rate_min = np.clip(figar_rate_mean - ci_half, 0.0, 1.0)

print(f"figar rate mean is: {100*np.mean(figar_rate_mean[figar_data_length-50:figar_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[figar_data_length-50:figar_data_length])}")

figar_rate_max = savgol_filter(figar_rate_max, figar_window_size, order)
figar_rate_min = savgol_filter(figar_rate_min, figar_window_size, order)
figar_rate_mean = savgol_filter(figar_rate_mean, figar_window_size, order)


############################### vjrl-ppo ################################
vjrl_file_num = random_seed_num
vjrl_data_length = 880
vjrl_window_size = window_size
vjrl_success_rate_file = []
vjrl_success_rate_list = []
for i in range(vjrl_file_num):
    vjrl_success_rate_file.append(pd.read_csv(f'vjrl_{i + 1}_value.csv'))
vjrl_x = (np.array(vjrl_success_rate_file[0]['Step'].tolist()[:vjrl_data_length]) / 1e6)

for i in range(vjrl_file_num):
    vjrl_success_rate_list.append(vjrl_success_rate_file[i]['Value'].tolist()[:vjrl_data_length])


vjrl_rate = np.clip(np.array(vjrl_success_rate_list), 0.0, 1.0)

vjrl_rate_mean = np.mean(vjrl_rate, axis=0)
vjrl_rate_std = np.std(vjrl_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * vjrl_rate_std / math.sqrt(n_seeds)

vjrl_rate_max = np.clip(vjrl_rate_mean + ci_half, 0.0, 1.0)
vjrl_rate_min = np.clip(vjrl_rate_mean - ci_half, 0.0, 1.0)

print(f"vjrl_ppo rate mean is: {100*np.mean(vjrl_rate_mean[vjrl_data_length-50:vjrl_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[vjrl_data_length-50:vjrl_data_length])}")

vjrl_rate_max = savgol_filter(vjrl_rate_max, vjrl_window_size, order)
vjrl_rate_min = savgol_filter(vjrl_rate_min, vjrl_window_size, order)
vjrl_rate_mean = savgol_filter(vjrl_rate_mean, vjrl_window_size, order)

############################### vjrl_npg ################################
vjrl_npg_file_num = random_seed_num
vjrl_npg_data_length = 800
vjrl_npg_window_size = window_size + 0
vjrl_npg_success_rate_file = []
vjrl_npg_success_rate_list = []
for i in range(vjrl_npg_file_num):
    vjrl_npg_success_rate_file.append(pd.read_csv(f'vjrl_npg_{i + 1}_value.csv'))
vjrl_npg_x = (np.array(vjrl_npg_success_rate_file[0]['Step'].tolist()[:vjrl_npg_data_length]) / 1e6)

for i in range(vjrl_npg_file_num):
    vjrl_npg_success_rate_list.append(vjrl_npg_success_rate_file[i]['Value'].tolist()[:vjrl_npg_data_length])


vjrl_npg_rate = np.clip(np.array(vjrl_npg_success_rate_list), 0.0, 1.0)

vjrl_npg_rate_mean = np.mean(vjrl_npg_rate, axis=0)
vjrl_npg_rate_std = np.std(vjrl_npg_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * vjrl_npg_rate_std / math.sqrt(n_seeds)

vjrl_npg_rate_max = np.clip(vjrl_npg_rate_mean + ci_half, 0.0, 1.0)
vjrl_npg_rate_min = np.clip(vjrl_npg_rate_mean - ci_half, 0.0, 1.0)

print(f"vjrl_npg rate mean is: {100*np.mean(vjrl_npg_rate_mean[vjrl_npg_data_length-50:vjrl_npg_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[vjrl_npg_data_length-50:vjrl_npg_data_length])}")

vjrl_npg_rate_max = savgol_filter(vjrl_npg_rate_max, vjrl_npg_window_size, order)
vjrl_npg_rate_min = savgol_filter(vjrl_npg_rate_min, vjrl_npg_window_size, order)
vjrl_npg_rate_mean = savgol_filter(vjrl_npg_rate_mean, vjrl_npg_window_size, order)

############################### asi ################################
asi_file_num = random_seed_num
asi_data_length = 250
asi_window_size = window_size + -10
asi_success_rate_file = []
asi_success_rate_list = []
for i in range(asi_file_num):
    asi_success_rate_file.append(pd.read_csv(f'asi_{i + 1}_value.csv'))
asi_x = (np.array(asi_success_rate_file[0]['Step'].tolist()[:asi_data_length]) / 1e6)

for i in range(asi_file_num):
    asi_success_rate_list.append(asi_success_rate_file[i]['Value'].tolist()[:asi_data_length])

asi_rate = np.clip(np.array(asi_success_rate_list), 0.0, 1.0)

asi_rate_mean = np.mean(asi_rate, axis=0)
asi_rate_std = np.std(asi_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * asi_rate_std / math.sqrt(n_seeds)

asi_rate_max = np.clip(asi_rate_mean + ci_half, 0.0, 1.0)
asi_rate_min = np.clip(asi_rate_mean - ci_half, 0.0, 1.0)

print(f"asi rate mean is: {100*np.mean(asi_rate_mean[asi_data_length-50:asi_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[asi_data_length-50:asi_data_length])}")

asi_rate_max = savgol_filter(asi_rate_max, asi_window_size, order)
asi_rate_min = savgol_filter(asi_rate_min, asi_window_size, order)
asi_rate_mean = savgol_filter(asi_rate_mean, asi_window_size, order)

############################### drnd ################################
drnd_file_num = random_seed_num
drnd_data_length = 1000
drnd_window_size = window_size + 0
drnd_success_rate_file = []
drnd_success_rate_list = []
for i in range(drnd_file_num):
    drnd_success_rate_file.append(pd.read_csv(f'drnd_{i + 1}_value.csv'))
drnd_x = (np.array(drnd_success_rate_file[0]['Step'].tolist()[:drnd_data_length]) / 1e6)

for i in range(drnd_file_num):
    drnd_success_rate_list.append(drnd_success_rate_file[i]['Value'].tolist()[:drnd_data_length])

drnd_rate = np.clip(np.array(drnd_success_rate_list), 0.0, 1.0)

drnd_rate_mean = np.mean(drnd_rate, axis=0)
drnd_rate_std = np.std(drnd_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * drnd_rate_std / math.sqrt(n_seeds)

drnd_rate_max = np.clip(drnd_rate_mean + ci_half, 0.0, 1.0)
drnd_rate_min = np.clip(drnd_rate_mean - ci_half, 0.0, 1.0)

print(f"drnd rate mean is: {100*np.mean(drnd_rate_mean[drnd_data_length-50:drnd_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[drnd_data_length-50:drnd_data_length])}")

drnd_rate_max = savgol_filter(drnd_rate_max, drnd_window_size, order)
drnd_rate_min = savgol_filter(drnd_rate_min, drnd_window_size, order)
drnd_rate_mean = savgol_filter(drnd_rate_mean, drnd_window_size, order)

############################### rnd ################################
rnd_file_num = random_seed_num
rnd_data_length = 800
rnd_window_size = window_size + 10
rnd_success_rate_file = []
rnd_rewards_file = []
rnd_success_rate_list = []
rnd_rewards_list = []
for i in range(rnd_file_num):
    rnd_success_rate_file.append(pd.read_csv(f'rnd_{i + 1}_value.csv'))
rnd_x = (np.array(rnd_success_rate_file[0]['Step'].tolist()[:rnd_data_length]) / 1e6)

for i in range(rnd_file_num):
    rnd_success_rate_list.append(rnd_success_rate_file[i]['Value'].tolist()[:rnd_data_length])

rnd_rate = np.clip(np.array(rnd_success_rate_list), 0.0, 1.0)

rnd_rate_mean = np.mean(rnd_rate, axis=0)
rnd_rate_std = np.std(rnd_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * rnd_rate_std / math.sqrt(n_seeds)

rnd_rate_max = np.clip(rnd_rate_mean + ci_half, 0.0, 1.0)
rnd_rate_min = np.clip(rnd_rate_mean - ci_half, 0.0, 1.0)

print(f"rnd rate mean is: {100*np.mean(rnd_rate_mean[rnd_data_length-50:rnd_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[rnd_data_length-50:rnd_data_length])}")

rnd_rate_max = savgol_filter(rnd_rate_max, rnd_window_size, order)
rnd_rate_min = savgol_filter(rnd_rate_min, rnd_window_size, order)
rnd_rate_mean = savgol_filter(rnd_rate_mean, rnd_window_size, order)

############################### normal npg ################################
npg_file_num = random_seed_num
npg_data_length = 800
npg_window_size = window_size + 0
npg_success_rate_file = []
npg_rewards_file = []
npg_success_rate_list = []
npg_rewards_list = []
for i in range(npg_file_num):
    npg_success_rate_file.append(pd.read_csv(f'npg_{i + 1}_value.csv'))

npg_x = (np.array(npg_success_rate_file[0]['Step'].tolist()[:npg_data_length]) / 1e6)

for i in range(npg_file_num):
    npg_success_rate_list.append(npg_success_rate_file[i]['Value'].tolist()[:npg_data_length])

npg_rate = np.clip(np.array(npg_success_rate_list), 0.0, 1.0)

npg_rate_mean = np.mean(npg_rate, axis=0)
npg_rate_std = np.std(npg_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * npg_rate_std / math.sqrt(n_seeds)

npg_rate_max = np.clip(npg_rate_mean + ci_half, 0.0, 1.0)
npg_rate_min = np.clip(npg_rate_mean - ci_half, 0.0, 1.0)

print(f"npg rate mean is: {100*np.mean(npg_rate_mean[npg_data_length-50:npg_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[npg_data_length-50:npg_data_length])}")

npg_rate_max = savgol_filter(npg_rate_max, npg_window_size, order)
npg_rate_min = savgol_filter(npg_rate_min, npg_window_size, order)
npg_rate_mean = savgol_filter(npg_rate_mean, npg_window_size, order)


############################### reward shaping ################################
reward_shaping_file_num = random_seed_num
reward_shaping_data_length = 800
reward_shaping_window_size = window_size + -10
reward_shaping_success_rate_file = []
reward_shaping_rewards_file = []
reward_shaping_success_rate_list = []
reward_shaping_rewards_list = []
for i in range(reward_shaping_file_num):
    reward_shaping_success_rate_file.append(pd.read_csv(f'reward_shaping_{i + 1}_value.csv'))
reward_shaping_x = (np.array(reward_shaping_success_rate_file[0]['Step'].tolist()[:reward_shaping_data_length]) / 1e6)

for i in range(reward_shaping_file_num):
    reward_shaping_success_rate_list.append(reward_shaping_success_rate_file[i]['Value'].tolist()[:reward_shaping_data_length])

reward_shaping_rate = np.clip(np.array(reward_shaping_success_rate_list), 0.0, 1.0)

reward_shaping_rate_mean = np.mean(reward_shaping_rate, axis=0)
reward_shaping_rate_std = np.std(reward_shaping_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * reward_shaping_rate_std / math.sqrt(n_seeds)

reward_shaping_rate_max = np.clip(reward_shaping_rate_mean + ci_half, 0.0, 1.0)
reward_shaping_rate_min = np.clip(reward_shaping_rate_mean - ci_half, 0.0, 1.0)

print(f"reward_shaping rate mean is: {100*np.mean(reward_shaping_rate_mean[reward_shaping_data_length-50:reward_shaping_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[reward_shaping_data_length-50:reward_shaping_data_length])}")

reward_shaping_rate_max = savgol_filter(reward_shaping_rate_max, reward_shaping_window_size, order)
reward_shaping_rate_min = savgol_filter(reward_shaping_rate_min, reward_shaping_window_size, order)
reward_shaping_rate_mean = savgol_filter(reward_shaping_rate_mean, reward_shaping_window_size, order)

############################### normal PPO ################################
ppo_file_num = random_seed_num
ppo_data_length = 800
ppo_window_size = window_size + -10
ppo_success_rate_file = []
ppo_rewards_file = []
ppo_success_rate_list = []
ppo_rewards_list = []
for i in range(ppo_file_num):
    ppo_success_rate_file.append(pd.read_csv(f'ppo_{i + 1}_value.csv'))
ppo_x = (np.array(ppo_success_rate_file[0]['Step'].tolist()[:ppo_data_length]) / 1e6)

for i in range(ppo_file_num):
    ppo_success_rate_list.append(ppo_success_rate_file[i]['Value'].tolist()[:ppo_data_length])

ppo_rate = np.clip(np.array(ppo_success_rate_list), 0.0, 1.0)

ppo_rate_mean = np.mean(ppo_rate, axis=0)
ppo_rate_std = np.std(ppo_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * ppo_rate_std / math.sqrt(n_seeds)

ppo_rate_max = np.clip(ppo_rate_mean + ci_half, 0.0, 1.0)
ppo_rate_min = np.clip(ppo_rate_mean - ci_half, 0.0, 1.0)

print(f"ppo rate mean is: {100*np.mean(ppo_rate_mean[ppo_data_length-50:ppo_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[ppo_data_length-50:ppo_data_length])}")

ppo_rate_max = savgol_filter(ppo_rate_max, ppo_window_size, order)
ppo_rate_min = savgol_filter(ppo_rate_min, ppo_window_size, order)
ppo_rate_mean = savgol_filter(ppo_rate_mean, ppo_window_size, order)

############################## random_gate PPO #################################
random_gate_ppo_file_num = random_seed_num
random_gate_data_length = 893
random_gate_window_size = window_size + 8
random_gate_ppo_success_rate_file = []
random_gate_ppo_rewards_file = []
random_gate_ppo_success_rate_list = []
random_gate_ppo_rewards_list = []

for i in range(random_gate_ppo_file_num):
    random_gate_ppo_success_rate_file.append(pd.read_csv(f'random_gate_{i+1}_value.csv'))
    random_gate_ppo_success_rate_list.append(random_gate_ppo_success_rate_file[i]['Value'].tolist()[:random_gate_data_length])

random_gate_x = (np.array(random_gate_ppo_success_rate_file[1]['Step'].tolist()[:random_gate_data_length]) / 1e6)


random_gate_rate = np.clip(np.array(random_gate_ppo_success_rate_list), 0.0, 1.0)

random_gate_rate_mean = np.mean(random_gate_rate, axis=0)
random_gate_rate_std = np.std(random_gate_rate, axis=0, ddof=1)   # 样本标准差，ddof=1

# t 分布临界值：5 个种子时 df=4, t≈2.776；10 个种子时 df=9, t≈2.262
t_val = stats.t.ppf((1 + confidence) / 2, df)

# 95% 置信区间半宽 = t * std / sqrt(n)
ci_half = t_val * random_gate_rate_std / math.sqrt(n_seeds)

random_gate_rate_max = np.clip(random_gate_rate_mean + ci_half, 0.0, 1.0)
random_gate_rate_min = np.clip(random_gate_rate_mean - ci_half, 0.0, 1.0)

print(f"random gate rate mean is: {100*np.mean(random_gate_rate_mean[random_gate_data_length-50:random_gate_data_length])}, "
      f"0.5CI is {100*np.mean(ci_half[random_gate_data_length-50:random_gate_data_length])}")

random_gate_rate_max = savgol_filter(random_gate_rate_max, random_gate_window_size, order)
random_gate_rate_min = savgol_filter(random_gate_rate_min, random_gate_window_size, order)
random_gate_rate_mean = savgol_filter(random_gate_rate_mean, random_gate_window_size, order)


# 单图绘制win rate曲线图
fig_win, ax = plt.subplots(figsize=(6, 4.5), dpi=300)

# 绘制曲线（仅保留CARL变体对比）
plt.plot(vjrl_x[:vjrl_data_length], vjrl_rate_mean[:vjrl_data_length],
         label='VJRL-PPO', lw=1.8, color='#C71585', zorder=5)
ax.plot(vjrl_npg_x[:vjrl_npg_data_length], vjrl_npg_rate_mean[:vjrl_npg_data_length],
        label='VJRL-NPG', lw=1.8, color='#118ab2', zorder=4) # 118ab2 2a9d8f
plt.plot(random_gate_x[:random_gate_data_length], random_gate_rate_mean[:random_gate_data_length],
         label='Random-Gate-PPO', lw=1.8, color='#59321D', zorder=3)
plt.plot(figar_x[:figar_data_length], figar_rate_mean[:figar_data_length],
         label='FiGAR', lw=1.8, color='#5e548e', zorder=3)  # 5e548e  72626C
plt.plot(sar_x[:sar_data_length], sar_rate_mean[:sar_data_length],
         label='SAR', lw=1.8, color='#2B4832', zorder=3)
plt.plot(npg_x[:npg_data_length], npg_rate_mean[:npg_data_length],
         label='NPG', lw=1.8, color='#798223', zorder=3)
plt.plot(ppo_x[:ppo_data_length], ppo_rate_mean[:ppo_data_length],
         label='PPO', lw=1.8, color='#355473', zorder=3)  # #FAE7F2 355473
ax.plot(rnd_x[:rnd_data_length], rnd_rate_mean[:rnd_data_length],
        label='PPO+RND', lw=1.8, color='#BB6F32', zorder=3)
ax.plot(drnd_x[:drnd_data_length], drnd_rate_mean[:drnd_data_length],
        label='PPO+DRND', lw=1.8, color='#2a9d8f', zorder=3)
plt.plot(reward_shaping_x[:reward_shaping_data_length], reward_shaping_rate_mean[:reward_shaping_data_length],
         label='PPO+RS', lw=1.8, color='#9f86c0', zorder=3)
ax.plot(asi_x[:asi_data_length], asi_rate_mean[:asi_data_length],
        label='ASI', lw=1.8, color='#b56576', zorder=3)


# 填充置信区间
plt.fill_between(vjrl_x[:vjrl_data_length],
                 vjrl_rate_max[:vjrl_data_length],
                 vjrl_rate_min[:vjrl_data_length],
                 alpha=0.2, facecolor='#C71585', edgecolor='none', linewidth=1, zorder=4)  # C71585 862F5C
ax.fill_between(vjrl_npg_x[:vjrl_npg_data_length],
                vjrl_npg_rate_max[:vjrl_npg_data_length],
                vjrl_npg_rate_min[:vjrl_npg_data_length],
                alpha=0.2, facecolor='#118ab2', edgecolor='none', linewidth=1, zorder=4)

plt.fill_between(random_gate_x[:random_gate_data_length],
                 random_gate_rate_max[:random_gate_data_length],
                 random_gate_rate_min[:random_gate_data_length],
                 alpha=0.2, facecolor='#59321D', edgecolor='none',  linewidth=1, zorder=2)
ax.fill_between(figar_x[:figar_data_length],
                figar_rate_max[:figar_data_length],
                figar_rate_min[:figar_data_length],
                alpha=0.2, facecolor='#5e548e', edgecolor='none', zorder=2)
ax.fill_between(sar_x[:sar_data_length],
                sar_rate_max[:sar_data_length],
                sar_rate_min[:sar_data_length],
                alpha=0.2, facecolor='#2B4832', edgecolor='none', zorder=2)
ax.fill_between(npg_x[:npg_data_length],
                npg_rate_max[:npg_data_length],
                npg_rate_min[:npg_data_length],
                alpha=0.2, facecolor='#798223', edgecolor='none', zorder=2)
plt.fill_between(ppo_x[:ppo_data_length],
                 ppo_rate_max[:ppo_data_length],
                 ppo_rate_min[:ppo_data_length],
                 alpha=0.2, facecolor='#355473', edgecolor='none', linewidth=1, zorder=2)
ax.fill_between(rnd_x[:rnd_data_length],
                rnd_rate_max[:rnd_data_length],
                rnd_rate_min[:rnd_data_length],
                alpha=0.2, facecolor='#BB6F32', edgecolor='none', zorder=2)
ax.fill_between(drnd_x[:drnd_data_length],
                drnd_rate_max[:drnd_data_length],
                drnd_rate_min[:drnd_data_length],
                alpha=0.2, facecolor='#2a9d8f', edgecolor='none', zorder=2)
ax.fill_between(reward_shaping_x[:reward_shaping_data_length],
                reward_shaping_rate_max[:reward_shaping_data_length],
                reward_shaping_rate_min[:reward_shaping_data_length],
                alpha=0.2, facecolor='#9f86c0', edgecolor='none', zorder=2)
ax.fill_between(asi_x[:asi_data_length],
                asi_rate_max[:asi_data_length],
                asi_rate_min[:asi_data_length],
                alpha=0.2, facecolor='#b56576', edgecolor='none', zorder=2)


# 纵轴百分比格式化
ax.yaxis.set_major_formatter(PercentFormatter(xmax=1.0, decimals=0))
ax.set_ylim(0, 1)

# 刻度标记向内
ax.tick_params(axis='both', direction='in', which='both',
               top=True, right=True, length=4, width=0.8)

# ===== 核心修改1: 横轴标签使用科学计数法上标 =====
ax.set_xlabel(r'Sampling steps ($10^6$)', fontsize=11, labelpad=8)
ax.set_ylabel('Win rate', fontsize=11, labelpad=8)
ax.set_xlim(0, train_step_M)

# 网格线
ax.grid(linestyle='--', alpha=0.35, linewidth=0.7, zorder=1)

# ===== 核心修改2: 移除图例边框 =====
ax.legend(loc='upper left', frameon=False, fontsize=10,  # 关键：frameon=False
          handletextpad=0.4, handlelength=1.8)

# 保存高分辨率图像
output_path = os.path.join(output_dir, 'fig1_win_rate_comparison.png')
fig_win.savefig(output_path, bbox_inches='tight', dpi=1000,
                facecolor='white', edgecolor='none')
plt.show()
plt.close(fig_win)



# # 单图绘制average critical state interval steps曲线图
# fig_win, ax = plt.subplots(figsize=(6, 3), dpi=600)
# # fig_win, ax = plt.figure(figsize=(4.5, 4.5), dpi=300)
# plt.plot(giaa_x[:giaa_data_length], interval_step_mean[:giaa_data_length], lw=1.8, color='#976666')
# plt.fill_between(giaa_x[:giaa_data_length], interval_step_max[:giaa_data_length], interval_step_min[:giaa_data_length], alpha=0.3, facecolor='#976666', edgecolor='#976666', linewidth=1)
# plt.xlabel('sampling steps ($10^6$)', fontsize=10)
# plt.ylabel('average macro-action sojourn steps', fontsize=10)
# plt.xlim(0, 40)
# plt.ylim(0, 60)
# # 刻度标记向内
# ax.tick_params(axis='both', direction='in', which='both',
#                top=True, right=True, length=4, width=0.8)
# # 网格线
# ax.grid(linestyle='--', alpha=0.35, linewidth=0.7, zorder=1)
#
# # 保存图片
# fig_win.savefig(os.path.join(output_dir, 'average critical state interval steps.png'),
#              bbox_inches='tight', dpi=600)
# plt.show()


# # 单图绘制rate曲线图
# fig_win = plt.figure(figsize=(6, 4.5), dpi=300)
# plt.plot(carl_x[:carl_data_length], carl_ppo_rate_mean[:carl_data_length], label='CARL with CTT', lw=1.8, color='#C71585', zorder=5)
# # plt.plot(giaa_x[:giaa_data_length], gaii_ppo_rate_mean[:giaa_data_length], label='heuristic D2RL', lw=1.8, color='#BB6F32', zorder=2)
# plt.plot(trans_x[:trans_data_length], trans_ppo_rate_mean[:trans_data_length], label='CARL with TT', lw=1.8, color='#37613C', zorder=5)
# # plt.plot(random_gate_x[:random_gate_data_length], random_gate_ppo_rate_mean[:random_gate_data_length], label='uniform D2RL', lw=1.8, color='#8D6B61', zorder=2)
# # plt.plot(ppo_x[:ppo_data_length], ppo_rate_mean[:ppo_data_length], label='PPO', lw=1.8, color='#355473', zorder=2)
#
# plt.fill_between(carl_x[:carl_data_length], carl_ppo_rate_max[:carl_data_length], carl_ppo_rate_min[:carl_data_length], alpha=0.3, facecolor='#C71585', edgecolor='#C71585', linewidth=1, zorder=5)
# # plt.fill_between(giaa_x[:giaa_data_length], gaii_ppo_rate_max[:giaa_data_length], gaii_ppo_rate_min[:giaa_data_length], alpha=0.3, facecolor='#BB6F32', edgecolor='#BB6F32', linewidth=1, zorder=2)
# plt.fill_between(trans_x[:trans_data_length], trans_ppo_rate_max[:trans_data_length], trans_ppo_rate_min[:trans_data_length], alpha=0.3, facecolor='#37613C', edgecolor='#37613C', linewidth=1, zorder=2)
# # plt.fill_between(random_gate_x[:random_gate_data_length], random_gate_ppo_rate_max[:random_gate_data_length], random_gate_ppo_rate_min[:random_gate_data_length], alpha=0.3, facecolor='#8D6B61', edgecolor='#8D6B61', linewidth=1, zorder=2)
# # plt.fill_between(ppo_x[:ppo_data_length], ppo_rate_max[:ppo_data_length], ppo_rate_min[:ppo_data_length], alpha=0.3, facecolor='#355473', edgecolor='#355473', linewidth=1, zorder=2)
#
#
# plt.xlabel('Sampling steps/(M)', fontsize=10)
# plt.ylabel('Win rate', fontsize=10)
# plt.xlim(0, 100)
# plt.ylim(0, 1)
# plt.legend(loc='upper left')
# # plt.legend(ncol=2)
# plt.grid(linestyle='--', alpha=0.4)
# # 保存图片
# fig_win.savefig(os.path.join(output_dir, 'fig1_win_rate_comparison.png'), bbox_inches='tight', dpi=600)
# plt.show()



# # 单图绘制rate曲线图
# fig_win = plt.figure(figsize=(6, 4.5), dpi=300)
# plt.plot(x[:data_length], gaii_ppo_rate_mean[:data_length], marker='^', markersize=4, markevery=20, label='CSRF-PPO(our)', lw=1.8, color='black')
# plt.plot(x[:data_length], ppo_rate_mean[:data_length], marker='s', markersize=4, markevery=20, label='PPO', lw=1.8, color='black')
# plt.xlabel('sampling steps/(M)', fontsize=10)
# plt.ylabel('win rate', fontsize=10)
# plt.xlim(0, 42)
# plt.ylim(0, 1)
# plt.legend(loc='upper left')
# plt.grid(linestyle='--', alpha=0.4)
# plt.show()
# # 保存图片
# fig_win.savefig(os.path.join(output_dir, 'fig1_win_rate_comparison.png'),
#              bbox_inches='tight', dpi=600)

# # 单图绘制rew曲线图
# fig_rew = plt.figure(figsize=(6, 4.5), dpi=300)
# plt.plot(x[:data_length], gaii_ppo_rew_mean[:data_length], marker='^', markersize=4, markevery=20, label='CSRF-PPO(our)', lw=1.8, color='black')
# plt.plot(x[:data_length], ppo_rew_mean[:data_length], marker='s', markersize=4, markevery=20, label='PPO', lw=1.8, color='black')
# plt.xlabel('sampling steps/(M)', fontsize=10)
# plt.ylabel('reward', fontsize=10)
# plt.xlim(0, 42)
# plt.ylim(0, 1)
# plt.legend(loc='upper left')
# plt.grid(linestyle='--', alpha=0.4)
# plt.show()
# # 保存图片
# fig_rew.savefig(os.path.join(output_dir, 'fig2_reward_comparison.png'),
#              bbox_inches='tight', dpi=600)


# # 单图绘制rate曲线图
# fig_win = plt.figure(figsize=(6, 4.5), dpi=300)
# plt.plot(x[:giaa_data_length], gaii_ppo_rate_mean[:giaa_data_length], label='CSRF-PPO(our)', lw=1.8, color='#C71585')
# plt.plot(x[:giaa_data_length], ppo_rate_mean[:giaa_data_length], label='PPO', lw=1.8, color='#355473')
# plt.fill_between(x[:giaa_data_length], ppo_rate_max[:giaa_data_length], ppo_rate_min[:giaa_data_length], alpha=0.3, facecolor='#355473', edgecolor='#355473', linewidth=1)
# plt.fill_between(x[:giaa_data_length], gaii_ppo_rate_max[:giaa_data_length], gaii_ppo_rate_min[:giaa_data_length], alpha=0.3, facecolor='#C71585', edgecolor='#C71585', linewidth=1)
# plt.xlabel('sampling steps/(M)', fontsize=10)
# plt.ylabel('win rate', fontsize=10)
# plt.xlim(0, 42)
# plt.ylim(0, 1)
# plt.legend(loc='upper left')
# plt.grid(linestyle='--', alpha=0.4)
# plt.show()
# # 保存图片
# fig_win.savefig(os.path.join(output_dir, 'fig1_win_rate_comparison.png'),
#              bbox_inches='tight', dpi=600)
# # 单图绘制rate曲线图
# fig_win = plt.figure(figsize=(6, 4.5), dpi=300)
# plt.plot(x[:data_length], gaii_ppo_rate_mean[:data_length], label='CSRF-PPO(our)', lw=1.8, color='#C71585')
# plt.plot(x[:data_length], ppo_rate_mean[:data_length], label='PPO', lw=1.8, color='#355473')
# plt.fill_between(x[:data_length], ppo_rate_max[:data_length], ppo_rate_min[:data_length], alpha=0.3, facecolor='#355473', edgecolor='#355473', linewidth=1)
# plt.fill_between(x[:data_length], gaii_ppo_rate_max[:data_length], gaii_ppo_rate_min[:data_length], alpha=0.3, facecolor='#C71585', edgecolor='#C71585', linewidth=1)
# plt.xlabel('Training Steps', fontsize=10)
# plt.ylabel('Win Rate', fontsize=10)
# plt.xlim(0, 4.2e7)
# plt.ylim(0, 1)
# plt.legend(loc='upper left')
# plt.grid(linestyle='--', alpha=0.4)
# plt.show()
# # 保存图片
# fig_win.savefig(os.path.join(output_dir, 'fig1_win_rate_comparison.png'),
#              bbox_inches='tight', dpi=600)
#
# # # 单图绘制rew曲线图
# fig_rew = plt.figure(figsize=(6, 4.5), dpi=300)
# plt.plot(x[:data_length], gaii_ppo_rew_mean[:data_length], label='CSRF-PPO(our)', lw=1.8, color='#C71585')
# plt.plot(x[:data_length], ppo_rew_mean[:data_length], label='PPO', lw=1.8, color='#355473')
# plt.fill_between(x[:data_length], ppo_rew_max[:data_length], ppo_rew_min[:data_length], alpha=0.3, facecolor='#355473', edgecolor='#355473', linewidth=1)
# plt.fill_between(x[:data_length], gaii_ppo_rew_max[:data_length], gaii_ppo_rew_min[:data_length], alpha=0.3, facecolor='#C71585', edgecolor='#C71585', linewidth=1)
# plt.xlabel('sampling steps/(M)', fontsize=10)
# plt.ylabel('reward', fontsize=10)
# plt.xlim(0, 42)
# plt.ylim(0, 1)
# plt.legend(loc='upper left')
# plt.grid(linestyle='--', alpha=0.4)
# plt.show()
# # 保存图片
# fig_rew.savefig(os.path.join(output_dir, 'fig2_reward_comparison.png'),
#              bbox_inches='tight', dpi=600)

#########################################     划分左右两个子图的奖励曲线       #########################
# fig = plt.figure(figsize=(10, 6), dpi=300) # 整体图形大小
# gs = gridspec.GridSpec(1, 2, width_ratios=[7, 3], wspace=0.05) # 关键参数：宽度比例 7:3
# ax1 = plt.subplot(gs[0]) # 主区间轴
# ax2 = plt.subplot(gs[1], sharey=ax1) # 压缩区间轴，共享Y轴
#
# # 添加网格线 - 纵向每10M，横向每0.2
# for ax in [ax1, ax2]:
#     # 纵向网格线
#     for i in np.arange(0, 201, 20):
#         if (ax == ax1 and i <= 42) or (ax == ax2 and i >= 42):
#             ax.axvline(x=i, color='lightgray', linestyle='-', alpha=0.3)
#     # 横向网格线
#     for j in np.arange(0.0, 1.0, 0.2):
#         ax.axhline(y=j, color='lightgray', linestyle='-', alpha=0.3)
#
# # 绘制左侧图 (0-42M)
# ax1.plot(x[:data_length], gaii_ppo_rew_mean[:data_length], label='CSRF-PPO(our)', lw=1.8, color='#C71585')
# ax1.plot(x[:data_length], ppo_rew_mean[:data_length], label='PPO', lw=1.8, color='#355473')
# ax1.fill_between(x[:data_length], ppo_rew_max[:data_length], ppo_rew_min[:data_length], alpha=0.3, facecolor='#355473', edgecolor='#355473', linewidth=1)
# ax1.fill_between(x[:data_length], gaii_ppo_rew_max[:data_length], gaii_ppo_rew_min[:data_length], alpha=0.3, facecolor='#C71585', edgecolor='#C71585', linewidth=1)
#
# # ax1.plot(x_csrf, y_csrf, 'b-', linewidth=2, label='CSRF-PPO')
# # ax1.plot(x_ppo[x_ppo <= 42], y_ppo[x_ppo <= 42], 'r-', linewidth=2, label='PPO')
# ax1.set_xlim(0, 42)
# ax1.set_ylim(0.0, 1.0)
# # 绘制右侧图 (42-200M) - 压缩显示
# ax2.plot(ppo_x[ppo_x >= 42], ppo_rew_mean[ppo_x >= 42], label='PPO', lw=1.8, color='#355473')
# ax2.fill_between(ppo_x[ppo_x >= 42], ppo_rew_max[ppo_x >= 42], ppo_rew_min[ppo_x >= 42], alpha=0.3, facecolor='#355473', edgecolor='#355473', linewidth=1)
# ax2.set_xlim(42, 200)
# ax2.set_ylim(0, 1.0)
#
# # 隐藏右侧图的左侧脊柱和y轴标签
# ax1.spines['right'].set_visible(False)
# ax2.spines['left'].set_visible(False)
# plt.setp(ax2.get_yticklabels(), visible=False) # 隐藏Y轴刻度标签
# ax2.yaxis.set_ticks_position('none') # 隐藏Y轴刻度线
# ax1.yaxis.tick_left()
# ax1.tick_params(labelright=False)
# # 添加截断标记
# d = 0.5  # 截断标记的大小
# kwargs = dict(marker=[(-1, -d), (1, d)], markersize=12,
#               linestyle="none", color='k', mec='k', mew=1, clip_on=False)
# ax1.plot([1, 1], [0, 1], transform=ax1.transAxes, **kwargs)
# ax2.plot([0, 0], [0, 1], transform=ax2.transAxes, **kwargs)
# # 设置标签
# ax1.set_xlabel('sampling steps/(M)')
# ax2.set_xlabel('continued from left')
# ax1.set_ylabel('reward')
# # 添加图例
# ax1.legend(loc='upper left')
#
# # 8. （可选）在压缩区间添加文本标注，说明情况
# ax2.text(110, 0.35, 'PPO Extended Training\n(No Meaningful Improvement)',
#          ha='center', va='top', fontsize=8)
#
# # 添加标题
# # plt.suptitle('Comparison of Learning Curves: CSRF-PPO vs PPO')
# # 调整布局
# plt.tight_layout()
#
# plt.subplots_adjust(bottom=0.15)  # 根据需求调整值（0.1~0.3）
# # 保存图片
# plt.savefig('rewards_curve.png', dpi=600, bbox_inches='tight')
# plt.show()


# # #########################################     划分左右两个子图的胜率曲线       #########################
# fig = plt.figure(figsize=(10, 6), dpi=300) # 整体图形大小
# gs = gridspec.GridSpec(1, 2, width_ratios=[7, 3], wspace=0.05) # 关键参数：宽度比例 7:3
# ax1 = plt.subplot(gs[0]) # 主区间轴
# ax2 = plt.subplot(gs[1], sharey=ax1) # 压缩区间轴，共享Y轴
#
# # 添加网格线 - 纵向每10M，横向每0.2
# for ax in [ax1, ax2]:
#     # 纵向网格线
#     for i in np.arange(0, 201, 20):
#         if (ax == ax1 and i <= 42) or (ax == ax2 and i >= 42):
#             ax.axvline(x=i, color='lightgray', linestyle='-', alpha=0.3)
#     # 横向网格线
#     for j in np.arange(0.0, 1.0, 0.2):
#         ax.axhline(y=j, color='lightgray', linestyle='-', alpha=0.3)
#
# # 绘制左侧图 (0-42M)
# ax1.plot(x[:data_length], gaii_ppo_rate_mean[:data_length], label='CSRF-PPO(our)', lw=1.8, color='#C71585')
# ax1.plot(x[:data_length], ppo_rate_mean[:data_length], label='PPO', lw=1.8, color='#355473')
# ax1.fill_between(x[:data_length], ppo_rate_max[:data_length], ppo_rate_min[:data_length], alpha=0.3, facecolor='#355473', edgecolor='#355473', linewidth=1)
# ax1.fill_between(x[:data_length], gaii_ppo_rate_max[:data_length], gaii_ppo_rate_min[:data_length], alpha=0.3, facecolor='#C71585', edgecolor='#C71585', linewidth=1)
#
# # ax1.plot(x_csrf, y_csrf, 'b-', linewidth=2, label='CSRF-PPO')
# # ax1.plot(x_ppo[x_ppo <= 42], y_ppo[x_ppo <= 42], 'r-', linewidth=2, label='PPO')
# ax1.set_xlim(0, 42)
# ax1.set_ylim(0.0, 1.0)
# # 绘制右侧图 (42-200M) - 压缩显示
# ax2.plot(ppo_x[ppo_x >= 42], ppo_rate_mean[ppo_x >= 42], label='PPO', lw=1.8, color='#355473')
# ax2.fill_between(ppo_x[ppo_x >= 42], ppo_rate_max[ppo_x >= 42], ppo_rate_min[ppo_x >= 42], alpha=0.3, facecolor='#355473', edgecolor='#355473', linewidth=1)
# ax2.set_xlim(42, 200)
# ax2.set_ylim(0, 1.0)
#
# # 隐藏右侧图的左侧脊柱和y轴标签
# ax1.spines['right'].set_visible(False)
# ax2.spines['left'].set_visible(False)
# plt.setp(ax2.get_yticklabels(), visible=False) # 隐藏Y轴刻度标签
# ax2.yaxis.set_ticks_position('none') # 隐藏Y轴刻度线
# ax1.yaxis.tick_left()
# ax1.tick_params(labelright=False)
# # 添加截断标记
# d = 0.5  # 截断标记的大小
# kwargs = dict(marker=[(-1, -d), (1, d)], markersize=12,
#               linestyle="none", color='k', mec='k', mew=1, clip_on=False)
# ax1.plot([1, 1], [0, 1], transform=ax1.transAxes, **kwargs)
# ax2.plot([0, 0], [0, 1], transform=ax2.transAxes, **kwargs)
# # 设置标签
# ax1.set_xlabel('sampling steps/(M)')
# ax2.set_xlabel('continued from left')
# ax1.set_ylabel('win rate')
# # 添加图例
# ax1.legend(loc='upper left')
#
# # 8. （可选）在压缩区间添加文本标注，说明情况
# ax2.text(110, 0.45, 'PPO Extended Training\n(No Meaningful Improvement)',
#          ha='center', va='top', fontsize=8)
#
# # 添加标题
# # plt.suptitle('Comparison of Learning Curves: CSRF-PPO vs PPO')
# # 调整布局
# plt.tight_layout()
#
# plt.subplots_adjust(bottom=0.15)  # 根据需求调整值（0.1~0.3）
# # 保存图片
# plt.savefig('win_rate_curve.png', dpi=600, bbox_inches='tight')
# plt.show()
#
#
#


# # 绘制rate曲线图
# fig_ppo_full_win, ax = plt.subplots(figsize=(2, 1.5), dpi=300)
# # fig_ppo_full_win = plt.figure(figsize=(1.6, 1.2), dpi=300)
# ax.plot(ppo_x[:ppo_data_length], ppo_rate_mean[:ppo_data_length], label='PPO', color='#355473')
# ax.fill_between(ppo_x[:ppo_data_length], ppo_rate_max[:ppo_data_length], ppo_rate_min[:ppo_data_length], alpha=0.3, facecolor='#355473')
# ax.set_xlim(left=0, right=2e8)
# ax.set_xticks([0, 1e8, 2e8])
# ax.set_ylim(0, 1.0)
# ax.set_yticks([0, 0.5, 1.0])
# plt.grid(alpha=0.3)
# # plt.legend()  # 显示图例
# plt.show()
# # # 指定使用轴坐标系（相对位置）
# # offset_text.set_transform(ax.transAxes)
# # 保存图片
# fig_ppo_full_win.savefig(os.path.join(output_dir, 'fig3_ppo_full_win_rate.png'),
#              bbox_inches='tight', dpi=600)
#
#
#
# #
# # # 绘制rew曲线图
# fig_ppo_full_rew = plt.figure(figsize=(2, 1.5), dpi=300)
# plt.plot(ppo_x[:ppo_data_length], ppo_rew_mean[:ppo_data_length], label='PPO', color='#355473')
# plt.fill_between(ppo_x[:ppo_data_length], ppo_rew_max[:ppo_data_length], ppo_rew_min[:ppo_data_length], alpha=0.3, facecolor='#355473')
# plt.xlim(left=0, right=2e8)
# plt.ylim(0, 1.0)
# plt.yticks([0, 0.5, 1.0])
# # plt.legend()  # 显示图例
# plt.grid(alpha=0.3)
# # plt.show()
# # 保存图片
# # 保存图片
# fig_ppo_full_rew.savefig(os.path.join(output_dir, 'fig4_ppo_full_rew.png'),
#              bbox_inches='tight', dpi=600)
#
#
#
#
