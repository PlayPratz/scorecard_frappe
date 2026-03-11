# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe

# All the code in this file is about importing data from cricsheet jsons


@frappe.whitelist()
def add_match(meta, info, innings, description):

    # Create classification
    # The type of match this data file refers to. Currently the possible values are Test, ODI, T20, IT20 (International T20), ODM (One-day match) or MDM (multi-day match).
    if (info["match_type"] == "T20" and info["team_type"] == "international") or info[
        "match_type"
    ] == "IT20":
        classification = "T20I"
    else:
        frappe.throw("Classification is not T20!")

    # Create venue
    venue_id_list = frappe.get_list(
        "Venue",
        filters={
            "venue_name": info["venue"],
        },
        pluck="name",
    )
    if not venue_id_list:
        venue = frappe.get_doc({"doctype": "Venue", "venue_name": info["venue"]})
        venue.insert()
        venue_id_list.append(venue.name)
    venue_id = venue_id_list[0]

    starts_at = frappe.utils.getdate(info["dates"][0])

    cricsheet_team_1 = info["teams"][0]
    cricsheet_team_2 = info["teams"][1]

    team_1 = create_or_return_team(cricsheet_team_1)
    team_2 = create_or_return_team(cricsheet_team_2)

    team_map = {cricsheet_team_1: team_1, cricsheet_team_2: team_2}

    fixture = frappe.get_doc(
        {
            "doctype": "Fixture",
            "description": description,
            "classification": classification,
            "venue": venue_id,
            "starts_at": starts_at,
            "team_1": team_1,
            "team_2": team_2,
            "overs_per_innings": 20,
        }
    )
    fixture.insert()

    toss_winner = team_map[info["toss"]["winner"]]
    toss_elected_to = info["toss"]["decision"].capitalize()

    if info["outcome"]["by"]["runs"]:
        result_type = "Win by Runs"
        margin_of_victory = info["outcome"]["by"]["runs"]
    elif info["outcome"]["by"]["wickets"]:
        result_type = "Win by Wickets"
        margin_of_victory = info["outcome"]["by"]["wickets"]

    result_winner = team_map[info["outcome"]["winner"]]
    if result_winner == team_1:
        result_loser = team_2
    elif result_winner == team_2:
        result_loser = team_1

    player_map = {}

    for p in info["players"][cricsheet_team_1] + info["players"][cricsheet_team_2]:
        player_map[p] = create_or_return_player(p)

    player_of_the_match = player_map[info["player_of_match"][0]]

    match = frappe.get_doc(
        {
            "doctype": "Match",
            "fixture": fixture.name,
            "toss_winner": toss_winner,
            "toss_elected_to": toss_elected_to,
            "result_type": result_type,
            "margin_of_victory": margin_of_victory,
            "result_winner": result_winner,
            "result_loser": result_loser,
            "player_of_the_match": player_of_the_match,
        }
    )

    for p in info["players"][cricsheet_team_1]:
        match.append("lineup_1", {"player": player_map[p]})

    for p in info["players"][cricsheet_team_2]:
        match.append("lineup_2", {"player": player_map[p]})

    match.insert()

    for index, ing in enumerate(innings):
        batting_team = team_map[ing["team"]]
        bowling_team = team_1 if team_2 == batting_team else team_2

        create_innings(
            match.name, ing, index + 1, batting_team, bowling_team, player_map
        )

    return match


def create_or_return_team(team_name):
    db_team_list = frappe.get_list(
        "Team", filters={"team_name": team_name}, pluck="name"
    )
    if db_team_list:
        return db_team_list[0]

    new_team = frappe.get_doc(
        {"doctype": "Team", "team_name": team_name, "code": team_name[:3].upper()}
    )
    new_team.insert()
    return new_team.name


def create_or_return_player(cricsheet_name):
    db_player_list = frappe.get_list(
        "Player", filters={"cricsheet_name": cricsheet_name}, pluck="name"
    )
    if db_player_list:
        return db_player_list[0]

    new_player = frappe.get_doc(
        {
            "doctype": "Player",
            "player_name": cricsheet_name,
            "short_name": cricsheet_name.split()[-1],
            "cricsheet_name": cricsheet_name,
        }
    )
    new_player.insert()
    return new_player.name


