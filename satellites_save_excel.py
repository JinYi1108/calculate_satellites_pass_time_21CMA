

from skyfield.api import load
from skyfield.iokit import parse_tle_file,load_file
from skyfield.api import wgs84
from skyfield.api import N, S, E, W
from numpy import array2string
import numpy as np
from datetime import timedelta
import pandas as pd


# 下载TLE数据
def download(x):
    name = f'{x}'  
    base = 'https://celestrak.org/NORAD/elements/gp.php'
    url = base + '?GROUP=starlink&FORMAT=tle'
    load.download(url, filename=name)


#加载卫星数据
ts = load.timescale()

#输入所在位置:纬度、经度、海拔
bluffton = wgs84.latlon(42.9333*N, 86.6833*E,elevation_m=2650)
print(bluffton.itrs_xyz)


#加载jpl行星星历数据
eph = load('/Users/yangyanbin/Desktop/寻找卫星/de421.bsp')

#起止时间
#t0 = ts.utc(2020, 4, 24, 16,0,0)
#t1 = ts.utc(2020, 4, 25, 16,0,0)

t0 = ts.utc(2025, 4, 15, 8, 0, 0)
t1 = ts.utc(2025, 4, 16, 2, 0, 0)

with load.open('/Users/yangyanbin/Desktop/寻找卫星/20250415-0416/Active_0415.tle') as f:
#with load.open('/Users/yangyanbin/Desktop/寻找卫星/2020_0424_160000_160000starlink.tle') as f:
    satellites = list(parse_tle_file(f, ts))
    
print('Loaded', len(satellites), 'satellites')


results = []


satellite_number = 0

time_steps = ts.linspace(t0, t1,259200)


for satellite in satellites:

    
    
    difference = satellite - bluffton
    
    topocentric = difference.at(time_steps)
    _, dec, _ = topocentric.radec('date')
    
    findit = np.where(dec.degrees >= 85.0)[0]
    

    if len(findit) > 0:

        satellite_number+=1
        name = satellite.name
        sat_id = satellite.model.satnum 
        max_dec = np.max(dec.degrees)
        #print(f"\n卫星 {satellite} 在观测期间进入视场，最高赤纬 {np.max(dec.degrees):.4f}°")

        segments = []
        start_idx = findit[0]
        for i in range(1, len(findit)):
            if findit[i] != findit[i - 1] + 1:
                
                end_idx = findit[i - 1]
                segments.append((start_idx, end_idx))
                start_idx = findit[i]
        segments.append((start_idx, findit[-1]))

        for (start, end) in segments:
            bj_start = time_steps[start].utc_datetime() + timedelta(hours=8)
            bj_end = time_steps[end].utc_datetime() + timedelta(hours=8)
            results.append({
                "名字": name,
                "NORAD_ID": sat_id,
                "进入时间（北京时间）": bj_start.strftime('%Y-%m-%d %H:%M:%S'),
                "离开时间（北京时间）": bj_end.strftime('%Y-%m-%d %H:%M:%S'),
                "最高赤纬（度）": round(max_dec, 4)
            })

df = pd.DataFrame(results)
df.to_excel("卫星进入视场记录.xlsx", index=False)
print("Excel文件已保存:卫星进入高赤纬区域记录.xlsx")
#print(f"  区间 {i}：北京时间 {bj_start.strftime('%Y-%m-%d %H:%M:%S')} ~ {bj_end.strftime('%Y-%m-%d %H:%M:%S')}")
        
#for idx in findit:
    #    bj_time = time_steps[idx].utc_datetime() + timedelta(hours=8)
    #    print(f"  时间 {bj_time.strftime('%Y-%m-%d %H:%M:%S')}, 赤纬 {dec.degrees[idx]:.4f}°")


print('找到卫星数 = :',satellite_number)




