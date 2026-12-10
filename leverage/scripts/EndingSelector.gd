# EndingSelector.gd — chooses the ending based on campaign state
# LEVERAGE: CINDER CITY · V10.4 R21 · §4 (four endings)
#
# Called by DistrictController when M48 completes. Examines the save:
#   - ending_path flag (set by M47 route: vane vs theo)
#   - Exposure tier
#   - Ledger execute/spare branches (M07 Diego, M47 Theo)
#   - M38 Nina outcome
# Then transitions to the matching ending scene.
extends Node

const ENDING_SCENES := {
	"CLEAN_HANDS":      "res://scenes/endings/EndingCLEAN_HANDS.tscn",
	"IRON_HAND":        "res://scenes/endings/EndingIRON_HAND.tscn",
	"BURN_IT_DOWN":     "res://scenes/endings/EndingBURN_IT_DOWN.tscn",
	"HIDDEN_DEBT_PAID": "res://scenes/endings/EndingHIDDEN_DEBT_PAID.tscn",
}

func select_and_play() -> void:
	var ending := _choose_ending()
	print("[ENDING SELECTOR] chosen: ", ending)
	Events.notification_shown.emit("ENDING · %s" % ending)
	GameState.request_scene(ENDING_SCENES[ending])

func _choose_ending() -> String:
	var st := SaveService.get_state()
	var flags: Dictionary = st.get("flags", {})
	var exposure: int = st.get("exposure", 0)
	var campaign: Dictionary = st.get("campaign", {})
	# M47 route determines the primary axis
	var m47_route: String = flags.get("m47_route", "vane")   # "vane" or "theo"
	# Theo route → Hidden Debt Paid (forgive) or Iron Hand (execute Theo)
	if m47_route == "theo":
		if flags.get("m47_theo_execute", false):
			return "IRON_HAND"
		return "HIDDEN_DEBT_PAID"
	# Vane route → determine by Exposure + execute branches
	var executed_diego: bool = flags.get("m07_diego_executed", false)
	var nina_betrayed: bool = flags.get("m38_nina_lost", true)   # default: Blue Ledger lost
	# Burn It Down: max Exposure (published the ledger)
	if exposure >= 80:
		return "BURN_IT_DOWN"
	# Iron Hand: executed Diego OR high body count
	if executed_diego or flags.get("iron_hand_path", false):
		return "IRON_HAND"
	# Clean Hands: low Exposure, Diego spared, minimal violence
	return "CLEAN_HANDS"
