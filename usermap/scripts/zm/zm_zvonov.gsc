#using scripts\codescripts\struct;

#using scripts\shared\array_shared;
#using scripts\shared\callbacks_shared;
#using scripts\shared\clientfield_shared;
#using scripts\shared\compass;
#using scripts\shared\exploder_shared;
#using scripts\shared\flag_shared;
#using scripts\shared\laststand_shared;
#using scripts\shared\math_shared;
#using scripts\shared\scene_shared;
#using scripts\shared\util_shared;

#insert scripts\shared\shared.gsh;
#insert scripts\shared\version.gsh;

#insert scripts\zm\_zm_utility.gsh;

#using scripts\zm\_load;
#using scripts\zm\_zm;
#using scripts\zm\_zm_audio;
#using scripts\zm\_zm_powerups;
#using scripts\zm\_zm_utility;
#using scripts\zm\_zm_weapons;
#using scripts\zm\_zm_zonemgr;

#using scripts\shared\ai\zombie_utility;

//Perks
#using scripts\zm\_zm_pack_a_punch;
#using scripts\zm\_zm_pack_a_punch_util;
#using scripts\zm\_zm_perk_additionalprimaryweapon;
#using scripts\zm\_zm_perk_doubletap2;
#using scripts\zm\_zm_perk_deadshot;
#using scripts\zm\_zm_perk_juggernaut;
#using scripts\zm\_zm_perk_quick_revive;
#using scripts\zm\_zm_perk_sleight_of_hand;
#using scripts\zm\_zm_perk_staminup;

//Powerups
#using scripts\zm\_zm_powerup_double_points;
#using scripts\zm\_zm_powerup_carpenter;
#using scripts\zm\_zm_powerup_fire_sale;
#using scripts\zm\_zm_powerup_free_perk;
#using scripts\zm\_zm_powerup_full_ammo;
#using scripts\zm\_zm_powerup_insta_kill;
#using scripts\zm\_zm_powerup_nuke;
//#using scripts\zm\_zm_powerup_weapon_minigun;

//Traps
#using scripts\zm\_zm_trap_electric;

#using scripts\zm\zm_usermap;

//*****************************************************************************
// MAIN
//*****************************************************************************

function main()
{
	level.dog_rounds_allowed = false; // Must be ABOVE zm_usermap::main(), which turns dog rounds on if this isn't set yet.
	zm_usermap::main();
	level.local_doors_stay_open = true; // Keep Crypt electric power gates permanently open once power is on.
	
	level._zombie_custom_add_weapons =&custom_add_weapons;
	
	//Setup the levels Zombie Zone Volumes
	level.zones = [];
	level.zone_manager_init_func =&usermap_test_zone_init;
	init_zones[0] = "start_zone";
	level thread zm_zonemgr::manage_zones( init_zones );

	level.pathdist_type = PATHDIST_ORIGINAL;

	level thread coop_starting_points();
	level thread drawbridge_chains();
}

// Solo keeps the stock 500 starting points; co-op starts every player at 0.
function coop_starting_points()
{
	level flag::wait_till( "initial_players_connected" );
	if ( !level flag::get( "solo_game" ) )
	{
		level.player_starting_points = 0;
		foreach ( player in GetPlayers() )
		{
			player.pers["score"] = 0;
			player.score = 0;
			player.score_total = 0;
		}
	}
}

// The chains only hang in the air once the drawbridge is down. It takes 2.2 seconds (tools/greybox.py).
function drawbridge_chains()
{
	chains = GetEntArray( "drawbridge_chains", "targetname" );
	foreach ( chain in chains )
	{
		chain NotSolid();
		chain Hide();
	}

	level waittill( "door_20_open" );
	wait 2.1;

	foreach ( chain in chains )
	{
		chain Show();
	}
}

function usermap_test_zone_init()
{
	level flag::init( "always_on" );
	level flag::set( "always_on" );

	// Opening each door connects the two areas on either side of it so zombies path across.
	zm_zonemgr::add_adjacent_zone( "start_zone", "south_bailey", "door_1_open" );
	zm_zonemgr::add_adjacent_zone( "start_zone", "east_bailey", "door_2_open" );
	zm_zonemgr::add_adjacent_zone( "start_zone", "west_bailey", "door_3_open" );
	zm_zonemgr::add_adjacent_zone( "start_zone", "north_bailey", "door_4_open" );
	zm_zonemgr::add_adjacent_zone( "start_zone", "keep_f2_zone", "door_5_open" );
	zm_zonemgr::add_adjacent_zone( "start_zone", "keep_f2_zone", "door_6_open" );
	zm_zonemgr::add_adjacent_zone( "keep_f2_zone", "keep_f3_zone", "door_7_open" );
	zm_zonemgr::add_adjacent_zone( "keep_f2_zone", "keep_f3_zone", "door_8_open" );
	zm_zonemgr::add_adjacent_zone( "south_bailey", "east_bailey", "door_9_open" );
	zm_zonemgr::add_adjacent_zone( "south_bailey", "forge_zone", "door_10_open" );
	zm_zonemgr::add_adjacent_zone( "west_bailey", "forge_zone", "door_11_open" );
	zm_zonemgr::add_adjacent_zone( "north_bailey", "crypt_zone", "door_12_open" );
	zm_zonemgr::add_adjacent_zone( "start_zone", "crypt_zone", "door_13_open" );
	zm_zonemgr::add_adjacent_zone( "north_bailey", "east_bailey", "door_14_open" );
	zm_zonemgr::add_adjacent_zone( "west_bailey", "north_bailey", "door_15_open" );
	zm_zonemgr::add_adjacent_zone( "north_bailey", "wall_zone", "door_16_open" );
	zm_zonemgr::add_adjacent_zone( "east_bailey", "wall_zone", "door_17_open" );
	zm_zonemgr::add_adjacent_zone( "south_bailey", "wall_zone", "door_18_open" );
	zm_zonemgr::add_adjacent_zone( "west_bailey", "wall_zone", "door_19_open" );
	zm_zonemgr::add_adjacent_zone( "south_bailey", "village_zone", "door_20_open" );
	zm_zonemgr::add_adjacent_zone( "village_zone", "wall_zone", "door_21_open" );
	zm_zonemgr::add_adjacent_zone( "north_bailey", "keep_f2_zone", "door_26_open" );
	zm_zonemgr::add_adjacent_zone( "keep_f2_zone", "wall_zone", "door_27_open" );
	zm_zonemgr::add_adjacent_zone( "keep_f2_zone", "wall_zone", "door_28_open" );
	zm_zonemgr::add_adjacent_zone( "forge_zone", "wall_zone", "door_29_open" );
}	

function custom_add_weapons()
{
	zm_weapons::load_weapon_spec_from_table("gamedata/weapons/zm/zm_levelcommon_weapons.csv", 1);
}

