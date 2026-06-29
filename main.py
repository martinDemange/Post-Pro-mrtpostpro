"""
Projet : MRTPostPro
Auteur : Jean Mailhé, Martin Demange, Esteban Torro
Version : 1.0.0
Date   : Juillet 2026

Description :
Ce script est le point d'entrée principal du projet MRTPostPro.
"""
# Used for testing performance
import time
start_time = time.time()

import sys
from controller import controller as ctr

with open("HELP_DOC.txt", encoding="utf-8") as file:
    HELP_DOC = file.read()

def main():
    '''
    Entry Point for the Python script. This scrip is meant to translate a given .aptsource file in G-code and use a intermidiate step in wich data from the .aptsource is stored in a ProgVecNum (see core.progVecNum.ProgVecNum.py for more information).\n
    COMMAND LINE ARGUMENT:\n
        --APT-Prog-Gcode : \n
            DESCRIPTION : Translate an .aptsource file in a progVecNum, write a .npy file for the progVecNum, translate the progVecNum to G-code and write the output in a .MPF file.
            TEMPLATE :
                main.py --APT-Prog-Gcode [file_name_aptsource] [file_name_progvecnum] [file_name_gcode]
            EXAMPLE :
                main.py --APT-Prog-Gcode tests/aptsources/USINAGE1.aptsource TEST_USINAGE1.npy TEST_USINAGE1.MPF

        --APT-Gcode :\n
            DESCRIPTION : Translate an .aptsource file in progVecNum, translate directly to G-code and write the output in a .MPF file.
            TEMPLATE : 
                main.py --APT-Gcode [file_name_aptsource] [file_name_gcode]
            EXAMPLE : 
                main.py --APT-to-Gcode tests/aptsources/USINAGE1.aptsource TEST_USINAGE1.mpf

        --APT-Prog :
            DESCRIPTION : Translate a .aptsource file in a ProgVecNum and write the output in a .npy file.
            TEMPLATE : 
                main.py --APT-Prog [file_name_aptsource] [file_name_progvecnum]
            EXAMPLE : 
                main.py --APT-Prog tests/aptsources/USINAGE1.aptsource TEST_USINAGE1.npy

        --Prog-txt :
            DESCRIPTION : Write a .txt file that contains the given progVecNum. NOTE : The name of the .txt file is based on the name of the given .npy file (eg: prog.npy -> prog.txt).
            TEMPLATE : 
                main.py --Prog-txt [file_name_progvecnum]
            EXAMPLE : 
                main.py --Prog-txt TEST_USINAGE1.npy

        --Prog-Gcode :
            DESCRIPTION : Translate the given progVecNum in G-code and write the output in a .MPF file.
            TEMPLATE :
                main.py --Prog-Gcode [file_name_progvecnum] [file_name_gcode]
            EXAMPLE : 
                main.py --Prog-Gcode TEST_USINAGE1.npy TEST_USINAGE1.MPF

        -h | --help :
            DESCRIPTION : Print the help notice.
            TEMPLATE : 
                main.py -h | --help
            EXAMPLE : 
                main.py -h | --help
    Returns:
    (None) Write a file, the content of the file depend of given the argument line option.
    '''
    # C'est ici que l'aventure commence
    print("MRTPostPro - Initialisation...")

    if(sys.argv.__len__() > 1):
        match sys.argv[1]:
            case '--APT-Prog-Gcode':
                # arg : --APT-Prog-Gcode tests/aptsources/USINAGE1.aptsource TEST_USINAGE1.npy TEST_USINAGE1.mpf
                ctr.APT_to_Prog_to_Gcode(sys.argv[2], sys.argv[3], sys.argv[4])
            case '--APT-Gcode':
                # arg : --APT-to-Gcode tests/aptsources/USINAGE1.aptsource TEST_USINAGE1.mpf
                ctr.APT_to_G_code(sys.argv[2],sys.argv[3])
            case '--APT-Prog':
                # arg : --APT-Prog tests/aptsources/USINAGE1.aptsource TEST_USINAGE1.pdf
                ctr.APT_to_ProgVec(sys.argv[2], sys.argv[3])
            case '--Prog-txt':
                # arg : --Prog-txt tests/result/USINAGE1.npy
                ctr.ProgVec_to_txt(sys.argv[2])
            case '--Prog-Gcode':
                # arg : --Prog-Gcode tests/result/USINAGE1.npy TEST_USINAGE1.mpf
                ctr.ProgVec_to_G_code(sys.argv[2], sys.argv[3])
            case '-h' | '--help':
                printHelp()
            case _ :
                print("ERROR : Option not found!")
    else:
        printHelp()


def printHelp():
    '''Print the Help notice.'''
    print(HELP_DOC)

if __name__ == "__main__":
    main()
    # Used for testing performance
    print("\n", "Execution time : ", "--- %s seconds ---" % (time.time() - start_time))