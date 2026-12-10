# Events.gd — Autoload singleton (event bus)
# LEVERAGE: CINDER CITY · D'YOUNGS GAMES
# Decoupled event contract per V10 §3.2 (Event Envelope). Emitters fire signals;
# services and UI subscribe. No cross-service direct calls for transient events.
extends Node
signal save_committed(slot: String)
signal save_loaded(slot: String)
signal ledger_entry_added(id: String, kind: String)
signal ledger_entry_removed(id: String)
signal heat_changed(district: String, value: int)
signal exposure_changed(value: int)
signal open_line_call_started(contact: String)
signal open_line_call_ended(contact: String)
signal open_line_message_received(contact: String, body: String)
signal mission_started(mission_id: String)
signal mission_objective_completed(mission_id: String, objective_id: String)
signal mission_objective_failed(mission_id: String, objective_id: String)
signal mission_completed(mission_id: String)
signal mission_failed(mission_id: String)
signal boss_defeated(boss_id: String)            # §10.5 permanent consequence
signal cornered_fury_triggered
signal cornered_fury_ended
signal leverage_strike_available(strike_id: String)
signal leverage_strike_executed(strike_id: String)
signal hud_deception_active(active: bool)        # §10.6 M38 unreliable HUD
signal dialogue_line(speaker: String, body: String)
signal subtitle_shown(text: String)
signal scene_transition_requested(scene_path: String)
signal notification_shown(text: String)
signal player_health_changed(value: float, max_value: float)
