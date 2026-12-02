(*
  PetroGuard - Pumping station control logic (Level 1, OpenPLC)

  Inputs (written by the Level 0 process simulator):
    %MW0  level     cm       (0..1000)
    %MW1  pressure  0.1 bar
    %MW2  flow      m3/h

  Setpoints (operator-adjustable from the HMI):
    %MW10 sp_high   start pump above this level   (default 800 cm)
    %MW11 sp_low    stop pump below this level    (default 200 cm)
    %MW12 sp_hh     overfill trip: close inlet    (default 950 cm)

  Outputs:
    %QX0.0 pump         transfer pump running
    %QX0.1 inlet_valve  upstream inlet valve open
    %QX0.2 alarm_high   high-high level alarm
    %QX0.3 alarm_low    low level alarm
*)

PROGRAM pump_station
  VAR
    level       AT %MW0  : INT;
    pressure    AT %MW1  : INT;
    flow        AT %MW2  : INT;
    sp_high     AT %MW10 : INT;
    sp_low      AT %MW11 : INT;
    sp_hh       AT %MW12 : INT;
    pump        AT %QX0.0 : BOOL;
    inlet_valve AT %QX0.1 : BOOL;
    alarm_high  AT %QX0.2 : BOOL;
    alarm_low   AT %QX0.3 : BOOL;
  END_VAR

  (* Load default setpoints if they have not been set yet *)
  IF sp_high <= 0 THEN sp_high := 800; END_IF;
  IF sp_low  <= 0 THEN sp_low  := 200; END_IF;
  IF sp_hh   <= 0 THEN sp_hh   := 950; END_IF;

  (* Transfer pump with hysteresis *)
  IF level >= sp_high THEN
    pump := TRUE;
  ELSIF level <= sp_low THEN
    pump := FALSE;
  END_IF;

  (* Overfill protection: close the inlet at high-high, reopen below sp_high *)
  IF level >= sp_hh THEN
    inlet_valve := FALSE;
  ELSIF level < sp_high THEN
    inlet_valve := TRUE;
  END_IF;

  alarm_high := level >= sp_hh;
  alarm_low  := level <= 50;
END_PROGRAM

CONFIGURATION Config0
  RESOURCE Res0 ON PLC
    TASK task0(INTERVAL := T#100ms, PRIORITY := 0);
    PROGRAM instance0 WITH task0 : pump_station;
  END_RESOURCE
END_CONFIGURATION
