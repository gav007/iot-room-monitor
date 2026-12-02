def raw_to_celsius(raw):

    volts = raw*1.1/1023 #0-1023 steps -> 0-5volts
    celsius = volts*100 #LM35: 10 mV per degree
    celsius = round(celsius, 2)

    return celsius
