from otree.api import *

doc = """
goodbye
"""


class C(BaseConstants):
    NAME_IN_URL = 'goodbye'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1
    FIXED_FEE = 3
    POINTS_PER_EURO = 160
    RISK_ENDOWMENT = 100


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


def active(player: Player):
    return not player.participant.vars.get('force_end', False)


# PAGES
class Part3(Page):
    @staticmethod
    def is_displayed(player):
        return active(player)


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
        return active(player)


class Results(Page):
    @staticmethod
    def vars_for_template(player):
        pp, ps = player.participant, player.session
        v = pp.vars
        eur = lambda pts: pts.to_real_world_currency(ps)

        esit_default = round(ps.config['esit_fee'] / ps.config['real_world_currency_per_point'])  # 640
        esit = cu(v.get('esit_points', esit_default))
        raven = cu(v.get('raven_points', 0))
        crt = cu(v.get('crt_points', 0))
        risk = cu(v.get('risk_points', 0))
        part1 = esit + raven + crt + risk

        paid_market = ps.vars.get('pay_repetition', 1)
        market = cu(v.get(f'market{paid_market}_points', 0))

        show_up = cu(C.POINTS_PER_EURO * C.FIXED_FEE)
        risk_invest = v.get('risk_invest')
        total = show_up + part1 + market

        return dict(
            show_up_points=show_up, show_up_eur=eur(show_up),
            part1_points=part1, part1_eur=eur(part1),
            esit_points=esit, esit_eur=eur(esit),
            raven_num_correct=v.get('raven_num_correct', 0),
            raven_points=raven, raven_eur=eur(raven),
            crt_num_correct=v.get('crt_num_correct', 0),
            crt_points=crt, crt_eur=eur(crt),
            risk_done=risk_invest is not None,
            risk_invest=risk_invest,
            risk_kept=C.RISK_ENDOWMENT - (risk_invest or 0),
            risk_success=v.get('risk_success', False),
            risk_points=risk, risk_eur=eur(risk),
            paid_market=paid_market,
            market_points=market, market_eur=eur(market),
            total_points=total,
            total_eur=eur(total),
        )

    @staticmethod
    def is_displayed(player):
        return active(player)


class ThankYou(Page):
    @staticmethod
    def is_displayed(player):
        return active(player)


class Deactivated(Page):
    pass


page_sequence = [Part3, Questions, Results, ThankYou, Deactivated]