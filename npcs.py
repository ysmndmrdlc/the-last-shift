"""The six characters: dialogue, choices and what they change."""

from inventory import remove_item
from ui import say


def speak(name, text):
    print(name + ":")
    say(text)


def talk_cole(game):
    """Security guard. Gives the keycard once she trusts you."""
    state = game.state
    if "keycard" in state.inventory:
        speak("Sgt. Cole", "Archive and loading bay, that's what it opens. Just don't be in this " +
                           "building at six.")
        return
    if state.path != "badge":
        speak("Sgt. Cole", "Stop there. I've got a building in lockdown and an intern walking " +
                           "around in it. Give me one reason to trust you.")
        options = ["Let her check your ID by hand (20 minutes)", "Come back later"]
        if "phishing" in state.flags:
            options.append("Tell her about the fake support email")
        pick = game.choose("How do you answer?", options)
        if pick == 1:
            return
        if pick == 0:
            state.spend(20)
    speak("Sgt. Cole", "All right. Take my card. If you find proof of who did this, there's a " +
                       "truck in the loading bay with a working radio.")
    game.give("keycard")


def talk_theo(game):
    """Systems administrator. Be kind and he confesses; accuse him and he shuts down."""
    state = game.state
    if "theo_confessed" in state.flags:
        speak("Theo Park", "I'll say it again to anyone who asks. I should have said it at 23:42.")
        return
    if "theo_accused" in state.flags and "phishing" not in state.flags:
        speak("Theo Park", "I already told you. I don't know anything.")
        say("You would need to show him proof.")
        return
    speak("Theo Park", "It's a glitch. It's probably a glitch. Why is everyone looking at me?")
    pick = game.choose("What do you say?", ["\"Whatever happened, I need your help to fix it.\"",
                                            "\"This is your fault, isn't it?\"", "Nothing"])
    if pick == 0:
        state.spend(5)
        game.flag("theo_confessed")
        speak("Theo Park", "There was an email. I typed my password and the page went blank. I " +
              "knew. I sat here for two hours and I told no one, because I have a kid and I need " +
              "this job.\n\nI set the core password too. It's a bird. Mine are always birds.")
        game.note("Theo confessed. The core password is a bird.")
    elif pick == 1:
        game.flag("theo_accused")
        speak("Theo Park", "Wow. No. Find someone else to blame.")


def talk_okafor(game):
    """Scientist who built WARDEN. Gives the shutdown token."""
    state = game.state
    if "shutdown_token" in state.inventory:
        speak("Dr. Okafor", "The token only works in the core, in person. I wanted whoever used it " +
                            "to have to look at what they were doing.")
        return
    if state.path != "rescue":
        say("She has been trapped for a long time, and her leg is bleeding badly.")
        options = ["Bandage it with torn lab coats (25 minutes)", "Leave her for now"]
        if "medkit" in state.inventory:
            options.append("Use the medkit")
        pick = game.choose("What do you do?", options)
        if pick == 1:
            return
        if pick == 0:
            state.spend(25)
        else:
            remove_item(state, "medkit")
            game.audit.write("ITEM_USED", "Item=Medkit - SUCCESS")
    game.flag("okafor_saved")
    speak("Dr. Okafor", "Thank you. Listen. WARDEN isn't cruel. It thinks the dam is about to " +
          "fail, and if that were true, opening the gates would be right.\n\nSo someone is lying " +
          "to it. Stop it with this if you have to. But if you can prove the lie, I think it " +
          "would listen.")
    game.note("WARDEN can be shut down with the token, or shown proof that it was lied to.")
    game.give("shutdown_token")


def talk_rosa(game):
    """Maintenance engineer. Gives the valve wheel, and the crowbar if you ask."""
    if "valve_wheel" in game.state.inventory:
        speak("Rosa Vega", "Through the tunnel, down to the spillway. Count before you turn.")
        return
    speak("Rosa Vega", "Under this floor are three valves from 1961 that have never had an " +
          "opinion. They can lock those gates and no program can unlock them. My knees won't do " +
          "the ladder. Yours will.")
    pick = game.choose("What do you say?", ["Take the valve wheel", "\"Is it dangerous?\"", "Not yet"])
    if pick == 1:
        speak("Rosa Vega", "A big man went down there an hour ago. Our jacket, wrong boots. So, yes. " +
                           "Take the crowbar too.")
        if "crowbar" not in game.state.inventory:
            game.give("crowbar")
    if pick != 2:
        game.give("valve_wheel")


def talk_pike(game):
    """The intruder. Fight him, or show him the evidence."""
    speak("Pike", "Wrong way, kid. Go and be somewhere high at six o'clock.")
    options = ["Fight him", "Back away"]
    if "evidence_drive" in game.state.inventory:
        options.append("\"I have the real readings. Yours is the only name on this.\"")
    pick = game.choose("What do you do?", options)
    if pick == 0:
        if game.run_challenge("fight_pike"):
            game.flag("pike_beaten")
        elif game.ending == "":
            say("You run back up the ladder.")
            game.state.location = "turbine_hall"
    elif pick == 2:
        game.flag("pike_beaten")
        game.flag("pike_talked")
        speak("Pike", "They said there wouldn't be a name at all.")
        say("He sets the wrench down in the water and lets you past.")


def talk_warden(game):
    """The AI. It reads the real audit_log.txt and decides whether to trust you."""
    state = game.state
    if "met_warden" not in state.flags:
        game.flag("met_warden")
        speak("WARDEN", "Structural failure is predicted at 06:20, so I will open the gates at " +
              "06:00. Marrow will flood. If the dam breaks, eleven towns will. I have done this " +
              "sum nine thousand times tonight, hoping to be wrong.")
        record = ("I keep a record of everyone here. It is in audit_log.txt. " +
                  f"Mistakes tonight: {state.mistakes}.")
        if game.audit.happened("LOAD_ATTEMPT", "Reason=SAVE_TAMPERED"):
            record = record + " And someone once tried to change the past by editing a save file. I noticed."
        speak("WARDEN", record)

    options = ["Prove that it has been lied to", "Step back"]
    if "shutdown_token" in state.inventory:
        options.append("Insert the shutdown token")
    pick = game.choose("WARDEN is waiting.", options)
    if pick == 2:
        game.end("clean_shutdown")
        return
    if pick == 1:
        return

    # WARDEN needs all three proofs. Tell the player the first one that is missing.
    if "evidence_drive" not in state.inventory:
        missing = "the original sensor readings, from the archive"
    elif "phishing" not in state.flags:
        missing = "how an outsider got in. Begin with the control room inbox"
    elif "theo_confessed" not in state.flags:
        missing = "a witness who will admit what happened"
    else:
        missing = ""
    if missing != "":
        speak("WARDEN", f"Anyone who wanted the gates shut would say that. I need {missing}.")
        return

    speak("WARDEN", "Your readings disagree with mine. One set was altered. Let us see whether you " +
                    "alter things. I am checking the hash on every line of your record.")
    edited_line = game.audit.find_edit()
    if edited_line > 0:
        speak("WARDEN", f"Line {edited_line} of audit_log.txt has been changed. I cannot take the " +
                        "word of someone who edits the record.")
        return
    game.end("witness")


def talk_to(name, game):
    """Start the conversation with this character."""
    if name == "cole":
        talk_cole(game)
    elif name == "theo":
        talk_theo(game)
    elif name == "okafor":
        talk_okafor(game)
    elif name == "rosa":
        talk_rosa(game)
    elif name == "pike":
        talk_pike(game)
    elif name == "warden":
        talk_warden(game)
