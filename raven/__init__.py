from otree.api import *
from otree.settings import DEBUG, LANGUAGE_CODE
from common.pages import TranslatedPage, LANGUAGE_MAP

doc = """
raven
"""


class C(BaseConstants):
    NAME_IN_URL = 'raven'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 18
    ANSWERS = [1] * 18


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    answer = models.IntegerField(
        choices=[1, 2, 3, 4, 5, 6, 7, 8],
        widget = widgets.RadioSelectHorizontal
    )

    raven_score = models.FloatField()

    force_end = models.BooleanField(
        initial=False
    )


# PAGES
class Welcome(Page):
    @staticmethod
    def is_displayed(player):
        # in Welcome
        return player.round_number == 1 and not player.participant.vars.get('force_end', False)

class Task(Page):
    form_model = 'player'
    form_fields = ['answer']

    @staticmethod
    def vars_for_template(player: Player):
        n = player.round_number
        return dict(
            question=f'raven/matrix{n}.png',
            options=[dict(value=i, image=f'raven/matrix{n}_option{i}.png') for i in range(1, 9)],
        )

    @staticmethod
    def before_next_page(player, timeout_happened):
        if player.round_number == C.NUM_ROUNDS:
            correct = sum(
                p.field_maybe_none('answer') == C.ANSWERS[p.round_number - 1]
                for p in player.in_all_rounds()
            )
            player.raven_score = round(correct / C.NUM_ROUNDS, 2)

    @staticmethod
    def is_displayed(player):
        return not player.participant.vars.get('force_end', False)


class RavenWaitPage(WaitPage):
    wait_for_all_groups = True

    @staticmethod
    def is_displayed(player):
        return player.round_number == C.NUM_ROUNDS and not player.participant.vars.get('force_end', False)


page_sequence = [Welcome, Task, RavenWaitPage]