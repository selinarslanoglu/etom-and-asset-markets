from otree.api import *

doc = """
crt
"""


class C(BaseConstants):
    NAME_IN_URL = 'crt'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    POINTS_PER_CORRECT = 80


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    crt1 = models.FloatField(
        label="A bat and a ball cost $1.10 in total. The bat costs $1.00 more than the ball. How much does the ball cost?"
    )

    crt2 = models.IntegerField(
        min=0,
        max=500,
        label="If it takes 5 machines 5 minutes to make 5 widgets, how long would it take 100 machines to make 100 widgets?"
    )

    crt3 = models.IntegerField(
        min=0,
        max=100,
        label="In a lake, there is a patch of lily pads. Every day, the patch doubles in size. If it takes 48 days for the patch to cover the entire lake, how long would it take for the patch to cover half of the lake?"
    )

    crt4 = models.IntegerField(
        min=0,
        max=100,
        label="If John can drink one barrel of water in 6 days, and Mary can drink one barrel of water in 12 days, how long would it take them to drink one barrel of water together?"
    )

    crt5 = models.IntegerField(
        min=0,
        max=500,
        label="Jerry received both the 15th highest and the 15th lowest mark in the class. How many students are in the class?"
    )

    crt6 = models.IntegerField(
        min=-500,
        max=500,
        label="A man buys a pig for $60, sells it for $70, buys it back for $80, and sells it finally for $90. How much has he made?"
    )

    crt7 = models.StringField(
        choices=[
            ['a', 'broken even in the stock market'],
            ['b', 'is ahead of where he began'],
            ['c', 'has lost money'],
        ],
        widget=widgets.RadioSelect,
        label="Simon decided to invest $8,000 in the stock market one day early in 2008. Six months after he invested, on July 17, the stocks he had purchased were down 50%. Fortunately for Simon, from July 17 to October 17, the stocks he had purchased went up 75%. At this point, Simon has:"
    )

    crt_score = models.FloatField()

    force_end = models.BooleanField(
        initial=False
    )


def active(player: Player):
    return not player.participant.vars.get('force_end', False)


# PAGES
class Welcome(Page):
    @staticmethod
    def is_displayed(player):
        return active(player)


class Task(Page):
    form_model = 'player'
    form_fields = ['crt1', 'crt2', 'crt3', 'crt4', 'crt5', 'crt6', 'crt7']

    @staticmethod
    def before_next_page(player, timeout_happened):
        num_correct = sum([
            player.crt1 == 0.05,
            player.crt2 == 5,
            player.crt3 == 47,
            player.crt4 == 4,
            player.crt5 == 29,
            player.crt6 == 20,
            player.crt7 == 'c',
        ])
        player.crt_score = round(num_correct / 7, 2)

        points = num_correct * C.POINTS_PER_CORRECT
        player.payoff = points
        player.participant.vars['crt_num_correct'] = num_correct
        player.participant.vars['crt_points'] = points

    @staticmethod
    def is_displayed(player):
        return active(player)


class CRTWaitPage(WaitPage):
    wait_for_all_groups = True

    @staticmethod
    def is_displayed(player):
        return active(player)


page_sequence = [Welcome, Task, CRTWaitPage]
