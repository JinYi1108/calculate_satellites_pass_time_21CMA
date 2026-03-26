# 2025-06-26   _, dec, _ = topocentric.radec()更新为_, dec, _ = topocentric.radec('date')


from skyfield.api import load,wgs84, N, S, E, W
from skyfield.iokit import parse_tle_file,load_file
from numpy import array2string
import numpy as np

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

#加载jpl行星星历数据
eph = load('/Users/yangyanbin/Desktop/寻找卫星/de421.bsp')

#起止时间
#t0 = ts.utc(2020, 4, 24, 16,0,0)
#t1 = ts.utc(2020, 4, 25, 16,0,0)
#t1 = ts.utc(2020, 1, 4, 23, 30, 0)


t0 = ts.utc(2025, 4, 15, 8, 0, 0)
t1 = ts.utc(2025, 4, 15, 8, 10, 0)

#with load.open('/Users/yangyanbin/Desktop/寻找卫星/2020_0104_110000_233000starlink.tle') as f:
#with load.open('/Users/yangyanbin/Desktop/寻找卫星/2020_0424_160000_160000starlink.tle') as f:
with load.open('/Users/yangyanbin/Desktop/寻找卫星/20250415-0416/Active_0415.tle') as f:
    satellites = list(parse_tle_file(f, ts))
print('Loaded', len(satellites), 'satellites')



satellite_number = 0

time_steps = ts.linspace(t0, t1, 14400)

for satellite in satellites:
    
    
    
    difference = satellite - bluffton

    topocentric = difference.at(time_steps)
    _, dec, _ = topocentric.radec('date')
    
    findit = np.where(dec.degrees >= 85.0)[0]
    _, _, the_range, _, _, range_rate = topocentric.frame_latlon_and_rates(bluffton)


    

    if len(findit) > 0:

        satellite_number+=1
        print('========'*7)
        
        print(f"\n卫星 {satellite} 在观测期间进入视场，最高赤纬 {np.max(dec.degrees):.4f}°")
        for idx in findit:
            print(f"  时间 {time_steps[idx].utc_strftime('%Y-%m-%d %H:%M:%S')}, 赤纬 {dec.degrees[idx]:.4f}°")
            print(range_rate.m_per_s[idx])
            print(the_range.m[idx])


print('找到卫星数 = :',satellite_number)




