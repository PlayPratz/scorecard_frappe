# Copyright (c) 2026, Pratik Nerurkar and contributors
# For license information, please see license.txt

import frappe
from datetime import datetime

# All the code in this file is a REST handler for cricsheet jsons


# @frappe.whitelist(methods=["POST"])
# def add_multiple(matches):
#     for m in matches:
#         add_match(m["meta"], m["info"], m["innings"])

#     return len(matches)


@frappe.whitelist(methods=["POST"])
def add_match(meta, info, innings):

    # Create classification
    # The type of match this data file refers to. Currently the possible values are Test, ODI, T20, IT20 (International T20), ODM (One-day match) or MDM (multi-day match).
    if (info["match_type"] == "T20" and info["team_type"] == "international") or info[
        "match_type"
    ] == "IT20":
        classification = "T20I"
    elif info["match_type"] == "ODM":
        classification = "List A"
    elif info["match_type"] == "MDM":
        classification = "FC"
    elif info["match_type"] == "T20":
        classification = "T20"
    elif info["match_type"] == "ODI":
        classification = "ODI"
    elif info["match_type"] == "Test":
        classification = "Test"
    else:
        frappe.throw("Classification is out of bounds!")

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

    match_number = ""
    tournament_group = ""
    description = ""

    if "event" in info:
        if "group" in info["event"]:
            tournament_group = info["event"]["group"]
        if "match_number" in info["event"]:
            match_number = info["event"]["match_number"]
        if "stage" in info["event"]:
            description = info["event"]["stage"]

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
            "balls_per_over": info["balls_per_over"],
            "match_number": match_number,
            "group_code": tournament_group,
        }
    )
    fixture.insert()

    toss_winner = team_map[info["toss"]["winner"]]
    toss_elected_to = info["toss"]["decision"].capitalize()

    if "runs" in info["outcome"]["by"]:
        result_type = "Win by Runs"
        margin_of_victory = info["outcome"]["by"]["runs"]
    elif "wickets" in info["outcome"]["by"]:
        result_type = "Win by Wickets"
        margin_of_victory = info["outcome"]["by"]["wickets"]

    winner = team_map[info["outcome"]["winner"]]
    if winner == team_1:
        loser = team_2
    elif winner == team_2:
        loser = team_1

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
            "winner": winner,
            "loser": loser,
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


def create_or_return_player(cricsheet_name, legacy_params=None):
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

    if legacy_params:
        new_player.batting_arm = "Right" if legacy_params["batArm"] == 1 else "Left"
        new_player.bowling_arm = "Right" if legacy_params["bowlArm"] == 1 else "Left"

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

    batter_score_map = {}
    bowler_score_map = {}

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

            # Get the bowler_score
            bowler = player_map[delivery["bowler"]]
            if bowler not in bowler_score_map:
                bowler_score_map[bowler] = create_or_return_score(
                    "Bowler Score", innings.name, bowler
                )

            innings.reload()
            innings.bowler_score = bowler_score_map[bowler]
            innings.save()

            # Get the batter_score
            batter = player_map[delivery["batter"]]
            if batter not in batter_score_map:
                batter_score_map[batter] = create_or_return_score(
                    "Batter Score", innings.name, batter, batting_pos
                )
            batter_score_id = batter_score_map[batter]

            # Increment current batting_pos
            # This could probably be done in the upper if condition, but haven't bothered trying
            if (
                frappe.get_value("Batter Score", batter_score_id, "position")
                == batting_pos
            ):
                batting_pos += 1

            # Non striker
            non_striker = player_map[delivery["non_striker"]]

            runs_scored = delivery["runs"]["total"] - delivery["runs"]["extras"]

            # Extras

            bowling_extra = ""
            batting_extra = ""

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

            wicket = ""

            if "wickets" in delivery:
                w = delivery["wickets"][0]

                wicket_batter = player_map[w["player_out"]]

                fielder_substitute = False

                def get_fielder(wmap):
                    if "fielders" not in wmap:
                        return ""
                    cricsheet_name = wmap["fielders"][0]["name"]
                    if cricsheet_name not in player_map:
                        # Substitute
                        fielder_substitute = True
                        if cricsheet_name not in player_map:
                            player_map[cricsheet_name] = create_or_return_player(
                                cricsheet_name
                            )

                    return player_map[cricsheet_name]

                wicket_fielder = ""
                wicket_bowler = ""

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


def create_or_return_score(doctype: str, innings_id: str, player_id: str, pos=0):
    db_score_list = frappe.get_list(
        doctype, filters={"player": player_id, "innings": innings_id}, pluck="name"
    )
    if db_score_list:
        return db_score_list[0]

    new_score = frappe.get_doc(
        {
            "doctype": doctype,
            "innings": innings_id,
            "player": player_id,
            "position": pos,
        }
    )

    new_score.insert()
    return new_score.name


@frappe.whitelist(methods=["POST"])
def add_legacy_matches(matches, players):
    result = []
    for m in matches:
        res = add_legacy_match(m, players)
        result.append(res)

    return result


