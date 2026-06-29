import numpy as np
# import time
# for importing other packages ################################################
# source : https://stackoverflow.com/questions/54598292/modulenotfounderror-when-trying-to-import-module-from-imported-package
import sys
import os
from pathlib import Path
myDir = os.getcwd()
sys.path.append(os.getcwd())
sys.path.append(str(Path(myDir).parent.absolute()))
###############################################################################
from core.constant import progVecNum_constant as cons
from core.constant import translator_Gcode_constant as consG
from core.constant import APT_constant as consA
from core.progVecNum import ProgVecNum as prog

class tranlator_Prog_Gcode():
    '''
    Class used to translate ProgVecNum to a G-code format. 
    To do the translation use the function translate(), if you want to write the G-code in a .MPF file call the function writeMPF().
    '''

    # BIG TODO:
    # add support for :
    #   G642

    def translate(self, progVec) -> str:
        '''
        Translate the given ProgVecNum in G-code.\n
        Supported instructions:\n
            \tid    -> handler of the instruction (function or if not name of the instruction variable)   
            \tG00   -> self.writeG0()
            \tG01   -> self.writeG1()
            \tG02   -> self.writeG2()
            \tG03   -> self.writeG3()
            \tG17   -> In the match case and use consG.SET_XY_PLANE
            \tG18   -> In the match case and use consG.SET_ZX_PLANE
            \tG19   -> In the match case and use consG.SET_YZ_PLANE
            \tG20   -> self.setRotationUnit(), self.setFeedUnit() and use consG.SET_UNIT_INCH
            \tG21   -> self.setRotationUnit(), self.setFeedUnit() and use consG.SET_UNIT_MILLIMETERS
            \tG40   -> self.setDynamicCorrect() and use consG.OFF_DYN_CORR
            \tG41   -> self.setDynamicCorrect()
            \tG42   -> self.setDynamicCorrect()
            \tG53   -> self.writeG53()
            \tG54   -> In the match case and use consG.SET_MACHINE_WORKSPACE_1
            \tG80   -> In the match case and use consG.RESET_MODAL_CMD
            \tG90   -> By default, use consG.ABS_POSITIONING_ON
            \tG94   -> self.setFeedUnit() and use consG.SET_F_UNIT_MIN
            \tG95   -> self.setFeedUnit() and use consG.SET_F_UNIT_REV
            \tG96   -> self.setRotationSpeed() and use consG.SET_ROTA_UNIT_PER_MIN
            \tG97   -> self.setRotationSpeed() and use consG.SET_ROTA_UNIT_RPM

            \tM03   -> self.setMillingDirec() and use consG.SET_CLOCKWISE
            \tM04   -> self.setMillingDirec() and use consG.SET_CONTERCLOCKWISE
            \tM05   -> self.setMillingDirec() and use consG.SPINDLE_OFF
            \tM06   -> self.setTool()
            \tM07   -> self.setLub() and use consG.COOLANT_ON_MIST
            \tM08   -> self.setLub() and use consG.COOLANT_ON
            \tM09   -> self.setLub() and use consG.COOLANT_OFF
            \tM30   -> By default, use consG.END_PROGRAM

            \tF     -> self.setFeedRate()
            \tS     -> self.setRotationSpeed()
            \tT     -> self.setTool() and use cons.NAME_TOOL
            \tD     -> self.setTool(), setDynamicCorrect() and use cons.DIAMETER_TOOL

            \tMSG() -> self.writeMSG()
        Args:
        progVec (list): The progVecNum.
        Returns:
        (string) : The G-code.
        '''
        # Write the progVecNum in a class attribute
        self.data = progVec
        '''The ProgVecNum that will be translated in G-code.'''

        # Write the first line of the program
        gcode_lines = []
        gcode_lines.append(consG.ABS_POSITIONING_ON)
        gcode_lines.append("")

        # Create a blank step that will be used for comparing the first step of progVec.
        self.anteriorStep = self.setBlanckStep(progVec[0], None) 
        ''' Store the precedent step, it will be used for checking if some value have changed. '''

        for step in progVec:
            self.studiedStep = step
            ''' Store the step that is being processed in G-code. '''
            
            coo         = step[cons.VEC_COO_INDICE][0] # VecCoo   : x, y, z, i, j, k
            state       = step[cons.VEC_STATE_INDICE][0] # VecState : oX, oY, oZ, ..., F, R, s, c, l
            tool        = step[cons.VEC_TOOL_INDICE][0]
            instruct    = step[cons.VEC_INSTRUCT_INDICE][0]

            instructG = state[cons.G_INSTRUCT]
            # if instruct is not none it will transtype to int type.
            if (instructG is not None):
                #instructG = int(instructG)
                instructG = int(instructG)
            
            instructM = instruct[cons.M_INSTRUCT]
            if (instructM is not None):
                instructG = int(instructM)  

            x, y, z = coo[cons.X_COO_KEY], coo[cons.Y_COO_KEY], coo[cons.Z_COO_KEY]
            i, j, k = coo[cons.I_OR_KEY], coo[cons.J_OR_KEY], coo[cons.K_OR_KEY]
            F       = state[cons.FEEDRATE]
            R       = state[cons.ROTA_SPEED]
            rUnit   = state[cons.R_UNIT]
            s       = state[cons.MILLING_DIRECTION]
            c       = state.get(cons.DYNAMIC_CORRECTION)
            l       = state.get(cons.LUB)

            # --- MSG print ---
            if (instruct[cons.MSG_TXT]):
                self.writeMSG(gcode_lines, instruct[cons.MSG_TXT])
            
            # --- comment ----
            if (instruct[cons.COMMENT_TXT]):
                gcode_lines.append(f"; {instruct[cons.COMMENT_TXT]}")

            # --- FeedRate, FeedRate unit ----
            if (self.anteriorStep and not state[cons.FEED_UNIT] == self.anteriorStep[cons.VEC_STATE_INDICE][0].get(cons.FEED_UNIT)):
                #The instruction to change the unit of the feed rare are G94 and G95
                self.setFeedUnit(gcode_lines, int(state[cons.FEED_UNIT]))
            if (self.anteriorStep and not F == self.anteriorStep[cons.VEC_STATE_INDICE][0].get(cons.FEEDRATE)):
                self.setFeedRate(gcode_lines, F)

            # --- Spindle, rotation speed, direction ---
            if(not rUnit == self.anteriorStep[cons.VEC_STATE_INDICE][0].get(cons.R_UNIT)):
                self.setRotationUnit(gcode_lines, rUnit, R)
            if (not s == self.anteriorStep[cons.VEC_STATE_INDICE][0].get(cons.MILLING_DIRECTION)):
                self.setMillingDirec(gcode_lines, s)
            if (not R == self.anteriorStep[cons.VEC_STATE_INDICE][0].get(cons.ROTA_SPEED)):
                self.setRotationSpeed(gcode_lines, R)
            
            # --- Lubrication ---
            if (not l == self.anteriorStep[cons.VEC_STATE_INDICE][0].get(cons.LUB)):
                self.setLub(gcode_lines, l)

            # --- Dynamic correction offset ---
            if (not c == self.anteriorStep[cons.VEC_STATE_INDICE][0].get(cons.DYNAMIC_CORRECTION)):
                self.setDynamicCorrect(gcode_lines, c, tool[cons.DIAMETER_TOOL])

            match (instructM):
                case 6:
                    self.setTool(gcode_lines, tool[cons.NAME_TOOL], tool[cons.DIAMETER_TOOL])
            
            # --- G instruction handler ---        
            match (instructG):
                case 0:
                    # check if the preceding Ginstruct is 53 if it's true print the instruct G53 with G0.
                    if (self.anteriorStep[cons.VEC_STATE_INDICE][0][cons.G_INSTRUCT] == 53):
                        self.writeG53(gcode_lines, 0, x, y, z)
                    else:
                        self.writeG0(gcode_lines,x,y,z)
                case 1:
                    # check if the preceding Ginstruct is 53 if it's true print the instruct G53 with G1.
                    if (self.anteriorStep[cons.VEC_STATE_INDICE][0][cons.G_INSTRUCT] == 53):
                        self.writeG53(gcode_lines, 1, x, y, z)
                    else:
                        self.writeG1(gcode_lines, x, y, z)
                case 2:
                    self.writeG2(gcode_lines, x, y, z, i, j)
                case 3:
                    self.writeG3(gcode_lines, x, y, z, i, j)
                case 17:
                    gcode_lines.append(consG.SET_XY_PLANE)
                case 18:
                    gcode_lines.append(consG.SET_ZX_PLANE)
                case 19:
                    gcode_lines.append(consG.SET_YZ_PLANE)
                case 20:
                    gcode_lines.append(consG.SET_UNIT_INCH)
                case 21:
                    gcode_lines.append(consG.SET_UNIT_MILLIMETERS)
                case 54:
                    gcode_lines.append(consG.SET_MACHINE_WORKSPACE_1)
                case 80:
                    gcode_lines.append(consG.RESET_MODAL_CMD)
                #case _:
                    #gcode_lines.append(f";Warning, given instruction (id {instruct}) is not handled by the tanslator!")

            self.anteriorStep = step

        # Write the end of the G-code program
        self.writeEndProgram(gcode_lines)

        self.writeNbLine(gcode_lines)

        return "\n".join(gcode_lines)
    
    def getStepIndex(self, data_map, step) -> int:
        '''
        Get the index of the first occurrence of the given step in the ProgVecNum data_map.
        Args:
        data_map (array): The data of the progVecNum.
        step (array): The step in the progVecNum.
        Returns:
        (integer): The index of the step in the given progVecNum.
        '''
        if (isinstance(data_map, np.ndarray)) :
            return list(data_map).index(step)
        else :
            return data_map.index(step)
    
    def setBlanckStep(self, step, blankValue) -> list:
        '''
        Create a step where the number of vector and the keys of the dictionary come from the given step, in the new step all the values of the dictionary are set to the given in blankValue.
        Args:
        step (array): The matrix of dictionaries to copy and set all values to the specified one. NOTE: intended to work with the architecture of the progVecNum and its step.
        blankValue (int|string): The value for all the elements in the dictionary of the multiple vector that are in a step. 
        Returns:
        (array): A array where every element is replaced with the value of blankValue.
        '''
        result = [
            # for each vector in step do :
            #   create a dict where all keys are taken from the key of the vector
            #   set the value to the one in blanKValue
            # Write all of this in result.
            [{ key: blankValue for key in vec[0].keys() }] for vec in step
        ]

        return result
    
    def writeG0(self, gcode_lines, x, y, z) -> None:
        '''
        Write a G0 instruction. This instruction is used for rapid positioning at the specified coordinate.\n
        Template : \n
        \tG0 X{x} Y{y} Z{z}
        Exemple: \n
        \tG0 X15 Y0 Z29.6
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        x, y, z (integer): The coordinate of the arrival point.

        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        cmd="G0"
        line = f"{cmd} X{x:.3f} Y{y:.3f} Z{z:.3f}"
        gcode_lines.append(line)
    
    def writeG1(self, gcode_lines, x, y, z) -> None:
        '''
        Write a G1 instruction. This instruction is used to cut in a right line.\n
        Template : \n
        \tG1 X{x} Y{y} Z{z} F{F}
        Exemple:\n
        \tG1 X15 Y0 Z29.6
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        x, y, z (integer): The coordinate of the arrival point.

        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        cmd = "G1"
        line = f"{cmd} X{x:.3f} Y{y:.3f} Z{z:.3f}"
        gcode_lines.append(line)

    def writeG2(self, gcode_lines, x, y, z, i, j) -> None:
        '''
        Write a G2 instruction. This instruction is used to move in a arc or cercle fashion and in the clockwise direction.\n
        Template :\n
        \tG2 X{x} Y{y} Z{z} I{i} j{j}
        Exemple: \n
        \tG2 X15 Y0 Z29.6 I4 J0
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        x, y, z (integer): The coordinate of the arrival point.
        i,j (integer): Offset for X and Y coordinates. This offset is used to determine the center of the arc / circle.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        cmd="G2"
        line=f"{cmd} X{x:.3f} Y{y:.3f} Z{z:.3f} I{i:.3f} J{j:.3f} "
        gcode_lines.append(line)

    def writeG3(self, gcode_lines, x, y, z, i, j) -> None:
        '''
        Write a G3 instruction. This instruction is used to move in a arc or cercle fashion and in the conter-clockwise direction.\n
        Template :\n
        \tG3 X{x} Y{y} Z{z} I{i} j{j}
        Exemple: \n
        \tG3 X15 Y0 Z29.6 I4 J0
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        x, y, z (integer): The coordinate of the arrival point.
        i,j (integer): Offset for X and Y coordinates. This offset is used to determine the center of the arc / circle.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        cmd="G3"
        line=f"{cmd} X{x:.3f} Y{y:.3f} Z{z:.3f} I{i:.3f} J{j:.3f} "
        gcode_lines.append(line)

    def writeG4(self, gcode_lines, time) -> None:
        '''
        Write the G4 instruction. This instruction is used to pause the program for a given time.\n
        Template:\n
        \tG4 P{time}
        Exemple:\n
        \tG4 P500
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        time (integer): The time in millisecond.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        cmd="G4"
        line=f"{cmd} P{time}"
        gcode_lines.append(line)

    def writeG53(self, gcode_lines, cmd, x, y, z):
        '''
        Write the G-code instruction of G53. G53 allows the tool to move in a native coordinate system. This instruction is not modal and would throw an error if it's not followed by G0 or G1.\n
        Template:\n
        \tG53 G{cmd} {x} {y} {z}
        Exemple:\n
        \tG53 G1 16 9 0
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        cmd (integer): The number of the instruction (only G0 and G1 are supported).
        x, y, z (integer): The coordinate of the arrival point.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        if(cmd == 0 or cmd == 1):
            line = f"G53 G{cmd} {x:.3f} {y:.3f} {z:.3f} {consG.SET_MACHINE_WORKSPACE_NATIVE_DESC}"
            gcode_lines.append(line)
        else :
            return
    
    def writeGInstruct(self, gcode_lines, instructInt) -> None:
        '''
        Write the given G instruction.\n
        Template:\n
        \tG{instructInt}
        Exemple:\n
        \tG17
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        instructInt (integer): The integer of the Gcode instruction.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.        
        '''
        line = f"G{instructInt}"
        gcode_lines.append(line)

    def setFeedRate(self, gcode_lines, F) -> None:
        '''
        Write a instruction for changing the Feedrate.\n
        Template:\n
        \tF{F}
        Exemple:\n
        \tF600
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        F (integer): The new value for the feedrate.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        gcode_lines.append(f"F{F}")

    def setFeedUnit(self, gcode_lines, feed_unit) -> None:
        '''
        Write the unit that the feedrate will use. The unit are determined by the argument feed_unit:\n
        \tMMPM : millimeters per minute     -> feed_unit : 0
        \tMMPR : millimeters per revolution -> feed_unit : 1
        \tIPM : inches per minute           -> feed_unit : 2
        \tIPR : inches per revolution       -> feed_unit : 3
        \tPERMIN : per minute               -> feed_unit : 4
        \tPERREV : per revolution           -> feed_unit : 5
        Exemple:\n
        \tG21    ; Set units to millimeters
        \tG94    ; set feedrate unit to unit/min
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        feed_unit (integer): A integer that will be used to determine the unit that will be used for the feedrate.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        # mm/min
        if (feed_unit == consA.FEED_UNIT.get("MMPM")):      
            gcode_lines.append(consG.SET_UNIT_MILLIMETERS)
            gcode_lines.append(consG.SET_F_UNIT_MIN)
        # mm/revolution
        elif (feed_unit == consA.FEED_UNIT.get("MMPR")):
            gcode_lines.append(consG.SET_UNIT_MILLIMETERS)
            gcode_lines.append(consG.SET_F_UNIT_REV)
        # inch/min
        elif (feed_unit == consA.FEED_UNIT.get("IPM")):
            gcode_lines.append(consG.SET_UNIT_INCH)
            gcode_lines.append(consG.SET_F_UNIT_MIN)
        # inch/revolution
        elif (feed_unit == consA.FEED_UNIT.get("IPR")):
            gcode_lines.append(consG.SET_UNIT_INCH)
            gcode_lines.append(consG.SET_F_UNIT_REV)
        # unit/min
        elif (feed_unit == consA.FEED_UNIT.get("PERMIN")):
            gcode_lines.append(consG.SET_F_UNIT_MIN)
        # unit/revolution
        elif (feed_unit == consA.FEED_UNIT.get("PERREV")):
            gcode_lines.append(consG.SET_F_UNIT_REV)
        else:
            return

    def setRotationSpeed(self, gcode_lines, R) -> None:
        '''
        Write the instruction to change the speed of the spindle.\n
        Template:\n
        \tS{R}
        Exemple: \n
        \tS800
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        R (integer): The value of the speed of the spindle / rotation.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        line = f"S{R}"
        gcode_lines.append(line)

    def setRotationUnit(self, gcode_lines, rUnit, R) -> None:
        '''
        Write the G-code instruction for changing the unit used for the rotation, when a unit is specified the speed must also be specified.
        Rotation speed unit :\n
        \tRPM : revolutions per minute      -> 0
        \tSFM : surface feet per minute     -> 1
        \tSMM : surface meters per minute   -> 2
        Exemple:\n
        \tG21        ; Set units to millimeters Used to set rotation speed to feet Per Minute.
        \tG96 S800    ; Set unit to Surface Meter Per Minute and the speed to 800
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        rUnit (integer): A integer that will be used to determine the unit that will be used for the spindle/rotation.
        R (integer): The speed of rotation.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        if (rUnit == consA.R_UNIT["RPM"]):
            cmd = consG.SET_ROTA_UNIT_RPM
            gcode_lines.append(f"G{cmd} S{R}    ; Set rotation unit to Rotation Per Minute and the speed to {R}.")
        elif(rUnit == consA.R_UNIT["SFM"]):
            cmd = consG.SET_ROTA_UNIT_PER_MIN
            gcode_lines.append(consG.SET_UNIT_INCH + " Used to set rotation speed to feet Per Minute.")
            gcode_lines.append(f"G{cmd} S{R}    ; Set rotation unit to Suface Feet Per Minute and the speed to {R}.")
            print()
        elif(rUnit == consA.R_UNIT["SMM"]):
            cmd = consG.SET_ROTA_UNIT_PER_MIN
            gcode_lines.append(consG.SET_UNIT_MILLIMETERS + " Used to set rotation speed to Surface Meter Per Minute.")
            gcode_lines.append(f"G{cmd} S{R}    ; Set unit to Surface Meter Per Minute and the speed to {R}")

    def setMillingDirec(self, gcode_lines,s) -> None:
        '''
        Write the instruction to change the milling direction.\n
        Exemple:\n
        \tM3    ; set milling direction to clockwise
        \tM4    ; set milling direction to conterclockwise
        \tM5    ; Spindle OFF
        Supported values for s :\n
        \tCLW : Clockwise               -> 0
        \tCCLW : Counterclockwise       -> 1
        \tOFF : Deactivate the spindle  -> 2
        Args:
        s (integer): Set the direction of rotation, clockwise or conterclockwise. If the value of s is equal to 0 set the direction to cockwise, 1 to conterclockwise or deactivate the spindle otherwise.
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        if (s == consA.DIRECTION["CLW"]):
            direction = consG.SET_CLOCKWISE
        elif (s == consA.DIRECTION["CCLW"]):
            direction = consG.SET_CONTERCLOCKWISE
        else:
            direction = consG.SPINDLE_OFF
        gcode_lines.append(direction)

    def setLub(self, gcode_lines, lubSetting) -> None:
        '''
        Write in gcode_lines a instruction for activating or deactivating the lubricant/coolant.
        For the value of lubSetting, there is only three values that are handled :\n
        \tOFF : lubrication is off              -> 0
        \tON : lubrication is on                -> 1
        \tMIST : lubrication is on mist mode    -> 2
        Exemple:\n
        \tM7         ; Coolant/lubrication/mist ON
        \tM8         ; Coolant/lubrication ON
        \tM9         ; Coolant OFF
        NOTE: If the given value is not handled, the default option is taken, which is: OFF the lubricant/cooling.
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        lubSetting (integer): A integer that represent if the lubricant is on, off or in "mist" mode.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        # case for the mist mode
        if (lubSetting == consA.LUBRIFICATION["MIST"]):
            gcode_lines.append(consG.COOLANT_ON_MIST)
        # case if lub/Coolant is on
        elif (lubSetting == consA.LUBRIFICATION["ON"]):
            gcode_lines.append(consG.COOLANT_ON)
        # case if the lub/coolant is off
        elif (lubSetting == consA.LUBRIFICATION["OFF"]):
            gcode_lines.append(consG.COOLANT_OFF)

    def setDynamicCorrect(self, gcode_lines, c, d) -> None:
        '''
        Write the instruction to activate or deactivate the dynamic correction.
        The option for the argument c:\n
        \tCENTER : center of tool is center of movement -> 0
        \tRIGHT : right of tool is center of movement   -> 1
        \tLEFT : left of tool is center of movement     -> 2
        Exemple:\n
        \tG40    ; Deactivate dynamic correction.
        TODO : finish implement this.
        \tG41 D1
        \tG42 D2
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        c (integer): An integer that represents the option of dynamic correction.
        d (insteger): An integer that represents the diameter of the tool.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        #NOTE : watch for implementing the argument L (defaulted to 0)
        if(c == consA.DYN_CORR["OFF"]):
            gcode_lines.append(consG.OFF_DYN_CORR)
        elif(c == consA.DYN_CORR["LEFT"]):
            #d = 1   # PLACEHOLDER | WIP
            gcode_lines.append(f"G41 D{d}")
        elif(c == consA.DYN_CORR["RIGHT"]):
            #d = 1   # PLACEHOLDER | WIP
            gcode_lines.append(f"G42 D{d}")

    def setTool(self, gcode_lines, toolNumber, d=None):
        '''
        Load a tool that is specified by a toolNumber.
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        toolNumber (integer): The number of the tool that will be loaded.
        d (integer): An integer that represents the diameter of the tool (OPTIONAL).
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        gcode_lines.append(f"T=\"{toolNumber}\"")
        gcode_lines.append(f"M6 ; load tool {toolNumber}")
        if(d):
            gcode_lines.append(f"D{d} ; load tool {toolNumber} with diameter {d}")
    
    def writeGComment(self, gcode_lines, comment) -> None:
        '''
        Write a comment in the gcode.\n
        Template:\n
        \t; {comment}
        Exemple:\n
        \t; This is a comment.
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        comment (integer): The text of the comment.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        gcode_lines.append(f"; {comment}")
    
    def writeMSG(self, gcode_lines, msg) -> None:
        '''
        Write a MSG introduction in the G-code.\n
        Template:\n
        \tMSG("{msg}")
        Exemple:\n
        \tMSG("This is a message")
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        comment (integer): The text of the message.
        Returns:
        (void): A new string is added in gcode_lines, this string represents a new instruction.
        '''
        gcode_lines.append(f"MSG(\"{msg}\")")

    def writeNbLine(self, gcode_lines) -> None:
        '''
        Write the number of line FUCK YOU PYTHON AND YOUR SHITTY FOR LOOP\n
        Write the number of the line at its beginning, do this for all the lines in the given array. The number of the line will always be a multiple of ten.
        Template: \n
        \tN{nbLine} {G-code instruction}\n
        Exemple: \n
        \tN40 G0 X15 Y0 Z29.6   ; This is for the fourth line of the program
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        Returns:
        (void) The given array has now the number of lines written at the start of each element.
        '''
        nb = 0
        for i in range (len(gcode_lines)) :
            nb += 10
            nbLine = f"N{nb} "
            gcode_lines[i] = nbLine + gcode_lines[i]

    def writeEndProgram(self, gcode_lines) -> None:
        '''
        Write the end of the program. Write the instruction M30, this instruction end the program and should reset any parameter of the machine (feedrate, direction of rotation, ...etc).\n
        Exemple:\n
        \tM30        ; End of program"
        Args:
        gcode_lines (array): A array of strings, that represent the G-code that is being written.
        Returns:
        (void): A new string is added in gcode_lines, this string represent a new instruction.
        '''
        # Normaly M30 should default any modal command, so no need to tell to the machine to OFF some parameter.
        # gcode_lines.append(self.SPINDLE_OFF)
        # gcode_lines.append(self.COOLANT_OFF)
        gcode_lines.append(consG.END_PROGRAM)

    def writeMPF(self, gcode, filename) -> None:
        '''
        Write the given g-code in a .mpf file.
        Args:
        gcode (string): The g-code that will be written in the specified file.
        filename: The name of the file, the name must have the .mpf extension.
        Returns: 
        (void) Create a .mpf file that contain the g-code.
        '''
        filePath = Path(filename)
        filePath = filePath.with_suffix('.MPF')
        
        with open(filePath, "w") as file:
            file.write(gcode)
            print(f"New .mpf file created, name : {filePath}")
            # may not be necessary
            file.close()

def test():
    # --- Example usage ---
    data_map_v3 = [
        [[{"x":0,   "y":0,   "z":0,  "i":0, "j":0, "k":0}], [{"G":53, "oX":None, "oY":None, "oZ":None, "oI":None, "oJ":None, "oK":None, "s":None, "F":None,     "Funit":None, "R":None,    "Runit":None, "c":None, "l":None}], [{"M":None, "comment":'test G53', "print":None}]],
        [[{"x":0,   "y":0,   "z":0,  "i":0, "j":0, "k":0}], [{"G":0, "oX":None, "oY":None, "oZ":None, "oI":None, "oJ":None, "oK":None, "s":None, "F":None,     "Funit":None, "R":None,    "Runit":None, "c":None, "l":None}], [{"M":None, "comment":None, "print":None}]],
        [[{"x":0,   "y":0,   "z":100,"i":0, "j":0, "k":1}], [{"G":1, "oX":None, "oY":None, "oZ":None, "oI":None, "oJ":None, "oK":None, "s":None, "F":60000, "Funit":0, "R":8000, "Runit":0, "c":None, "l":None}], [{"M":None, "comment":None, "print":'Post test G53'}]],
        [[{"x":110, "y":-30, "z":68, "i":0, "j":0, "k":1}], [{"G":1, "oX":None, "oY":None, "oZ":None, "oI":None, "oJ":6000, "oK":None, "s":1, "F":60000, "Funit":0, "R":8000, "Runit":0, "c":1, "l":1}], [{"M":None, "comment":None, "print":None}]],
    ]

    pathProgVecNum01 = "TLDCO1.npy"
    pathProgVecNum02 = "tests/result/TLDCO1.npy"
    pathProgVecNum03 = "tests/result/USINAGE1.npy"
    progVec = prog.read_npy(pathProgVecNum03)
    t = tranlator_Prog_Gcode()

    # progVec2 = prog.ProgVecNum(data_map_v3)
    # #progVec2Step = progVec2.getProgVecNum()[2][cons.VEC_COO_INDICE][0]
    # # print(f"VecCoo : {progVec2.getDictToNumpyArray(progVec2Step)}")
    # # print(np.ndarray)

    gcode = t.translate(progVec)
    #gcode = t.translate(data_map_v3)
    print("/// TEST PROGVECNUM ///\n", progVec, "\n")
    print("/// TEST GCODE ///\n", gcode)