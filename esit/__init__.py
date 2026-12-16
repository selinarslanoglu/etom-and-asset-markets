from otree.api import *

doc = """
esit
"""


class C(BaseConstants):
    NAME_IN_URL = 'esit'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    force_end = models.BooleanField(
        initial= False
    )


# PAGES
class Welcome(Page):
    @staticmethod
    def is_displayed(player):
        return not player.participant.vars.get('force_end', False)


class Task(Page):
    @staticmethod
    def is_displayed(player):
        return not player.participant.vars.get('force_end', False)


class ESITWaitPage(WaitPage):
    wait_for_all_groups = True

    @staticmethod
    def is_displayed(player):
        return not player.participant.vars.get('force_end', False)


page_sequence = [Welcome, Task, ESITWaitPage]
