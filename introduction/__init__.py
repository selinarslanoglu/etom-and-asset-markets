from otree.api import *

doc = """
introduction
"""


class C(BaseConstants):
    NAME_IN_URL = 'introduction'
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
class Instructions(Page):
    form_model = 'player'
    form_fields = ['force_end']

    @staticmethod
    def before_next_page(player, timeout_happened):
        if player.force_end:
            player.participant.vars['force_end'] = True

    @staticmethod
    def is_displayed(player):
        return not player.participant.vars.get('force_end', False)


class InstructionsWaitPage(WaitPage):
    wait_for_all_groups = True

    @staticmethod
    def is_displayed(player):
        return not player.participant.vars.get('force_end', False)


page_sequence = [Instructions, InstructionsWaitPage]
