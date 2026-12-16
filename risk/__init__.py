from otree.api import *
import random

doc = """
esit
"""


class C(BaseConstants):
    NAME_IN_URL = 'esit'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    ENDOWMENT = 100
    MULTIPLIER = 2.5
    P_SUCCESS = 1 / 3


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    invest = models.IntegerField(min=0, max=C.ENDOWMENT)
    success = models.BooleanField()
    risk_payoff = models.FloatField()
    force_end = models.BooleanField(initial= False)


# PAGES
class Task(Page):
    form_model = 'player'
    form_fields = ['invest']

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.success = random.random() < C.P_SUCCESS
        kept = C.ENDOWMENT - player.invest
        if player.success:
            player.risk_payoff = kept + C.MULTIPLIER * player.invest
        else:
            player.risk_payoff = kept
        player.participant.vars['risk_points'] = player.risk_payoff

    @staticmethod
    def is_displayed(player):
        return not player.participant.vars.get('force_end', False)


class RiskWaitPage(WaitPage):
    wait_for_all_groups = True

    @staticmethod
    def is_displayed(player):
        return not player.participant.vars.get('force_end', False)


page_sequence = [Task, RiskWaitPage]
