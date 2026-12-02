def smooth_data(readings):
    import statistics

    smoothed = statistics.mean(readings)
    smoothed = round(smoothed, 2)

    return smoothed
