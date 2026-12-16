from otree.api import *

doc = """
questionnaire
"""


class C(BaseConstants):
    NAME_IN_URL = 'questionnaire'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    FIXED_FEE = 3


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    gender = models.StringField(
        label='How do you identify yourself?',
        choices=['woman', 'man', 'non-binary', 'other', 'prefer-not-to-say'],
        widget=widgets.RadioSelect,
        initial=''
    )
    other_gender = models.StringField(blank=True)
    major = models.StringField(
        label='What is your major field of study?',
        choices=['economics-or-business', 'psychology', 'law', 'other', 'not-a-student', 'prefer-not-to-say'],
        widget=widgets.RadioSelect,
        initial=''
    )
    other_major = models.StringField(blank=True)

class Part4(Page):
    @staticmethod
    def is_displayed(player):
        return (
            not player.participant.vars.get('force_end', False)
        )


class Questions(Page):
    form_model = 'player'
    form_fields = ['gender', 'other_gender', 'major', 'other_major']

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        if player.gender != 'other':
            player.other_gender = ''
        if player.major != 'other':
            player.other_major = ''

    @staticmethod
    def is_displayed(player):
        return (
            not player.participant.vars.get('force_end', False)
        )


class ThankYou(Page):
    @staticmethod
    def is_displayed(player):
        return (
                not player.participant.vars.get('force_end', False)
        )


class Deactivated(Page):
    pass


page_sequence = [Part4, Questions, ThankYou, Deactivated]