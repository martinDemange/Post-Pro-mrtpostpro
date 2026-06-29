# for importing other packages ################################################
# source : https://stackoverflow.com/questions/54598292/modulenotfounderror-when-trying-to-import-module-from-imported-package
import sys
import os
from pathlib import Path
myDir = os.getcwd()
sys.path.append(os.getcwd())
sys.path.append(str(Path(myDir).parent.absolute()))
###############################################################################
from core.progVecNum import ProgVecNum as progVec
from core.translator import translator_APT_Prog as transAPT
from core.translator import translator_Prog_Gcode as transGcode

# APT to proVecNum to G-code, write .npy and .MPF file. 
def APT_to_Prog_to_Gcode(aptfileName, progVecFileName, GcodeFileName) -> None:
    '''
    Translate an .aptsource file in a progVecNum, write a .npy file for the progVecNum, translate the progVecNum to G-code and write the output in a .MPF file.
    Args:
    aptFileName (string): The path of the .aptsource file.
    progVecFileName (string): The name of the .npy file that will contain the progVecNum.
    GcodeFileName (string): The name of the .MPF file that will contain the G-code.
    Returns:
    (None) Write a .MPF file that contains the G-code. 
    '''
    # APT -> progVecNum
    APT_translator = transAPT.translator_APT_Prog(aptfileName)
    progVecNum = APT_translator.translate()
    # Write progVecNum in .npy
    progVec.write_npy(progVecNum, progVecFileName)
    # ProgVec -> Gcode & write .MPF file.
    Gcode_translator = transGcode.tranlator_Prog_Gcode()
    gcode = Gcode_translator.translate(progVecNum)
    Gcode_translator.writeMPF(gcode, GcodeFileName)

# APT to G code without the creation of progVecFile, write a MPF file
def APT_to_G_code(aptfileName, GcodeFileName) -> None:
    '''
    Translate an .aptsource file in progVecNum, translate directly to G-code and write the output in a .MPF file.
    Args:
    aptFileName (string): The path of the .aptsource file
    GcodeFileName (string): The name of the .MPF file that will contain the G-code.
    Returns:
    (None) Write a .MPF file that contains the G-code.   
    '''
    # APT -> progVecNum
    APT_translator = transAPT.translator_APT_Prog(aptfileName)
    progVecNum = APT_translator.translate()
    # ProgVec -> Gcode & write .MPF file.
    Gcode_translator = transGcode.tranlator_Prog_Gcode()
    gcode = Gcode_translator.translate(progVecNum)
    Gcode_translator.writeMPF(gcode, GcodeFileName)

# Apt to progVec but write a .npy file
def APT_to_ProgVec(aptFileName, progVecFileName) -> None:
    '''
    Translate a .aptsource file in a ProgVecNum and write the output in a .npy file.
    Args:
    aptFileName (string): The path of the .aptsource file
    progVecFileName (string): The name of the .npy file that will contain the progVecNum.
    Returns:
    (None): Write a .npy file that contains a progVecNum built from the given .aptsource file. 
    '''
    print(f"Translation of .aptsource file to .npy file...")
    APT_translator = transAPT.translator_APT_Prog(aptFileName)
    APT_translator.writeNPY(APT_translator.translate(), progVecFileName)

# ProgVec to G code but write a .MPF file
def ProgVec_to_G_code(progVecFileName, GcodeFileName) -> None:
    '''
    Translate the given progVecNum in G-code and write the output in a .MPF file.
    Args:
    progVecFileName (string): The name (and path) of the progVecNum .npy file that will be read.
    GcodeFileName (string): The name of the .MPF file that will contain the G-code.
    Returns:
    (None) Write a .MPF file that contains the G-code.
    '''
    print(f"Translation of .npy file to .MPF file...")
    Gcode_translator = transGcode.tranlator_Prog_Gcode()
    Gcode = Gcode_translator.translate(progVec.read_npy(progVecFileName))
    Gcode_translator.writeMPF(Gcode, GcodeFileName)

# ProgVec to txt file
def ProgVec_to_txt(progVecFileName) -> None:
    '''
    Write a .txt file that contains the given progVecNum. NOTE : The name of the .txt file is based on the name of the given .npy file.
    Args:
    progVecFileName (string): The name (and path) of the progVecNum .npy file that will be read.
    Returns:
    (None) Write a .txt file that contains the given progVecNum.
    '''
    filePath = Path(progVecFileName.replace('.npy','.txt'))
    print(f"Translation of a .npy named {progVecFileName} file to a .txt file named {filePath}...")
    txt = str(progVec.read_npy(progVecFileName))
    with open(filePath, 'w') as file:
        file.write(txt)
        print(f"End of writting file {filePath}")
        file.close
    

