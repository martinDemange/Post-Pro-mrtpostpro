import numpy as np
import math
import json
import re
# import time
# for importing other packages ################################################
import sys
import os
from pathlib import Path
myDir = os.getcwd()
sys.path.append(os.getcwd())
sys.path.append(str(Path(myDir).parent.absolute()))
###############################################################################
from core.translator.apt_parser import AptParser
from core.constant import progVecNum_constant as c
from core.constant import APT_constant as apt_c


base_dir = Path(__file__).resolve().parents[2] / "tests" / "aptsources"
result_dir = Path(__file__).resolve().parents[2] / "tests" / "result"

sample_file = base_dir / "USINAGE1.aptsource"
output_file = result_dir / "USINAGE1.npy"

class translator_APT_Prog():
    '''Translate an APTsource file into a progVecNum matrix.\n\r\t'''

    def __init__(self, apt_parser):
        '''Initialize the translator with an APT parser.\n\r\t
        Args:
            apt_parser (AptParser): The APT parser to use for parsing the APT file.
        '''
        if isinstance(apt_parser, (str, Path)):
            self.apt_parser = AptParser(str(apt_parser))
        else:
            self.apt_parser = apt_parser

        self.last_matrix = None
        self.last_output = None
        self.parsed_tree = None

    def translate(self):
        #output=None
        """Translate the parsed APT file into a progVecNum matrix and save it.\r\t\n
        Args:
            output (Path): path of the outputed matrix file,
            Returns:
            np.ndarray: The translated progVecNum matrix."""
        self.parsed_tree = self.apt_parser.parse(self.apt_parser.content)

        #steps = current position, current tool, current state, instruction to execute at this time
        steps = []

        #current position
        pos = {
            c.X_COO_KEY: None,
            c.Y_COO_KEY: None,
            c.Z_COO_KEY: None,
            c.I_OR_KEY: None,
            c.J_OR_KEY: None,
            c.K_OR_KEY: None,
        }

        #current state
        state = {
            c.G_INSTRUCT: None,
            c.X_O_COO_KEY: None,
            c.Y_O_COO_KEY: None,
            c.Z_O_COO_KEY: None,
            c.I_O_COO_KEY: None,
            c.J_O_COO_KEY: None,
            c.K_O_COO_KEY: None,
            c.MILLING_DIRECTION: None,
            c.FEEDRATE: None,
            c.FEED_UNIT: None,
            c.ROTA_SPEED: None,
            c.R_UNIT: None,
            c.DYNAMIC_CORRECTION: None,
            c.LUB: None,
        }

        #current tool used
        tool = {
            c.ID_TOOL: None,
            c.NAME_TOOL: None,
            c.MODE_TOOL: None,
            c.DIAMETER_TOOL: None,
            c.CORNER_RADIUS: None,
            c.HORYZONTAL_DIST: None,
            c.VERTICAL_DIST: None,
            c.ANGLE_CUTTER: None,
            c.BETA_ANGLE: None,
            c.TOOL_HEIGHT: None,
        }
        
        # current instruction to execute at this time
        instruct = {
            c.M_INSTRUCT: None,
            c.COMMENT_TXT: None,
            c.MSG_TXT: None,
        }

        # translate each line of the APT file and update the position, state, tool, and instruction accordingly 
        for raw in self.apt_parser.content.splitlines():
            step = self._translate_line(raw, pos, state, tool, instruct)
            if step is not None:
                steps.append(step)

        matrix = self.toObjectMatrix(steps)

        # Save the matrix to a .npy file
        # if output is None:
        #     source_path = Path(self.apt_parser.filePath)
        #     output_path = source_path.with_suffix(".npy")
        # else:
        #     output_path = Path(output)
        #     if output_path.suffix.lower() != ".npy":
        #         output_path = output_path.with_suffix(".npy")

        # #convert the matrix to a numpy array of objects and save it
        # np.save(str(output_path), matrix)
        # self.last_matrix = matrix
        # self.last_output = str(output_path) 
        return matrix

    def _translate_line(self, raw, pos, state, tool, instruct):
        '''Translate a single line of APT code into a progVecNum step.\n\r\t
        by detecting the command and its parameters, then updating the position, state, and instruction accordingly\n
        Args:
            raw (str): The raw line of APT code to translate.
            pos (vec): The current position vector to update based on the command.
            state (vec): The current state vector to update based on the command.
            tool (vec): The current tool dictionary to update based on the command.
            instruct (vec): The current instruction index to update based on the command.
            Returns:
            list: A progVecNum step represented as a list of four dictionaries (position, state, tool, instruction) or None if the line is not translatable.
        Exemple :
        - **"GOTO/100,200,300,0,0,1"** change the `pos` vector with x=100, y=200, z=300, i=0, j=0, k=1 and return a step with `instruct` = 1.
        - **"FEDRAT/1500,MMPR"** change the `state` vector with feedrate=1500 and feed_unit=MMPR=1 and return a step with `instruct` = None.'''
        stripped = raw.strip()

        if not stripped:
            return None

        command_name, payload = self.splitCommand(stripped)
        command_name = command_name.upper()








        match command_name:
            case "$$":
                return self.writeComment(pos, state, tool, instruct, payload)
            case "PPRINT" | "FINI":
                return self.writeMessage(pos, state, tool, instruct, payload)
            case "RAPID":
                return self.writeRapid(pos, state, tool, instruct)
            case "GOTO"   | "FROM":
                return self.writeGotoOrFrom(pos, state, tool, instruct, payload)
            case "GODLTA":
                return self.writeGodlta(pos, state, tool, instruct, payload)
            case "FEDRAT":
                return self.writeFedrate(pos, state, tool, instruct, payload)
            case "SPINDL":
                return self.writeSpindl(pos, state, tool, instruct, payload)
            case "CUTCOM":
                return self.writeCutcom(pos, state, tool, instruct, payload)
            case "CUTTER":
                return self.writeCutter(pos, state, tool, instruct, payload, command_name)
            case "TPRINT" :
                return self.writeTprint(pos, state, tool, instruct, payload, command_name)
            case "MODE" :
                return self.writeMode(pos, state, tool, instruct, payload, command_name)
            case "LOADTL":
                return self.writeLoadtl(pos, state, tool, instruct, payload, command_name)
            case "TLAXIS":
                return self.writeTlaxis(pos, state, tool, instruct, payload)
            case "COOLNT":
                return self.writeCoolnt(pos, state, tool, instruct, payload)
            case "MULTAX" :
                return None
            case "ORIGIN" :
                return self.writeOrigin(pos, state, tool, instruct, payload)
            case "INTOL" :
                return None
            case "OUTTOL" :
                return None
            case "INDIRV" :
                return self.writeIndirv(pos, state, tool, instruct, payload)
            case "AUTOPS" :
                return None
            case "TLON,GOFWD":
                return self.writeTlonGofwd(pos, state, tool, instruct, payload)
            case "Rotabl" :
                return None








    def erasePrevComment(self, instruct):
        '''If the current instruction is a command, erase the comment/print from the previous comment/print command in the step created.\n\r\t
        Args:
            instruct (vec): The current instruction vector.
        Returns:
            instruct (vec): The updated instruction vector.'''
        
        instruct[c.MSG_TXT] = None
        instruct[c.COMMENT_TXT] = None

    def buildStep(self, pos, state, tool, instruct):
        '''Build a progVecNum step from the given position, state, and instruction.\n\r\t
        Args:
            pos (vec): The position vector.
            state (vec): The state vector.
            tool (dict): The tool dictionary.
            instruct (vec): The instruction vector.
        Returns:
            list: A progVecNum step represented as a list of four dictionaries (position, state, tool, instruction).
        Exemple :
        - If `pos` has x=100, y=200, z=300, i=0, j=0, k=1, `state` has feedrate=1500 and feed_unit=MMPR=1,`tool` has id = 1 and `instruct` has M=1, the returned step will be:
        ```[[{'x': 100, 'y': 200, 'z': 300, 'i': 0, 'j': 0, 'k': 1}], [{'G': None,'oX': None, 'oY': None, 'oZ': None, 'oI': None, 'oJ': None, 'oK': None, 's': None, 'F': 1500, 'Funit': 1, 'R': None, 'Runit': None, 'Cr': None, 'l':None}],[{'Id': 1, 'Name': None, 'Mode': None, 'D': None, 'Cr': None, 'H': None, 'V': None, 'a': None, 'b': None, 'Th': None}], [{'M': 1, 'comment': None, 'print': None}]]'''
        return [
            [dict(pos)],
            [dict(state)],
            [dict(tool)],
            [dict(instruct)],
        ]

    def toObjectMatrix(self, steps):
        '''Convert a list of steps into a numpy array of objects.\n\r\t
        Args:
            steps (list): A list of steps.
        Returns:
            numpy.ndarray: A numpy array of objects.
        Exemple :
        - If `steps` is a list of steps, the returned matrix will be a numpy array where each element is a step represented as a list of four dictionaries (position, state, tool, instruction).'''
        matrix = np.empty(len(steps), dtype=object)
        for index, row in enumerate(steps):
            matrix[index] = row
        return matrix

    def splitCommand(self, stripped_line):
        '''Split a line of APT code into its command name and payload.\n\r\t
        Args:
            stripped_line (str): The line of APT code to split.
        Returns:
            tuple: A tuple containing the command name and payload.
        Exemple :
        - If `stripped_line` is "GOTO/100,200,300,0,0,1", the returned tuple will be ("GOTO", "100,200,300,0,0,1").'''
        if "/" not in stripped_line:
            parts = stripped_line.split(None, 1)
            if len(parts) == 1:
                return parts[0], ""
            return parts[0], parts[1]

        command_name, payload = stripped_line.split("/", 1)
        return command_name.strip(), payload.strip()

    def splitTokens(self, payload):
        return [token.strip() for token in payload.split(",") if token.strip()]

    def parseValues(self, payload):
        '''Parse numeric values from a payload string.\n\r\t
        Args:
            payload (str): The payload string containing numeric values.
        Returns:
            list: A list of parsed numeric values.
        Exemple :
        - If `payload` is "100,200,300,0,0,1", the returned list will be [100, 200, 300, 0, 0, 1]. If `payload` is "1500,MMPR", the returned list will be [1500].'''
        values = []
        for token in self.splitTokens(payload):
            try:
                number = float(token)
            except ValueError:
                continue

            if number.is_integer():
                values.append(int(number))
            else:
                values.append(number)

        return values

    def normalizeToken(self, value):
        '''Normalize a token by stripping whitespace and converting it to uppercase if it's a string.\n\r\t
        Args:
            value (str): The token to normalize.
        Returns:
            str: The normalized token.
        Exemple :
        - If `value` is " mmpr ", the returned value will be "MMPR". If `value` is not a string, it will be returned unchanged.
        '''
        if isinstance(value, str):
            return value.strip().upper()
        return value



    def writeComment(self, pos, state, tool, instruct, payload):
        '''Write a comment in the instruction vector.\n
        Exemple :\n
        ['x',...,'z']['x',...,'z']['x',...,'z']['M',_'comment_:'**thist is a comment**','print']
        Args:
            instruct (vec): The current instruction vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        self.erasePrevComment(instruct)
        instruct[c.COMMENT_TXT] = payload.strip()
        return self.buildStep(pos, state, tool, instruct)

    def writeMessage(self, pos, state, tool, instruct, payload):
        '''Write a message in the instruction vector.\n
        Exemple :\n
        ['x',...,'z']['x',...,'z']['x',...,'z']['M','comment','print':'**this is a message**']
        Args:
            instruct (vec): The current instruction vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        self.erasePrevComment(instruct)
        instruct[c.MSG_TXT] = payload.strip().lower()
        return self.buildStep(pos, state, tool, instruct)

    def writeRapid(self, pos, state, tool, instruct):
        '''Write the G code for the RAPID command in the state vector.\n
        Exemple :\n
        ['x',...,'z']['G':**1**,'x',...,'z']['x',...,'z']['M',...,'print']
        Args:
            pos (vec): The current position vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        state[c.G_INSTRUCT] = 0
        instruct[c.M_INSTRUCT] = None
        self.erasePrevComment(instruct)
        return self.buildStep(pos, state, tool, instruct)

    def writeGotoOrFrom(self, pos, state, tool, instruct, payload):
        '''Write the G code and the arguments for the GOTO or FROM command in the position and state vectors.\n
        Exemple :\n
        - For GOTO/100,200,300,0,0,1 :\n
        ['x':**100**,'y':**200**,'z':**300**,'i':0,'j':0,'k':1]['G':**1**,'x',...,'z']['x',...,'z']['M',...,'print']
        Args:
            pos (vec): The current position vector.
            state (vec): The current state vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        values = self.parseValues(payload)
        state[c.G_INSTRUCT] = 1
        instruct[c.M_INSTRUCT] = None
        self.erasePrevComment(instruct)
        if len(values) >= 3:
            pos[c.X_COO_KEY] = values[0]
            pos[c.Y_COO_KEY] = values[1]
            pos[c.Z_COO_KEY] = values[2]
        if len(values) >= 6:
            pos[c.I_OR_KEY] = values[3]
            pos[c.J_OR_KEY] = values[4]
            pos[c.K_OR_KEY] = values[5]
        return self.buildStep(pos, state, tool, instruct)

    def writeGodlta(self, pos, state, tool, instruct, payload):
        '''Write the G code and increment the arguments for the GODLTA command in the position and state vectors.\n
        Exemple :\n
        - For GODLTA/10,20,30,0,0,1 :\n
        ['x':**current_x+10**,'y':**current_y+20**,'z':**current_z+30**,'i':current_i+0,'j':current_j+0,'k':current_k+1]['G':**91**,'x',...,'z']['x',...,'z']['M',...,'print']
        Args:
            pos (vec): The current position vector.
            state (vec): The current state vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        values = self.parseValues(payload)
        state[c.G_INSTRUCT] = 91
        instruct[c.M_INSTRUCT] = None
        self.erasePrevComment(instruct)
        if len(values) >= 3:
            pos[c.X_COO_KEY] += values[0]
            pos[c.Y_COO_KEY] += values[1]
            pos[c.Z_COO_KEY] += values[2]
        if len(values) >= 6:
            pos[c.I_OR_KEY] += values[3]
            pos[c.J_OR_KEY] += values[4]
            pos[c.K_OR_KEY] += values[5]
        return self.buildStep(pos, state, tool, instruct)

    def writeFedrate(self, pos, state, tool, instruct, payload):
        '''Write the G code and the arguments for the FEDRATE command in the state vector.\n
        Exemple :\n
        - For FEDRAT/1500,MMPM :\n
        ['x',...,'z']['G':**94**,'x','F':1500,'Funit':0,...,'z']['x',...,'z']['M',...,'print']\n
        Args:
            state (vec): The current state vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        values = self.splitTokens(payload)
        other_values = self.parseValues(payload)
        if other_values:
            state[c.FEEDRATE] = other_values[0]
        state[c.FEED_UNIT] = apt_c.FEED_UNIT.get(values[1], state[c.FEED_UNIT])
        if len(values) > 1:
            if state[c.FEED_UNIT] == apt_c.FEED_UNIT["MMPM"] or state[c.FEED_UNIT] == apt_c.FEED_UNIT["IPM"] or state[c.FEED_UNIT] == apt_c.FEED_UNIT["PERMIN"]:
                state[c.G_INSTRUCT] = 94
            else:
                state[c.G_INSTRUCT] = 95
        instruct[c.M_INSTRUCT] = None
        self.erasePrevComment(instruct)
        return self.buildStep(pos, state, tool, instruct)

    def writeSpindl(self, pos, state, tool, instruct, payload):
        '''Write the M code in the instruct vector and the arguments for the SPINDL command in the state vector.\n
        Exemple :\n
        - For SPINDL/1500,RPM,CLW :\n
        ['x',...,'z']['G':**93**,'x','s':-1,'R':1500,'Runit':0,...,'z']['x',...,'z']['M',...,'print']\n
        Args:
            state (vec): The current state vector.
            instruct (vec): The current instruction vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        values = self.splitTokens(payload)
        numeric_values = self.parseValues(payload)
        if numeric_values:
            state[c.ROTA_SPEED] = numeric_values[0]
        if len(values) > 1:
            state[c.R_UNIT] = apt_c.R_UNIT.get(values[1], state[c.R_UNIT])
        if len(values) > 2:
            state[c.MILLING_DIRECTION] = apt_c.DIRECTION.get(values[2], state[c.MILLING_DIRECTION])
            if state[c.MILLING_DIRECTION] == apt_c.DIRECTION["CLW"]:
                instruct[c.M_INSTRUCT] = 3
            elif state[c.MILLING_DIRECTION] == apt_c.DIRECTION["CCLW"]:
                instruct[c.M_INSTRUCT] = 4
            else:
                instruct[c.M_INSTRUCT] = 5
        #state[c.G_INSTRUCT] = None
        self.erasePrevComment(instruct)
        return self.buildStep(pos, state, tool, instruct)

    def writeCutcom(self, pos, state, tool, instruct, payload):
        '''Write the G code and the arguments for the CUTCOM command in the state vector.\n
        Exemple :\n
        - For CUTCOM/LEFT :\n
        ['x',...,'z']['G':**41**,'x','c':2,...,'z']['x',...,'z']['M',...,'print']\n
        Args:
            state (vec): The current state vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        values = self.splitTokens(payload)
        if values:
            first_token = self.normalizeToken(values[0])
            if first_token == "LEFT":
                state[c.DYNAMIC_CORRECTION] = apt_c.DYN_CORR["LEFT"]
                state[c.G_INSTRUCT] = 41
            elif first_token == "RIGHT":
                state[c.DYNAMIC_CORRECTION] = apt_c.DYN_CORR["RIGHT"]
                state[c.G_INSTRUCT] = 42
            else :
                state[c.DYNAMIC_CORRECTION] = apt_c.DYN_CORR["OFF"]
                state[c.G_INSTRUCT] = 40
        instruct[c.M_INSTRUCT] = None
        self.erasePrevComment(instruct)
        return self.buildStep(pos, state, tool, instruct)
    #NOTE: need to rework cause conflict in arg displaying in PorgVecNum
    def writeTlaxis(self, pos, state, tool, instruct, payload):
        '''Write the orientation of the tool in the position vector.\n
        Exemple :\n
        - For TLAXIS/0,0,1 :\n
        ['x',...,'z','0','0','1']['x',...,'z']['x',...,'z']['M',...,'print']\n
        Args:
            pos (vec): The current position vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        values = self.parseValues(payload)
        pos[c.I_OR_KEY] = values[0]
        pos[c.J_OR_KEY] = values[1]
        pos[c.K_OR_KEY] = values[2]
        self.erasePrevComment(instruct)
        return self.buildStep(pos, state, tool, instruct)

    def writeCoolnt(self, pos, state, tool, instruct, payload):
        '''Write the M code in the instruct vector and the arguments for the COOLNT command in the state vector.\n
        Exemple :\n
        - For COOLNT/ON :\n
        ['x',...,'z']['x',...,'l':1,'z']['x',...,'z']['M':8,...,'print']\n
        Args:
            state (vec): The current state vector.
            instruct (vec): The current instruction vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        values = self.parseValues(payload)
        if values == "ON" or values == "FLOOD":
            state[c.LUB] = apt_c.LUBRIFICATION["ON"]
            instruct[c.M_INSTRUCT] = 8
        elif values == "MIST":
            state[c.LUB] = apt_c.LUBRIFICATION["MIST"]
            instruct[c.M_INSTRUCT] = 7
        else :
            state[c.LUB] = apt_c.LUBRIFICATION["OFF"]
            instruct[c.M_INSTRUCT] = 9
        #state[c.G_INSTRUCT] = None
        self.erasePrevComment(instruct)
        return self.buildStep(pos, state, tool, instruct)

    def writeOrigin(self, pos, state, tool, instruct, payload):
        '''Write the G code and the arguments for the ORIGIN command in the state vector.\n
        Exemple :\n
        - For ORIGIN/100,200,300,0,0,1 :\n
        ['x',...,'z']['G':**54**,'oX':100,'oY':200,'oZ':300,'oI':0,'oJ':0,'oK':1,...,'z']['x',...,'z']['M',...,'print']\n
        Args:
            state (vec): The current state vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        values = self.parseValues(payload)
        if len(values) >= 3:
            state[c.X_O_COO_KEY] = values[0]
            state[c.Y_O_COO_KEY] = values[1]
            state[c.Z_O_COO_KEY] = values[2]
        if len(values) >= 6:
            state[c.I_O_COO_KEY] = values[3]
            state[c.J_O_COO_KEY] = values[4]
            state[c.K_O_COO_KEY] = values[5]
        state[c.G_INSTRUCT] = 54
        instruct[c.M_INSTRUCT] = None
        self.erasePrevComment(instruct)
        return self.buildStep(pos, state, tool, instruct)

    def writeIndirv(self, pos, state, tool, instruct, payload):
        '''Write the G code and the arguments for the INDIRV command in the state vector.\n
        Exemple :\n
        - For INDIRV/0,1 :\n
        ['x',...,'z']['G':**92**,'x',...,'z']['x',...,'z']['M',...,'print']\n
        Args:
            state (vec): The current state vector.
            instruct (vec): The current instruction vector.
        Returns:
            tuple: A tuple containing the updated position, state, tool, and instruction vectors.'''
        values = self.parseValues(payload)
        if values[0] != 0:
            state[c.G_INSTRUCT] = 92
        elif values[1] != 0:
            state[c.G_INSTRUCT] = 93
        else:
            state[c.G_INSTRUCT] = None
        instruct[c.M_INSTRUCT] = None
        self.erasePrevComment(instruct)
        return self.buildStep(pos, state, tool, instruct)

    def writeCutter(self, pos, state, tool, instruct, payload, command_name):
        tool_file = Path(__file__).resolve().parents[2] / "tests" / "table" / "tool.json"
        self.storeToolEntry(tool_file, command_name, arguments=payload.strip())
        self.erasePrevComment(instruct)
        values = self.parseValues(payload)
        tool[c.DIAMETER_TOOL] = values[0]
        tool[c.CORNER_RADIUS] = values[1]
        tool[c.HORYZONTAL_DIST] = values[2]
        tool[c.VERTICAL_DIST] = values[3]
        tool[c.ANGLE_CUTTER] = values[4]
        tool[c.BETA_ANGLE] = values[5]
        tool[c.TOOL_HEIGHT] = values[6]
        return self.buildStep(pos, state, tool, instruct)

    def writeTprint(self, pos, state, tool, instruct, payload, command_name):
        tool_file = Path(__file__).resolve().parents[2] / "tests" / "table" / "tool.json"
        self.storeToolEntry(tool_file, command_name, name_tool=payload.strip())
        self.erasePrevComment(instruct)
        tool[c.NAME_TOOL] = payload.strip()
        return self.buildStep(pos, state, tool, instruct)

    def writeMode(self, pos, state, tool, instruct, payload, command_name):
        tool_file = Path(__file__).resolve().parents[2] / "tests" / "table" / "tool.json"
        self.storeToolEntry(tool_file, command_name, mode=payload.strip())
        tool[c.MODE_TOOL] = payload.strip()
        self.erasePrevComment(instruct)
        return self.buildStep(pos, state, tool, instruct)

    def writeLoadtl(self, pos, state, tool, instruct, payload, command_name):
        tool_file = Path(__file__).resolve().parents[2] / "tests" / "table" / "tool.json"
        self.storeToolEntry(tool_file, command_name, tool_id=payload.strip())
        values = self.parseValues(payload)
        tool[c.ID_TOOL] = values[0]
        instruct[c.M_INSTRUCT] = 6
        self.erasePrevComment(instruct)
        return self.buildStep(pos, state, tool, instruct)
    #NOTE: this part is AI generated, reviewed by human
    def writeTlonGofwd(self, pos, state, tool, instruct, payload):
        '''Write the G code and the arguments for the TLON,GOFWD command in the position and state vectors.\n
        Exemple :\n
        - For TLON,GOFWD/100,200,300,0,0,1 :\n
        ['x':**100**,'y':**200**,'z':**300**,'i':0,'j':0,'k':1]['G':**2 or 3**,'x',...,'z']['M',...,'print']\n
        Args:
            pos (vec): The current position vector.
            state (vec): The current state vector.
        Returns:
            tuple: A tuple containing the updated position, state, and instruction vectors.'''
        arc = self.parseTlonGofwd(payload)
        if arc is None:
            return None
        # install base for calcul
        start_x = pos[c.X_COO_KEY]
        start_y = pos[c.Y_COO_KEY]
        line_dx = arc["line_x2"] - arc["line_x1"]
        line_dy = arc["line_y2"] - arc["line_y1"]
        line_norm = math.hypot(line_dx, line_dy)                    # = math.hypot(arc["line_x2"] - arc["line_x1"], arc["line_y2"] - arc["line_y1"])
        if line_norm == 0:
            return None

        # calculing with the base
        unit_x = line_dx / line_norm                                # = arc["line_x2"] - arc["line_x1"] / math.hypot(arc["line_x2"] - arc["line_x1"], arc["line_y2"] - arc["line_y1"])
        unit_y = line_dy / line_norm                                # = arc["line_y2"] - arc["line_y1"] / math.hypot(arc["line_x2"] - arc["line_x1"], arc["line_y2"] - arc["line_y1"])
        end_x = arc["cx"] + unit_x * arc["r"]                       # = arc["cx"] + (arc["line_x2"] - arc["line_x1"]) / math.hypot(arc["line_x2"] - arc["line_x1"], arc["line_y2"] - arc["line_y1"]) * arc["r"]
        end_y = arc["cy"] + unit_y * arc["r"]                       # = arc["cy"] + (arc["line_y2"] - arc["line_y1"]) / math.hypot(arc["line_x2"] - arc["line_x1"], arc["line_y2"] - arc["line_y1"]) * arc["r"]
        i_offset = arc["cx"] - start_x                              # = arc["cx"] - pos[c.X_COO_KEY]
        j_offset = arc["cy"] - start_y                              # = arc["cy"] - pos[c.Y_COO_KEY]
        start_vec_x = start_x - arc["cx"]                           # = pos[c.X_COO_KEY] - arc["cx"]
        start_vec_y = start_y - arc["cy"]                           # = pos[c.Y_COO_KEY] - arc["cy"]
        end_vec_x = end_x - arc["cx"]                               # = arc["cx"] + (arc["line_x2"] - arc["line_x1"]) / math.hypot(arc["line_x2"] - arc["line_x1"], arc["line_y2"] - arc["line_y1"]) * arc["r"] - arc["cx"]
        end_vec_y = end_y - arc["cy"]                               # = arc["cy"] + (arc["line_y2"] - arc["line_y1"]) / math.hypot(arc["line_x2"] - arc["line_x1"], arc["line_y2"] - arc["line_y1"]) * arc["r"] - arc["cy"]
        cross = start_vec_x * end_vec_y - start_vec_y * end_vec_x   # = (pos[c.X_COO_KEY] - arc["cx"]) * (arc["cy"] + (arc["line_y2"] - arc["line_y1"]) / math.hypot(arc["line_x2"] - arc["line_x1"], arc["line_y2"] - arc["line_y1"]) * arc["r"] - arc["cy"]) - (pos[c.Y_COO_KEY] - arc["cy"]) * (arc["cx"] + (arc["line_x2"] - arc["line_x1"]) / math.hypot(arc["line_x2"] - arc["line_x1"], arc["line_y2"] - arc["line_y1"]) * arc["r"] - arc["cx"])
        state[c.G_INSTRUCT] = 2 if cross < 0 else 3
        instruct[c.M_INSTRUCT] = None
        self.erasePrevComment(instruct)
        pos[c.X_COO_KEY] = end_x
        pos[c.Y_COO_KEY] = end_y
        pos[c.Z_COO_KEY] = arc["cz"]
        pos[c.I_OR_KEY] = i_offset
        pos[c.J_OR_KEY] = j_offset
        return self.buildStep(pos, state, tool, instruct)



    def storeToolEntry(self, tool_file, command, arguments=None, name_tool=None, mode=None, tool_id=None):
        tool_file.parent.mkdir(parents=True, exist_ok=True)

        table = []
        if tool_file.exists() and tool_file.stat().st_size > 0:
            try:
                with tool_file.open("r", encoding="utf-8") as fh:
                    loaded = json.load(fh)
                if isinstance(loaded, list):
                    table = loaded
                elif isinstance(loaded, dict):
                    table = loaded.get("table", [])
            except json.JSONDecodeError:
                table = []

        # détecte si la dernière entrée est partiellement remplie (au moins une clé présente et au moins une clé manquante)
        entry = None
        if table and isinstance(table[-1], dict):
            last = table[-1]
            keys = ("id", "name", "mode", "arguments")
            any_present = any(last.get(k) is not None for k in keys)
            any_missing = any(last.get(k) is None for k in keys)
            if any_present and any_missing:
                entry = last

        # sinon créer une nouvelle entrée
        if entry is None:
            entry = {"id": None, "name": None, "mode": None, "arguments": None}
            table.append(entry)

        # fusionne seulement les valeurs fournies
        if tool_id is not None:
            entry["id"] = tool_id
        if name_tool is not None:
            entry["name"] = name_tool
        if mode is not None:
            entry["mode"] = mode
        if arguments is not None:
            entry["arguments"] = arguments

        with tool_file.open("w", encoding="utf-8") as fh:
            json.dump(table, fh, indent=2, ensure_ascii=False)
    #NOTE: this part is AI generated, reviewed by human             
    def parseTlonGofwd(self, payload):
        """Parse TLON,GOFWD payload and return circle/line geometry.

        Args:
            payload (str): The payload string containing the TLON,GOFWD parameters.
        Returns:
            dict: A dictionary containing the parsed parameters:
        Example:
        - If `payload` is "(CIRCLE/100,200,300,50),ON,(LINE/150,250,350,200,300,400)", the returned dictionary will be:\n
        {"cx": 100,"cy": 200,"cz": 300,"r": 50,"line_x1": 150,"line_y1": 250,"line_z1": 350,"line_x2": 200,"line_y2": 300,"line_z2": 400}
        """
        # regular expretion can only take number berginning with + or - (otipional), followed by digits, and optionaly a decimal part (dot followed by digits)
        numbers = [float(match) for match in re.findall(r"[-+]?\d+(?:\.\d+)?", payload)]
        if len(numbers) < 10:
            return None

        return {
            "cx": numbers[0],
            "cy": numbers[1],
            "cz": numbers[2],
            "r": numbers[3],
            "line_x1": numbers[4],
            "line_y1": numbers[5],
            "line_z1": numbers[6],
            "line_x2": numbers[7],
            "line_y2": numbers[8],
            "line_z2": numbers[9],
        }


    def writeNPY(self, progVec, output=None) -> None:
        '''
        Args:
        progVec (ndarray): The progVecNum in the form of a matrix.
        output (string): The name of output file, if not defined it will take the name of the .aptsource file used to make the progVecNum and put his extension to .npy.
        Returns:
        (None): Write a .npy file that will contains the progVecNum.
        '''
        # Save the matrix to a .npy file
        if output is None:
            source_path = Path(self.apt_parser.filePath)
            output_path = source_path.with_suffix(".npy")
        else:
            output_path = Path(output)
            if output_path.suffix.lower() != ".npy":
                output_path = output_path.with_suffix(".npy")
        #convert the matrix to a numpy array of objects and save it
        np.save(str(output_path), progVec)
        self.last_matrix = progVec
        self.last_output = str(output_path) 

if __name__ == "__main__":
    translator = translator_APT_Prog(str(sample_file))
    translator.translate(output=output_file)
    data = np.load(output_file, allow_pickle=True)
    np.savetxt(output_file.with_suffix('.txt'), data, fmt='%s')
    print(f"Saved {translator.last_output}")
    #print(data)