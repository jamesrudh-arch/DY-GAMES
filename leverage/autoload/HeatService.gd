# HeatService.gd — Autoload singleton
# LEVERAGE: CINDER CITY · V10 §10.2 (Heat / Exposure is an incident system)
#
# Heat is per-district. Exposure is campaign-wide. Both are driven by authored
# incidents, not a single floating number. Public violence, trespass and
# private-room incidents produce distinct responses.
extends Node

const DISTRICTS := ["ASHFIELD","HARBOR_ROW","NEON_MILE","HOLLOWS","FOUNDRY","CROWN_SQUARE"]
const MAX_HEAT := 100
const MAX_EXPOSURE := 100

enum IncidentKind { PUBLIC_VIOLENCE, TRESPASS, PRIVATE_ROOM, THEFT, WITNESS, POLICE_SIGHTING }

func _ready() -> void:
	_load_from_save()

func _load_from_save() -> void:
	# ensure all districts present
	var st := SaveService.get_state()
	if not st.has("heat"): st["heat"] = {}
	for d in DISTRICTS:
		if not st["heat"].has(d): st["heat"][d] = 0
	st["exposure"] = int(st.get("exposure", 0))

func _persist() -> void:
	SaveService.mark_dirty()
	SaveService.commit()

func heat(district: String) -> int:
	return int(SaveService.get_state()["heat"].get(district, 0))

func exposure() -> int:
	return int(SaveService.get_state().get("exposure", 0))

func add_heat(district: String, amount: int) -> void:
	var st := SaveService.get_state()
	var cur := int(st["heat"].get(district, 0))
	cur = clampi(cur + amount, 0, MAX_HEAT)
	st["heat"][district] = cur
	Events.heat_changed.emit(district, cur)
	_persist()

func add_exposure(amount: int) -> void:
	var st := SaveService.get_state()
	var cur := clampi(int(st.get("exposure",0)) + amount, 0, MAX_EXPOSURE)
	st["exposure"] = cur
	Events.exposure_changed.emit(cur)
	_persist()

# Authored incident. Different kinds produce different heat/exposure deltas,
# matching §10.2's "must not produce identical responses".
func report_incident(kind: int, district: String, witnesses: int = 0) -> Dictionary:
	var h := 0
	var e := 0
	match kind:
		IncidentKind.PUBLIC_VIOLENCE: h = 18 + witnesses * 4; e = 8 + witnesses * 2
		IncidentKind.TRESPASS:        h = 6  + witnesses * 2; e = 2
		IncidentKind.PRIVATE_ROOM:    h = 3;                     e = 1
		IncidentKind.THEFT:           h = 5;                     e = 4
		IncidentKind.WITNESS:         h = 0;                     e = 6 + witnesses * 3
		IncidentKind.POLICE_SIGHTING: h = 10;                    e = 5
		_:                            h = 5; e = 2
	add_heat(district, h)
	add_exposure(e)
	return {"kind": kind, "district": district, "heat_delta": h, "exposure_delta": e, "witnesses": witnesses}

func cooldown(district: String, amount: int = 5) -> void:
	add_heat(district, -amount)

func reset_all() -> void:
	var st := SaveService.get_state()
	for d in DISTRICTS: st["heat"][d] = 0
	st["exposure"] = 0
	_persist()
