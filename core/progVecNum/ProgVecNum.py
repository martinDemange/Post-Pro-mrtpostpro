from lark import Lark
import numpy as np
# for importing other packages ################################################
import sys
import os
from pathlib import Path
myDir = os.getcwd()
sys.path.append(os.getcwd())
sys.path.append(str(Path(myDir).parent.absolute()))
###############################################################################
from core.constant import progVecNum_constant as c

def write_npy(data, filename) :
    '''
    Write an array, a matrix or a map in a file. The file will be created if it 
    doesn't exist and if it exists, it will be overwritten.
    Args:
    data (array): The array (it can also be a matrix or a map) that will be written in the file. Data should follow the progVecNum architecture.
    filename (string): The name of the file where the array will be written. The filename must end with the .npy extension. 
    Returns:
    (void)
    '''
    filePath = Path(filename)
    matrix = np.empty(len(data), dtype=object)
    for i, row in enumerate(data):
        matrix[i] = row

    if(not is_npy_file(str(filePath))): 
        # lil bit of black magik
        filePath = Path(filename + '.npy')    
    np.save(filePath, matrix)  

def read_npy(filename):
    '''
    Return the content of the specified .npy file.
    Args:
    filename (string): The name of the file. The filename must end with the .npy extension. If the filename doesn't end with .npy it will be added automatically to the filename arguments.
    Returns:
    result (array | tuple | map): Data stored in the file.
    '''
    filePath = Path(filename)
    result = np.load(filePath, allow_pickle=True)
    return result

def is_npy_file(filename):
    ''' 
    Check if the given file has the extension .npy.
    Args :
    filename (string): The name of the file.
    Returns:
    (bool): True if the file has the .npy extension, false otherwise.
    '''
    
    if (filename.lower().endswith('.npy')):
        return True
    else:
        return False

class ProgVecNum():
    '''
    Class that represent the ProgVecNum data type, these type are stored in a .npy file.\n
    A ProgVecNum is a matrix of matrixes, where each matrixes contain one map, the map contain the value for one state of the machine.\n
    Here the architecture of one progVecNum :\n
        ProgVecNum = [
                          VecCoo                           VecState                                  VecTool              VecInstruct
         step1 -> [ [x, y, z, i, j, k][G, oX,oY,oZ, oI, oJ, oK, s, F, Funit, R, Runit, c, l][Id, Name, Mode, D, Cr, H, V, a, b, Th][M, comment, print] ]
         step2 -> [ [x, y, z, i, j, k][G, oX,oY,oZ, oI, oJ, oK, s, F, Funit, R, Runit, c, l][Id, Name, Mode, D, Cr, H, V, a, b, Th][M, comment, print] ]
         ...
         stepN -> [ [x, y, z, i, j, k][G, oX,oY,oZ, oI, oJ, oK, s, F, Funit, R, Runit, c, l][Id, Name, Mode, D, Cr, H, V, a, b, Th][M, comment, print] ]
    The charecter in the arrays are the keys of the map, here the lexicon for each keys :\r\n
         - x = coordinate x
         - y = coordinate y
         - z = coordinate z
         - i = orientation i on x axis and z axis
         - j = orientation j on y axis and z axis
         - k = orientation k on x axis and y axis
         - G = The G instruction number (machine instruction), if you don't want to print a G instruction for a step, set it to None.
         - oX = coordinate origin x
         - oY = coordinate origin y
         - oZ = coordinate origin z
         - oI = orientation origin i on origin x axis and origin z axis
         - oJ = orientation origin j on origin y axis and origin z axis
         - oK = orientation origin k on origin x axis and origin y axis
         - s = clockwork or counterclockwork milling
         - F = feedrate
         - Funit = feedrate unit
         - R = rotation speed
         - Runit = rotation speed unit
         - c = dynamic correction
         - l = lubrication
         - Id = tool id
         - Name = tool name
         - Mode = tool mode
         - D = diameter of the tool
         - Cr = corner radius of the tool
         - H = horyzontal distance between radius center point and tool axis
         - V = vertical distance between radius center point and cutter tip
         - a = angle of cutter tip
         - b = flank angle (beta angle)
         - Th = tool height
         - M = The M instruction number ( machine insruction), if you don't want to print a M instruction for a step, set it to None.
         - comment = The string for a comment that will be printed in the G-code, set it to None if you don't want a comment.
         - print = The string for a message that will be printed on the terminal of the machine, set it to None you don't want a message.
    Args:
    data (array): The progVecNum data is in the form of a matrix of matrices.
    filename (string): The name of the file where the progVecNum will be stored.
    '''

    def __init__(self, data):
        '''
        Init the class by storing the given progVecNum in the class attribute self.progVecNum.
        Args:
        data (list): A matrix of matrices that must follow the progVecNum architecture.
        Returns:
        (void)
        '''
        # if(not self.is_npy_file(filename)):
        #     filename = filename + '.npy'
        #     print("New value for filename : ", filename)
        # self.write_npy(data, filename)
        # self.filePath = filename
        self.progVecNum = data
        '''Store the data of the progVecNum.'''

    def getProgVecNum(self):
        '''
        Return the class attribute self.progVecNum, this attribute contains the data of the progVecNum data type.
        '''
        return self.progVecNum

    def getElem(self, step, vector, key):
        '''
        Return a value stored in the ProgVecNum data.
        ATTENTION : it is recommended to use the constant stored in progVecNum_constant.py for the vector and key arguments in order to make navigation more easy since the constant gives better information in their name and documentation of what you will get.
        Args: 
        step (integer): The indice of the matrix that contain the vectors, since progVecNum is a matrix of matrixes, the first step is located at indice 0.
        vector (integer): The indice of the vector that contain a map.
        key (string): The key for the selected map.
        Returns:
        (string | integer): One value that is stored in the ProgVecNum data.
        '''
        result = self.progVecNum[step][vector][0].get(key)
        return result

    def getAllVecCoo(self):
        #NOTE : transform the list vecCoo in a numpy array.
        '''
        Return all the VecCoo (the vector where coordinates are stored) accros all the steps of the progVecNum.

        Returns:
        (array | None): A suit of map. None if nothing is found.
        '''
        result = []
        for step in self.progVecNum :
            result.append(step[c.VEC_COO_INDICE])

        if(result is None):
            print("ERROR : The vectors for the coordiantes is not found")
            return
        else :
            return result

    def getVecCoo(self, step):
        '''
        Get the VecCoo of the given step.
        Args:
        step (array): The step where we want the vecCoo.
        Returns:
        (array) The VecCoo.
        '''
        return step[c.VEC_COO_INDICE][0]
    
    def getDictToNumpyArray(self, dict):
        '''
        Put the value of the given dict (for exemple VecCoo) in a ndarray object (use numpy).
        Args:
        vecCoo (dict): The dict.
        Returns:
        (ndarray) A new ndarray object.
        '''
        result = np.array([])
        
        for key, value in dict.items():
            result = np.append(result, value)
        return(result)

    def setProgVecNum(self, data):
        '''
        Save the given data in the progVecNum class attribute, the old data will be overwritten by the new one.
        NOTE : This new data is not saved in a .npy file, use the method write_npy() to save the progVecNum in a file.
        Args:
        data (list): The new data for the progVecNum.
        Returns:
        (void) Set a new value to the class attribute progVecNum.
        '''
        self.progVecNum = data