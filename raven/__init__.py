from otree.api import *

doc = """
raven
"""


class C(BaseConstants):
    NAME_IN_URL = 'raven'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    ANSWERS = [1] * 18
    POINTS_PER_CORRECT = 80


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    answer = models.IntegerField(
        choices=[1, 2, 3, 4, 5, 6, 7, 8],
        widget=widgets.RadioSelectHorizontal,
    )

    raven_score = models.FloatField()

    force_end = models.BooleanField(initial=False)


def active(player: Player):
    return not player.participant.vars.get('force_end', False)


# PAGES

class Welcome(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1 and active(player)


class Task(Page):
    form_model = 'player'
    form_fields = ['answer']

    @staticmethod
    def vars_for_template(player: Player):
        n = player.round_number

        return dict(
            question=f'raven/matrix{n}.png',
            options=[
                dict(
                    value=i,
                    image=f'raven/matrix{n}_option{i}.png',
                )
                for i in range(1, 9)
            ],
        )

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        if player.round_number == C.NUM_ROUNDS:
            correct = sum(
                p.field_maybe_none('answer') == C.ANSWERS[p.round_number - 1]
                for p in player.in_all_rounds()
            )
            player.raven_score = round(correct / C.NUM_ROUNDS, 2)

    @staticmethod
    def is_displayed(player: Player):
        return active(player)


class RavenWaitPage(WaitPage):
    wait_for_all_groups = True

    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == C.NUM_ROUNDS and active(player)

    @staticmethod
    def after_all_players_arrive(subsession: Subsession):
        for player in subsession.get_players():
            if not active(player):
                continue
            correct = sum(
                p.field_maybe_none('answer') == C.ANSWERS[p.round_number - 1]
                for p in player.in_all_rounds()
            )
            points = correct * C.POINTS_PER_CORRECT
            player.raven_score = round(correct / C.NUM_ROUNDS, 2)
            player.payoff = points
            player.participant.vars['raven_num_correct'] = correct
            player.participant.vars['raven_points'] = points


page_sequence = [Welcome, Task, RavenWaitPage,]