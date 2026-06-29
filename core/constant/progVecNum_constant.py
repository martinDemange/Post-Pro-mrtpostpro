'''
This file contain, constant that are relevant to the progVecNum data type.
'''
# progVecNum architecture 
# The architecture is a matrix of matrixes, these matrixes are composed of three arrays and 
# these arrays have one map, here is the lexicon of the arrays and the key used in the maps :
    #     ProgVecNum = [
    #                      VecCoo                           VecState                                  VecTool              VecInstruct
    #     step1 -> [ [x, y, z, i, j, k][G, oX,oY,oZ, oI, oJ, oK, s, F, Funit, R, Runit, c, l][Id, Name, Mode, D, Cr, H, V, a, b, Th][M, comment, print] ]
    #     step2 -> [ [x, y, z, i, j, k][G, oX,oY,oZ, oI, oJ, oK, s, F, Funit, R, Runit, c, l][Id, Name, Mode, D, Cr, H, V, a, b, Th][M, comment, print] ]
    #     ...
    #     stepN -> [ [x, y, z, i, j, k][G, oX,oY,oZ, oI, oJ, oK, s, F, Funit, R, Runit, c, l][Id, Name, Mode, D, Cr, H, V, a, b, Th][M, comment, print] ]
    # The charecter in the arrays are the keys of the map, here the lexicon for each keys :\r\n
    #     - x = coordinate x
    #     - y = coordinate y
    #     - z = coordinate z
    #     - i = orientation i on x axis and z axis
    #     - j = orientation j on y axis and z axis
    #     - k = orientation k on x axis and y axis
    #     - G = The G instruction number (machine instruction), if you don't want to print a G instruction for a step, set it to None.
    #     - oX = coordinate origin x
    #     - oY = coordinate origin y
    #     - oZ = coordinate origin z
    #     - oI = orientation origin i on origin x axis and origin z axis
    #     - oJ = orientation origin j on origin y axis and origin z axis
    #     - oK = orientation origin k on origin x axis and origin y axis
    #     - s = clockwork or counterclockwork milling
    #     - F = feedrate
    #     - Funit = feedrate unit
    #     - R = rotation speed
    #     - Runit = rotation speed unit
    #     - c = dynamic correction
    #     - l = lubrication
    #     - Id = tool id
    #     - Name = tool name
    #     - Mode = tool mode
    #     - D = diameter of the tool
    #     - Cr = corner radius of the tool
    #     - H = horyzontal distance between radius center point and tool axis
    #     - V = vertical distance between radius center point and cutter tip
    #     - a = angle of cutter tip
    #     - b = flank angle (beta angle)
    #     - Th = tool height
    #     - M = The M instruction number ( machine insruction), if you don't want to print a M instruction for a step, set it to None.
    #     - comment = The string for a comment that will be printed in the G-code, set it to None if you don't want a comment.
    #     - print = The string for a message that will be printed on the terminal of the machine, set it to None you don't want a message.

VEC_COO_INDICE=0
'''Indice for the array that contain the coordinate.'''
VEC_STATE_INDICE=1
'''Indice for the array that contain the state of the machine.'''
VEC_TOOL_INDICE=2
'''Indice for the array that contain the tool information.'''
VEC_INSTRUCT_INDICE=3
'''Indice for the array that contain the instruction that the machine must execute.'''

# VecCoo
X_COO_KEY='x'
'''Coordinate x'''
Y_COO_KEY='y'
'''Coordinate y'''
Z_COO_KEY='z'
'''Coordinate z'''
I_OR_KEY='i'
'''Orientation i on x axis and z axis'''
J_OR_KEY='j'
'''Orientation j on y axis and z axis'''
K_OR_KEY='k'
'''Orientation k on x axis and y axis'''

# VecState
G_INSTRUCT='G'
'''The G instruction number (machine instruction), if you don't want to print a G instruction for a step, set it to None.'''
X_O_COO_KEY='oX'
'''Coordinate origin x'''
Y_O_COO_KEY='oY'
'''Coordinate origin y'''
Z_O_COO_KEY='oZ'
'''Coordinate origin z'''
I_O_COO_KEY='oI'
'''Orientation origin i on origin x axis and origin z axis'''
J_O_COO_KEY='oJ'
'''Orientation origin j on origin y axis and origin z axis'''
K_O_COO_KEY='oK'
'''Orientation origin k on origin x axis and origin y axis'''
MILLING_DIRECTION='s'
'''Clockwise or counterclockwise or disabled milling'''
FEEDRATE='F'
'''Feedrate'''
FEED_UNIT='Funit'
'''FEED_UNIT = {
    "MMPM":      0,
    "MMPR":      1,
    "IPM":       2,
    "IPR":       3,
    "PERMIN":    4,
    "PERREV":    5
}
movement speed unit with :
* MMPM : millimeters per minute
* MMPR : millimeters per revolution
* IPM : inches per minute
* IPR : inches per revolution
* PERMIN : per minute
* PERREV : per revolution
'''
ROTA_SPEED='R'
'''Rotation speed'''
R_UNIT='Runit'
'''Rotation speed unit'''
DYNAMIC_CORRECTION='c'
'''Dynamic correction'''
LUB='l'
'''Lubrication'''

#VecTool
ID_TOOL='Id'
'''Id : tool id'''
NAME_TOOL='Name'
'''Name : tool name'''
MODE_TOOL='Mode'
'''Mode : tool mode'''
DIAMETER_TOOL='D'
'''D : diameter of the tool'''
CORNER_RADIUS='Cr'
'''Cr : corner radius of the tool'''
HORYZONTAL_DIST='H'
'''H : horyzontal distance between radius center point and tool axis'''
VERTICAL_DIST='V'
'''V : vertical distance between radius center point and cutter tip'''
ANGLE_CUTTER='a'
'''a : angle of cutter tip'''
BETA_ANGLE='b'
'''b : flank angle (beta angle)'''
TOOL_HEIGHT='Th'
'''Th : tool height'''

# VecInstruct
M_INSTRUCT='M'
'''The M instruction number ( machine insruction), if you don't want to print a M instruction for a step, set it to None'''
COMMENT_TXT='comment'
'''The string for a comment that will be printed in the G-code, set it to None if you don't want a comment.'''
MSG_TXT='print'
'''The string for a message that will be printed on the terminal of the machine, set it to None you don't want a message'''