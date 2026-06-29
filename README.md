# **MRTPOSTPRO**

## PRESENTATION

This python project is a post-processor; a post-processor (abbreviated as post-pro) is a program that transforms the output of the CAD software into a comprehensible language by the machine that will fabricate the demanded product (processes called machining).
This software takes .aptsource files from the CATIA CAD software and transforms them into .MPF files that contain the G-code associated with the content of the given .aptsource.

>**NOTE** : This is a copy, the original project is in a private repository. I got the permission to put it on my GitHub in order to showcase my work (development of the ProgVecNum and his translation in G-code).

### ProgVecNum
#### Presentation
This post-pro also has an intermediate step, the ProgVecNum; this step is an intermediate data format stored in a .npy file. This new custom format is a suite of vector (called "step") that contains dictionaries, each dictionary contains information about the state of the machine.

The reason dictionaries are chosen is that they allow modifying the architecture of the ProgVecNum without having to make significant changes in the code of the post-pro.
There are at the moment only 4 types of dictionaries, these types are used to indicate the type of information that is stored in. Here are the four types:
- **VecCoo** : Dictionaries that contain the coordinates of the machine.
- **VecState** : Dictionaries that contain information related to the global state of the machine (e.g. unit used for distance, the G-code instruction related to the movement that the machine must do).
- **VecTool** : Dictionaries that contain information related to tools used by the machine (e.g. diameter of the tool).
- **VecInstruct** : Dictionaries that contain information related to the instruction that the machine must complete (e.g. the G-code instruction that can be completed instantly by the machine like activating the cooling).

#### Architecture of the ProgVecNum.
Here the architecture of ProgVecNum :

```
    ProgVecNum = [
        step1 -> [
        {x, y, z, i, j, k}                                      # VecCoo
        {G, oX,oY,oZ, oI, oJ, oK, s, F, Funit, R, Runit, c, l}  # VecState
        {Id, Name, Mode, D, Cr, H, V, a, b, Th}                 # VecTool
        {M, comment, print}                                     # VecInstruct
        ]
        step2 -> [
        {x, y, z, i, j, k}                                      # VecCoo
        {G, oX,oY,oZ, oI, oJ, oK, s, F, Funit, R, Runit, c, l}  # VecState
        {Id, Name, Mode, D, Cr, H, V, a, b, Th}                 # VecTool
        {M, comment, print}                                     # VecInstruct
        ]
        ...
        stepN -> [
        {x, y, z, i, j, k}                                      # VecCoo
        {G, oX,oY,oZ, oI, oJ, oK, s, F, Funit, R, Runit, c, l}  # VecState
        {Id, Name, Mode, D, Cr, H, V, a, b, Th}                 # VecTool
        {M, comment, print}                                     # VecInstruct
        ]
    ]
```
The characters in the dictionaries are the keys of the map, here is the lexicon for each key :
```
    - x = coordinate x
    - y = coordinate y
    - z = coordinate z
    - i = orientation i on x axis and z axis
    - j = orientation j on y axis and z axis
    - k = orientation k on x axis and y axis
    - G = The G instruction number (machine instruction). The reason that it is in VecState is that the G instruction is used in G-code to indicate that the instruction is related to the movement of the tool that the machine uses, this movement is generally not instantaneous and so it is stored in the dictionary for the global state of the machine since it says that the machine is doing this instruction at this moment.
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
```

### Architecture of the project
```
mrtpostpro
├── controller    # Controller
│   └── controller.py
├── core    # Business logic
│   ├── constant    # Directory for the constant files
│   │   ├── APT_constant.py                 # Constants used in the reading of the .aptsource file 
│   │   ├── progVecNum_constant.py          # Constants used for reading a ProgVecNum
│   │   └── translator_Gcode_constant.py    # Constants used in the translation of ProgVecNum in G-code
│   ├── progVecNum    # Directory for the class ProgVecNum
│   │   └── ProgVecNum.py
│   └── translator    # Directory for the translators
│       ├── apt_parser.py               # Used to parse the .aptsource, used in the translation of the .aptsource in ProgVecNum
│       ├── translator_APT_Prog.py      # Translate .aptsource in a ProgVecNum format
│       └── translator_Prog_Gcode.py    # Translate ProgVecNum in G-code
|
├── HELP_DOC.txt    # Text for the "--help" command line argument
└── main.py         # Entry point for project, manage the command line argument
```

## USE  
### Help
To get the help message and know the possible command line arguments, do:
```bash
python main.py
# or
python main.py --help
# or
python main.py -h
```

### Command line argument

```
--APT-Prog-Gcode : 
    DESCRIPTION : Translate an .aptsource file in a progVecNum, write a .npy file for the progVecNum, translate the progVecNum to G-code and write the output in a .MPF file.
    TEMPLATE :
        main.py --APT-Prog-Gcode [file_name_aptsource] [file_name_progvecnum] [file_name_gcode]
    EXAMPLE :
        main.py --APT-Prog-Gcode tests/aptsources/USINAGE1.aptsource TEST_USINAGE1.npy TEST_USINAGE1.MPF
```
```
--APT-Gcode :
    DESCRIPTION : Translate an .aptsource file in progVecNum, translate directly to G-code and write the output in a .MPF file.
    TEMPLATE : 
        main.py --APT-Gcode [file_name_aptsource] [file_name_gcode]
    EXAMPLE : 
        main.py --APT-to-Gcode tests/aptsources/USINAGE1.aptsource TEST_USINAGE1.mpf
```
```
--APT-Prog :
    DESCRIPTION : Translate a .aptsource file in a ProgVecNum and write the output in a .npy file.
    TEMPLATE : 
        main.py --APT-Prog [file_name_aptsource] [file_name_progvecnum]
    EXAMPLE : 
        main.py --APT-Prog tests/aptsources/USINAGE1.aptsource TEST_USINAGE1.npy
```
```
--Prog-txt :
    DESCRIPTION : Write a .txt file that contains the given progVecNum. NOTE : The name of the .txt file is based on the name of the given .npy file (eg: prog.npy -> prog.txt).
    TEMPLATE : 
        main.py --Prog-txt [file_name_progvecnum]
    EXAMPLE : 
        main.py --Prog-txt TEST_USINAGE1.npy
```
```
--Prog-Gcode :
    DESCRIPTION : Translate the given progVecNum in G-code and write the output in a .MPF file.
    TEMPLATE :
        main.py --Prog-Gcode [file_name_progvecnum] [file_name_gcode]
    EXAMPLE : 
        main.py --Prog-Gcode TEST_USINAGE1.npy TEST_USINAGE1.MPF
```
```
-h | --help :
    DESCRIPTION : Print the help notice.
    TEMPLATE : 
        main.py -h | --help
    EXAMPLE : 
        main.py -h | --help
```

## CREDIT
I want to thank Esteban Torro for working on the parser and the translation of the .aptsource to ProgVecNum format. I also want to thank Jean Mailhe for leading this project and allowing me to work on this project as an intern.