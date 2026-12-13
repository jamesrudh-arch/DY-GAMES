extends Node
# Bus.gd — Global event bus for LEVERAGE: CINDER CITY
# Autoload singleton. Decouples emitters from listeners.

# Boot / sequence
signal boot_completed
signal studio_ident_completed
signal title_sequence_completed
signal opening_cinematic_completed
signal mission_started(mission_id: String)
signal mission_completed(mission_id: String)
signal mission_failed(mission_id: String)

# Gameplay
signal player_damaged(amount: float)
signal player_healed(amount: float)
signal player_died
signal enemy_damaged(enemy_id: String, amount: float)
signal enemy_died(enemy_id: String)
signal evidence_collected(evidence_id: String)
signal ledger_updated
signal phone_call_started(contact_id: String)
signal phone_call_ended

# UI
signal ui_show_screen(screen_name: String)
signal ui_hide_screen(screen_name: String)
signal interaction_prompt_shown(text: String)
signal interaction_prompt_hidden
