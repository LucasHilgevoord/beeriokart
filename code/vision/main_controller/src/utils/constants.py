from enum import Enum

class KnownClients:
    Frontend = "Frontend"

class ServerMessages:
    gameSetup = 'game:setup'
    gameSetupComplete = 'game:setupComplete'
    gameStart ='game:start'
    gameUpdate = 'game:update'
    gameTrigger = 'game:trigger'
    socketStatus = 'socket:status'
    socketHeartbeat = 'socket:heartbeat'
    startCountdown = 'game:startCountdown'
    playerFinished = 'game:playerFinished'
    allPlayersFinished = 'game:allPlayersFinished'
    gameResetUI = 'game:gameResetUI'

class AudioSounds(Enum):
    countdown = 'countdown'
    race_start = 'race_start'
    finish = 'finish'
    final_lap = 'final_lap'
    itembox_hit = 'itembox_hit'
    boost = 'boost'
    banana_throw = 'banana_throw'
    itembox_raffle = 'itembox_raffle'

class AudioMusic(Enum):
    goldmine = 'goldmine'