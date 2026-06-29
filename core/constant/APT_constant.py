'''
    This file contains constants that are relevant to the APTsource data type.
'''
# Feedrate unit
FEED_UNIT = {
    "MMPM":      0,
    "MMPR":      1,
    "IPM":       2,
    "IPR":       3,
    "PERMIN":    4,
    "PERREV":    5
}
''' movement speed unit with :
* MMPM : millimeters per minute
* MMPR : millimeters per revolution
* IPM : inches per minute
* IPR : inches per revolution
* PERMIN : per minute
* PERREV : per revolution'''

# Rotation speed unit
R_UNIT = {
    "RPM":    0,
    "SFM":    1,
    "SMM":    2
}
''' rotation speed unit with :
* RPM : revolutions per minute
* SFM : surface feet per minute
* SMM : surface meters per minute'''

# Milling direction
DIRECTION = {
    "CLW":     -1,
    "OFF":      0,
    "CCLW":     1
}
''' milling direction with :
* CLW : clockwise
* CCLW : counterclockwise
* OFF : milling is off
'''

# Dynamic correction
DYN_CORR = {
    "OFF":  0,
    "RIGHT":   1,
    "LEFT":    2
}
''' dynamic correction with :
* CENTER : center of tool is center of movement
* RIGHT : right of tool is center of movement
* LEFT : left of tool is center of movement
'''

# Lubrification
LUBRIFICATION = {
    "OFF":       0,
    "ON":        1,
    "MIST":      2
}
''' lubrication with :
* OFF : lubrication is off
* ON : lubrication is on and/or in flood mode
* MIST : lubrication is in mist mode
'''