def create_innings(
    match_id, ing_dict, innings_number, batting_team, bowling_team, player_map
):

    if "target" in ing_dict:
        target = ing_dict["target"]["runs"]
    else:
        target = None

    innings = frappe.get_doc(
        {
            "doctype": "Innings",
            "match": match_id,
            "innings_number": innings_number,
            "batting_team": batting_team,
            "bowling_team": bowling_team,
            "target": target,
        }
    )

    innings.insert()

    batting_pos = 1

    for ov in ing_dict["overs"]:
        over = frappe.get_doc(
            {
                "doctype": "Over",
                "innings": innings.name,
                "over_number": ov["over"] + 1,
            }
        )
        over.insert()

        for delivery in ov["deliveries"]:
            bowler = player_map[delivery["bowler"]]
            batter = player_map[delivery["batter"]]
            non_striker = player_map[delivery["non_striker"]]

            if not over.bowlers or over.bowlers[-1] != bowler:
                innings.reload()
                innings.bowler_score = create_or_return_score(
                    "Bowler Score", innings, bowler
                )
                innings.save()

                over.reload()
                over.append("bowlers", {"bowler": bowler})
                over.save()

            batter_score_id = create_or_return_score(
                "Batter Score", innings, batter, batting_pos
            )

            if (
                frappe.get_value("Batter Score", batter_score_id, "position")
                == batting_pos
            ):
                batting_pos += 1

            runs_scored = delivery["runs"]["total"] - delivery["runs"]["extras"]

            if "extras" in delivery:
                e = delivery["extras"]
                if "wides" in e:
                    runs_scored += e["wides"] - 1
                    bowling_extra = "Wide"
                if "noballs" in e:
                    bowling_extra = "No Ball"

                if "byes" in e:
                    runs_scored += e["byes"]
                    batting_extra = "Bye"
                elif "legbyes" in e:
                    runs_scored += e["legbyes"]
                    batting_extra = "Leg Bye"
            else:
                bowling_extra = ""
                batting_extra = ""

            wicket = ""

            if "wickets" in delivery:
                w = delivery["wickets"][0]

                wicket_batter = player_map[w["player_out"]]

                fielder_substitute = False

                def get_fielder(wmap):
                    cricsheet_name = wmap["fielders"][0]["name"]
                    if cricsheet_name not in player_map:
                        # Substitute
                        fielder_substitute = True
                        fielder = create_or_return_player(cricsheet_name)
                        player_map[cricsheet_name] = fielder

                    return player_map[cricsheet_name]

                match w["kind"]:
                    case "bowled":
                        wicket_type = "Bowled"
                        wicket_bowler = bowler
                    case "lbw":
                        wicket_type = "LBW"
                        wicket_bowler = bowler
                    case "hit wicket":
                        wicket_type = "Hit Wicket"
                        wicket_bowler = bowler
                    case "caught and bowled":
                        wicket_type = "Caught And Bowled"
                        wicket_bowler = bowler
                    case "caught":
                        wicket_type = "Caught"
                        wicket_bowler = bowler
                        wicket_fielder = get_fielder(w)
                    case "stumped":
                        wicket_type = "Stumped"
                        wicket_bowler = bowler
                        wicket_fielder = get_fielder(w)
                    case "run out":
                        wicket_type = "Run Out"
                        wicket_fielder = get_fielder(w)
                    case "obstructing the field":
                        wicket_type = "Obstructing The Field"
                    case "handled the ball":
                        wicket_type = "Obstructing The Field"
                    case "hit the ball twice":
                        wicket_type = "Hit The Ball Twice"
                    case "timed out":
                        wicket_type = "Timed Out"
                    case "retired hurt":
                        wicket_type = "Retired Not Out"
                    case "retired":
                        wicket_type = "Retired Out"

                innings.reload()
                wicket = frappe.get_doc(
                    {
                        "doctype": "Wicket",
                        "innings": innings.name,
                        "type": wicket_type,
                        "batter": wicket_batter,
                        "bowler": wicket_bowler,
                        "fielder": wicket_fielder,
                        "fielder_substitute": fielder_substitute,
                    }
                )

                wicket.insert()

            ball = frappe.get_doc(
                {
                    "doctype": "Ball",
                    "innings": innings.name,
                    "over": over.name,
                    "bowler_score": innings.bowler_score,
                    "batter_score": batter_score_id,
                    "non_striker": non_striker,
                    "runs_scored": runs_scored,
                    "bowling_extra": bowling_extra,
                    "batting_extra": batting_extra,
                    "wicket": wicket.name if wicket else "",
                }
            )

            ball.insert()
            ball.submit()

    return


def create_or_return_score(doctype: str, innings, player, pos=0):
    db_score_list = frappe.get_list(
        doctype, filters={"player": player, "innings": innings.name}, pluck="name"
    )
    if db_score_list:
        return db_score_list[0]

    new_score = frappe.get_doc(
        {
            "doctype": doctype,
            "innings": innings.name,
            "player": player,
            "position": pos,
        }
    )

    new_score.insert()
    return new_score.name
