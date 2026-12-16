from otree.api import *

doc = """
welcome
"""


class C(BaseConstants):
    NAME_IN_URL = 'welcome'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    terminal = models.IntegerField(
        label="Please enter the terminal number.",
    )
    consent = models.BooleanField(
        label="",
        choices=[
            [True, "I have read the above information and agree to participate in this research."],
            [False, "I do not want to participate in this research."],
        ],
    )
    redo = models.BooleanField(
        initial=False,
    )
    force_end = models.BooleanField(
        initial=False,
    )


def active(player: Player):
    return not player.participant.vars.get('force_end', False)


# PAGES
class TerminalNumber(Page):
    form_model = 'player'
    form_fields = ['terminal']

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.participant.label = str(player.terminal)


class Consent(Page):
    form_model = 'player'
    form_fields = ['consent', 'redo', 'force_end']

    @staticmethod
    def vars_for_template(player):
        return dict(
            participation_fee=int(player.session.config['participation_fee'])
        )

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.redo = not player.consent

        if player.force_end:
            player.participant.vars['force_end'] = True


class NoConsent(Page):
    @staticmethod
    def is_displayed(player):
        return (
            player.redo
            and active(player)
        )


class Consent2(Page):
    form_model = 'player'
    form_fields = ['consent', 'force_end']

    @staticmethod
    def vars_for_template(player):
        return dict(
            participation_fee=int(player.session.config['participation_fee'])
        )

    @staticmethod
    def before_next_page(player, timeout_happened):
        if player.force_end:
            player.participant.vars['force_end'] = True

    @staticmethod
    def is_displayed(player):
        return (
            player.redo
            and active(player)
        )


class NoConsent2(Page):
    @staticmethod
    def is_displayed(player):
        return (
            player.redo
            and not player.force_end
        )


class ConsentWaitPage(WaitPage):
    wait_for_all_groups = True

    @staticmethod
    def is_displayed(player):
        return active(player)


page_sequence = [TerminalNumber, Consent, NoConsent, Consent2, ConsentWaitPage]