def add_legacy_match(match, players):
    description = match["description"]
    home = match["home"]
    away = match["away"]
    maxOvers = match["maxOvers"]
    inningsList = match["inningsList"]
    toss = match["toss"]
    createdAt = match["createdAt"]

    starts_at = datetime.fromtimestamp(createdAt / (1000 * 1000))

    toss_elected_to = ""
    if toss["tossChoice"] == 0:
        toss_elected_to = "Bat"
    elif toss["tossChoice"] == 1:
        toss_elected_to = "Field"

    match = frappe.get_doc(
        {
            "doctype": "Match",
            "classification": "Casual",
            "title": description,
            "starts_at": starts_at,
            "overs_per_innings": maxOvers,
            # "toss_winner": toss_winner,
            "toss_elected_to": toss_elected_to,
        }
    )

    player_map = {}
    is_captain = True
    for p in home["squad"]:
        if p not in player_map:
            print(p)
            player_name = next(x for x in players if x["id"] == p)["name"]
            player = create_or_return_player(player_name)
            player_map[p] = player
        match.append("lineup_1", {"player": player_map[p], "is_captain": is_captain})
        is_captain = False

    is_captain = True
    for p in away["squad"]:
        if p not in player_map:
            player_name = next(x for x in players if x["id"] == p)["name"]
            player = create_or_return_player(player_name)
            player_map[p] = player
        match.append("lineup_2", {"player": player_map[p], "is_captain": is_captain})
        is_captain = False

    match.insert()

    for index, ing in enumerate(inningsList):

        target = ing["target"]

        innings = frappe.get_doc(
            {
                "doctype": "Innings",
                "match": match.name,
                "innings_number": index + 1,
                "target": target,
            }
        )

        innings.insert()

        # for p in ing["battingTeam"]["squad"]:
        #     if p not in player_map:
        #         player = create_or_return_player(p)
        #         player_map[p] = player

        # for p in ing["bowlingTeam"]["squad"]:
        #     if p not in player_map:
        #         player = create_or_return_player(p)
        #         player_map[p] = player

        batter_scores_map = {}
        for index, b in enumerate(ing["batters"]):
            batter_score_id = create_or_return_score(
                "Batter Score", innings.name, player_map[b], index + 1
            )
            batter_scores_map[b] = batter_score_id

        bowler_scores_map = {}
        for index, b in enumerate(ing["bowlers"]):
            bowler_score_id = create_or_return_score(
                "Bowler Score", innings.name, player_map[b]
            )
            bowler_scores_map[b] = bowler_score_id

        innings.reload()
        print("Bruh")
        print(batter_scores_map)
        innings.batter_1_score = batter_scores_map[ing["batter1"]]
        innings.batter_2_score = batter_scores_map[ing["batter2"]]
        innings.save()

        current_over = None

        for b in ing["balls"]:
            if not current_over or current_over.over_index != b["overIndex"]:
                current_over = frappe.get_doc(
                    {
                        "doctype": "Over",
                        "innings": innings.name,
                        "over_number": b["overIndex"] + 1,
                    }
                )

                current_over.insert()

            bowler_score_id = bowler_scores_map[b["bowler"]]
            innings.reload()
            innings.bowler_score = bowler_score_id
            innings.save()

            batter_score_id = batter_scores_map[b["batter"]]
            runs_scored = b["runsScored"]
            boundary = True if runs_scored == 4 or runs_scored == 6 else False

            bowling_extra = None
            if b["bowlingExtra"] == 0:
                bowling_extra = "Wide"
            elif b["bowlingExtra"] == 1:
                bowling_extra = "No Ball"

            batting_extra = None

            wicket = None
            if b["wicket"]:

                w = b["wicket"]

                wicket_type = ""
                wicket_bowler = ""
                wicket_fielder = ""
                wicket_batter = player_map[w["batter"]]

                match w["dismissal"]:
                    case 0:
                        wicket_type = "Bowled"
                        wicket_bowler = player_map[w["bowler"]]
                    case 1:
                        wicket_type = "LBW"
                        wicket_bowler = player_map[w["bowler"]]
                    case 2:
                        wicket_type = "Hit Wicket"
                        wicket_bowler = player_map[w["bowler"]]
                    case 3:
                        wicket_bowler = player_map[w["bowler"]]
                        wicket_fielder = player_map[w["fielder"]]
                        if wicket_bowler == wicket_fielder:
                            wicket_type = "Caught And Bowled"
                        else:
                            wicket_type = "Caught"
                    case 4:
                        wicket_type = "Stumped"
                        wicket_bowler = player_map[w["bowler"]]
                    case 5:
                        wicket_type = "Run Out"
                        wicket_fielder = player_map[w["fielder"]]
                    case 6:
                        wicket_type = "Retired Out"
                        wicket_fielder = player_map[w["fielder"]]

                innings.reload()
                wicket = frappe.get_doc(
                    {
                        "doctype": "Wicket",
                        "innings": innings.name,
                        "type": wicket_type,
                        "batter": wicket_batter,
                        "bowler": wicket_bowler,
                        "fielder": wicket_fielder,
                        "fielder_substitute": False,
                    }
                )

                wicket.insert()

            timestamp = datetime.fromtimestamp(b["timestamp"] / (1000 * 1000))

            ball = frappe.get_doc(
                {
                    "doctype": "Ball",
                    "innings": innings.name,
                    "over": current_over.name,
                    "bowler_score": bowler_score_id,
                    "batter_score": batter_score_id,
                    # "non_striker": non_striker,
                    "runs_scored": runs_scored,
                    "boundary": boundary,
                    "bowling_extra": bowling_extra,
                    "batting_extra": batting_extra,
                    "wicket": wicket.name if wicket else "",
                    "timestamp": timestamp,
                }
            )

            ball.insert()
            ball.submit()

    return match
