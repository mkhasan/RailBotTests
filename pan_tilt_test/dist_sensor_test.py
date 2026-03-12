
PROXY_DISTANCE_MAX = 100000
def covert_to_dist(a, b):
    adc = (a << 8) + b
    print(f'adc: {adc}')
    if adc < 550:
        dist = PROXY_DISTANCE_MAX
    else:
        adc_v = adc * 3.3 / 4096.0
        dist = 604.95 * ( adc_v ** -1.1904) + 0.5
        dist = int(dist)

    return dist




if __name__ == "__main__":
    position_arr = [225, 2, 27, 0]

    dist = [0, 0]
    for i in range(2):
        k = i*2
        dist[i] = covert_to_dist(position_arr[k+1], position_arr[k])

    print(f'front: {dist[0]} back: {dist[1]}')


