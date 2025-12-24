import sys
import random
import math
from functools import cmp_to_key

def play_match(player1, player2):
    while True:
        winner_index = input("(1) {} or (2) {}: ".format(player1, player2))
        if winner_index == "1":
            return player1
        elif winner_index == "2":
            return player2

def play_match_with_tie(player1, player2):
    while True:
        winner_index = input("(1) {} or (2) {} or (3) TIE: ".format(player1, player2))
        if winner_index == "1":
            return player1
        elif winner_index == "2":
            return player2
        elif winner_index == "3":
            return "TIE"


def compare_swiss_players(player1, player2):
    if player1["points"] > player2["points"]:
        return -1
    elif player1["points"] < player2["points"]:
        return 1
    if player1["OMW"] > player2["OMW"]:
        return -1
    elif player1["OMW"] < player2["OMW"]:
        return 1
    return -1


def generate_pairs(swiss_players, played_pairs):
    pairs, status = generate_pairs_r(swiss_players, played_pairs)
    if not status:
        print("Generating pairs failed!")
        exit(1)
    return pairs

def generate_pairs_r(swiss_players, played_pairs):
    pairs = []
    if len(swiss_players) == 0:
        return [], True
    for i in range(len(swiss_players)):
        for j in range(i + 1, len(swiss_players)):
            if swiss_players[i]["name"] not in played_pairs[swiss_players[j]["name"]]:
                new_swiss_players = []
                for k in range(len(swiss_players)):
                    if k != i and k != j:
                        new_swiss_players.append(swiss_players[k])
                pairs = [(swiss_players[i]["name"], swiss_players[j]["name"])]
                next_pairs, legal_pairs = generate_pairs_r(new_swiss_players, played_pairs)
                if legal_pairs:
                    pairs.extend(next_pairs)
                    return pairs, True
    return [], False


def run_elimination_tournament_round(players):
    new_players = []
    while len(players) > 0:
        player1 = players.pop(random.randrange(len(players)))
        player2 = players.pop(random.randrange(len(players)))
        winner = play_match(player1, player2)
        new_players.append(winner)
    random.shuffle(new_players)
    return new_players


def read_players_from_file(file_name):
    players = []
    players_file = open(file_name, encoding = "utf-8")
    for line in players_file:
        players.append(line.strip())
    return players


if len(sys.argv) < 3 or (sys.argv[-1] != "y" and sys.argv[-1] != "n"):
    print("Program format: python tournament.py file.txt file.txt ... (y/n)")
    exit(1)

players = []
for i in range(1, len(sys.argv) - 1):
    players.extend(read_players_from_file(sys.argv[i]))

if len(players) < 4:
    print("Too few competitors ({})!".format(len(players)))
    exit(1)

random.shuffle(players)

playing_swiss = sys.argv[-1]

remaining_players = []

if playing_swiss == "y":
    swiss_rounds = math.ceil(math.log2(len(players)))
    print("{} competitors, {} swiss rounds". format(len(players), swiss_rounds))
    print("")

    swiss_players = []
    max_player_name = 6
    for player in players:
        if len(player) > max_player_name:
            max_player_name = len(player)
        swiss_players.append({"name" : player, "points" : 0, "OMW" : 0, "opponents" : [], "wins" : 0, "losses" : 0, "ties" : 0})
    
    random.shuffle(swiss_players)

    if len(swiss_players) % 2 == 1:
        swiss_players.append({"name" : "BYE", "points" : 0, "OMW" : 0, "opponents" : [], "wins" : 0, "losses" : 0, "ties" : 0})

    played_pairs = {}
    for player in swiss_players:
        played_pairs[player["name"]] = []

    for round in range(swiss_rounds):
        print("Round {}:".format(round + 1))

        pairs = generate_pairs(swiss_players, played_pairs)

        for pair in pairs:
            player1 = pair[0]
            player2 = pair[1]
            if player1 == "BYE" or player2 == "BYE":
                winner = player1
                if player1 == "BYE":
                    winner = player2
                for i in range(len(swiss_players)):
                    if swiss_players[i]["name"] == winner:
                        swiss_players[i]["points"] += 3
                        swiss_players[i]["wins"] += 1
                played_pairs[winner].append("BYE")
                played_pairs["BYE"].append(winner)
                print("{} won a bye!".format(winner))

            else:
                winner = play_match_with_tie(player1, player2)
                played_pairs[player1].append(player2)
                played_pairs[player2].append(player1)
                for i in range(len(swiss_players)):
                    if swiss_players[i]["name"] == player1:
                        swiss_players[i]["opponents"].append(player2)
                    elif swiss_players[i]["name"] == player2:
                        swiss_players[i]["opponents"].append(player1)

                if winner == "TIE":
                    for i in range(len(swiss_players)):
                        if swiss_players[i]["name"] == player1 or swiss_players[i]["name"] == player2:
                            swiss_players[i]["points"] += 1
                            swiss_players[i]["ties"] += 1

                else:
                    loser = player1
                    if winner == player1:
                        loser = player2

                    for i in range(len(swiss_players)):
                        if swiss_players[i]["name"] == winner:
                            swiss_players[i]["points"] += 3
                            swiss_players[i]["wins"] += 1
                        elif swiss_players[i]["name"] == loser:
                            swiss_players[i]["losses"] += 1

        max_points = (round + 1) * 3
        for i in range(len(swiss_players)):
            omw = 0
            if len(swiss_players[i]["opponents"]) > 0:
                for j in range(len(swiss_players)):
                    if swiss_players[j]["name"] in swiss_players[i]["opponents"]:
                        omw += swiss_players[j]["points"] / max_points
                omw /= len(swiss_players[i]["opponents"])
            swiss_players[i]["OMW"] = omw

        swiss_players = sorted(swiss_players, key = cmp_to_key(compare_swiss_players))
        print("\nStandings after round {}".format(round + 1))
        print("{:^{}}|{:^6}|{:^6}|{:^6}|{:^6}|{:^6}".format("Player", max_player_name, "Points", "OMW", "Wins", "Losses", "Ties"))
        print("-" * max_player_name + ("+" + "-" * 6) * 5)
        for player in swiss_players:
            if player["name"] != "BYE":
                print("{:{}}|{:>6}|{:>5.1f}%|{:>6}|{:>6}|{:>6}".format(player["name"], max_player_name, player["points"], player["OMW"] * 100,
                                                                       player["wins"], player["losses"], player["ties"]))

        print("")

    top_count = 2 ** (swiss_rounds - 1)
    for i in range(top_count):
        remaining_players.append(swiss_players[i]["name"])

else:
    top_count = 2 ** math.floor(math.log2(len(players)))
    print("Eliminating to {} competitors:".format(top_count))

    to_be_eliminated = len(players) - top_count
    for i in range(to_be_eliminated):
        player1 = players.pop(random.randrange(len(players)))
        player2 = players.pop(random.randrange(len(players)))
        winner = play_match(player1, player2)
        remaining_players.append(winner)

    print("Eliminations done!\n")

    for player in players:
        remaining_players.append(player)

print("Top {}:".format(len(remaining_players)))
for player in remaining_players:
    print(player)
print("")

round_iteration = 1
while len(remaining_players) > 1:
    if len(remaining_players) == 2:
        print("Finals:")
    elif len(remaining_players) == 4:
        print("Semifinals:")
    elif len(remaining_players) == 8:
        print("Quarterfinals:")
    else:
        print("Round {}:".format(round_iteration))
    remaining_players = run_elimination_tournament_round(remaining_players)
    print("")
    round_iteration += 1

print("Winner: {}!".format(remaining_players[0]))
