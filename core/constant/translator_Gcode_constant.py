ABS_POSITIONING_ON = "G90    ; Absolute positioning"
'''Instruction to activate absolute positionning.'''

OFF_DYN_CORR = "G40    ; Deactivate dynamic correction."
'''Instruction to deactivate the dynamic correction. Since for activating the dynamic correction the instructions require arguments, you need to use the function translator_Prog_Gcode.setDynamicCorrect(). '''

RESET_MODAL_CMD = "G80    ; Reset modal command."
'''Instruction to reset the modal comand.
Exemple :\n
\tG0        ; sets motion mode to G0
\tX10 Y10   ; moves to X10 Y10 in motion mode G0
\tG80       ; cancels the current motion mode
\tX20 Y20   ; returns unknown command
'''

# FeedRate Setting ############################################################
SET_UNIT_MILLIMETERS="G21    ; Set units to millimeters"
'''Instruction to set units to millimeters.'''

SET_UNIT_INCH="G20    ; Set units to inches."
'''Instruction to set units to inches.'''

SET_F_UNIT_MIN="G94    ; set feedrate unit to unit/min"
'''Instruction to set the unit of feedrate to unit/min, the unit must be selected by the use of instruction G20 or G21.'''

SET_F_UNIT_REV="G95    ; set feedrate unit to unit/revolution"
'''Instruction to set the unit of feedrate to unit/revolution, the unit must be selected by the use of instruction G20 or G21.'''

# Rotation settings ###########################################################
SET_CLOCKWISE="M3    ; spindle ON, CW"
'''Instruction to activate the spindle and set milling direction to clockwise.'''

SET_CONTERCLOCKWISE="M4    ; spindle ON, CCW"
'''Instruction to activate the spindle and set milling direction to counterclockwise.'''

SPINDLE_OFF="M5    ; Spindle OFF"
'''Instruction to deactivate the spindle.'''

SET_ROTA_UNIT_PER_MIN=96
'''Instruction number for setting up the unit for rotation to unit/min (the unit can be millimeter or inch, they can be defined by using G20 or G21).'''

SET_ROTA_UNIT_RPM=97
'''Instruction number for setting up the unit for rotation to RPM.'''

# Set coolant settings ########################################################
COOLANT_ON_MIST="M7         ; Coolant/lubrication/mist ON"
'''Instruction to activate the coolant/lubrication and on the mist mode.'''

COOLANT_ON="M8    ; Coolant/lubrication ON"
'''Instruction to activate the coolant/lubrication.'''

COOLANT_OFF="M9    ; Coolant OFF"
'''Instruction to deactivate the coolant/lubrication.'''

# Set the working plane #######################################################
SET_XY_PLANE="G17   ; Set working plane to XY."
'''Instruction number for changing the working plane to XY.'''

SET_ZX_PLANE="G18   ; Set working plane to ZX."
'''Instruction number for changing the working plane to ZX.'''

SET_YZ_PLANE="G19   ; Set working plane to YZ."
'''Instruction number for changing the working plane to YZ.'''

# Workspace ###################################################################
SET_MACHINE_WORKSPACE_NATIVE_DESC = "; Configure the machine to use his native coordinate system."
'''Configure the machine to use his native coordinate system.'''

SET_MACHINE_WORKSPACE_1 = "G54    ; Configure the machine for coordinate system 1."
'''Configure the machine for coordinate system 1.'''
   
    # Hight change being not supported. 
SET_MACHINE_WORKSPACE_2 = "G55    ; Configure the machine for coordinate system 2."
SET_MACHINE_WORKSPACE_3 = "G56    ; Configure the machine for coordinate system 3."
SET_MACHINE_WORKSPACE_4 = "G57    ; Configure the machine for coordinate system 4."
SET_MACHINE_WORKSPACE_5 = "G58    ; Configure the machine for coordinate system 5."
SET_MACHINE_WORKSPACE_6 = "G59    ; Configure the machine for coordinate system 6."
SET_MACHINE_WORKSPACE_7 = "G59.1    ; Configure the machine for coordinate system 7."
SET_MACHINE_WORKSPACE_8 = "G59.2    ; Configure the machine for coordinate system 8."
SET_MACHINE_WORKSPACE_9 = "G59.3    ; Configure the machine for coordinate system 9."

# End program Instructions ####################################################
# Normaly M30 should default any modal command, so no need to tell to the machine to OFF some parameter.
END_PROGRAM="M30    ; End of program"
'''
Instruction used to end the program and default all modal command.
'''