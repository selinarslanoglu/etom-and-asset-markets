from otree.api import *
import random

doc = """
esit
"""


class C(BaseConstants):
    NAME_IN_URL = 'esit'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 36


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    force_end = models.BooleanField(initial=False)

    compq1 = models.IntegerField(label='')
    compq2 = models.IntegerField(label='')

    compq3 = models.IntegerField(
        label='',
        widget=widgets.RadioSelect,
        choices=[
            [1, 'Guessing which chart is from a receiving person who got a low offer.'],
            [2, 'Guessing which chart is from a receiving person who got a high offer.'],
            [3, 'Guessing which chart is from a proposing person who sent a low offer.'],
        ],
    )

    compq4 = models.IntegerField(
        label='',
        widget=widgets.RadioSelect,
        choices=[
            [1, 'The receiving person earned 11 euros and the other person earned 9 euros.'],
            [2, 'The receiving person earned 3 euros and the other person earned 17 euros.'],
            [3, 'None of them earned any money.'],
        ],
    )

    compq5 = models.IntegerField(
        label='',
        widget=widgets.RadioSelect,
        choices=[
            [1, 'The receiving person earned 11 euros and the other person earned 9 euros.'],
            [2, 'The receiving person earned 3 euros and the other person earned 17 euros.'],
            [3, 'None of them earned any money.'],
        ],
    )

    compq6 = models.IntegerField(
        label='',
        widget=widgets.RadioSelect,
        choices=[
            [1, 'The receiving person earned 11 euros and the other person earned 9 euros.'],
            [2, 'The receiving person earned 3 euros and the other person earned 17 euros.'],
            [3, 'None of them earned any money.'],
        ],
    )

    compq7 = models.IntegerField(
        label='',
        widget=widgets.RadioSelect,
        choices=[
            [1, 'Guessing which chart is from a receiving person who got a low offer and accepted it.'],
            [2, 'Guessing which chart is from a receiving person who got a low offer and rejected it.'],
            [3, 'Guessing which chart is from a receiving person who got a high offer and accepted it.'],
        ],
    )

    compq8 = models.IntegerField(
        label='',
        widget=widgets.RadioSelect,
        choices=[
            [1, 'Charts are a mix of receiving persons who got a low offer and who got a high offer.'],
            [2, 'All charts are from receiving persons who got a high offer.'],
            [3, 'All charts are from receiving persons who got a low offer.'],
        ],
    )

    esitno = models.IntegerField()
    chooselow = models.IntegerField()  # 0 if high is chosen, 1 if low is chosen
    chooserej = models.IntegerField()  # 0 if accept is chosen, 1 if reject is chosen


def creating_session(subsession: Subsession):
    sc = subsession.session.config

    if C.NUM_ROUNDS != sc['num_hl'] + sc['num_ar']:
        raise ValueError(
            "C.NUM_ROUNDS must equal num_hl + num_ar in the session config."
        )

    if subsession.round_number == 1:
        for p in subsession.get_players():
            list_of_image_numbers_hl = [
                1, 2, 3, 5, 7, 9, 10, 11, 12,
                13, 15, 16, 17, 18, 19, 21, 22, 23,
            ]

            list_of_image_numbers_ar = [
                1, 3, 4, 5, 6, 7, 8, 10, 11,
                12, 13, 14, 15, 17, 19, 20, 21, 23,
            ]

            if len(list_of_image_numbers_hl) != sc['num_hl']:
                raise ValueError(
                    f"Number of images in list ({len(list_of_image_numbers_hl)}) "
                    f"does not match session config 'num_hl' ({sc['num_hl']})."
                )

            if len(list_of_image_numbers_ar) != sc['num_ar']:
                raise ValueError(
                    f"Number of images in list ({len(list_of_image_numbers_ar)}) "
                    f"does not match session config 'num_ar' ({sc['num_ar']})."
                )

            random.shuffle(list_of_image_numbers_hl)
            random.shuffle(list_of_image_numbers_ar)

            all_pairs_hl = []

            for i in list_of_image_numbers_hl:
                options_hl = [
                    (f'HL{i}_H.png', 0),
                    (f'HL{i}_L.png', 1),
                ]
                random.shuffle(options_hl)

                left_file_hl, left_val_hl = options_hl[0]
                right_file_hl, right_val_hl = options_hl[1]

                all_pairs_hl.append({
                    'left_file': left_file_hl,
                    'right_file': right_file_hl,
                    'left_val': left_val_hl,
                    'right_val': right_val_hl,
                })

            all_pairs_ar = []

            for i in list_of_image_numbers_ar:
                options_ar = [
                    (f'AR{i}_A.png', 0),
                    (f'AR{i}_R.png', 1),
                ]
                random.shuffle(options_ar)

                left_file_ar, left_val_ar = options_ar[0]
                right_file_ar, right_val_ar = options_ar[1]

                all_pairs_ar.append({
                    'left_file': left_file_ar,
                    'right_file': right_file_ar,
                    'left_val': left_val_ar,
                    'right_val': right_val_ar,
                })

            p.participant.image_pairs_hl = all_pairs_hl
            p.participant.image_pairs_ar = all_pairs_ar


def active(player: Player):
    return not player.participant.vars.get('force_end', False)


# PAGES
class Welcome(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1 and active(player)


class ESITEmoChartIntro(Page):
    form_model = 'player'
    form_fields = ['compq1', 'compq2']

    @staticmethod
    def error_message(player, values):
        solutions = dict(compq1=1, compq2=2)
        error_messages = dict()

        for field_name in solutions:
            if values[field_name] != solutions[field_name]:
                error_messages[field_name] = player.session.config['compq_errormsg']

        return error_messages

    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1 and active(player)


class ESITHLIntro(Page):
    form_model = 'player'
    form_fields = ['compq3', 'compq4', 'compq5', 'compq6']

    @staticmethod
    def error_message(player, values):
        solutions = dict(compq3=1, compq4=1, compq5=2, compq6=3)
        error_messages = dict()

        for field_name in solutions:
            if values[field_name] != solutions[field_name]:
                error_messages[field_name] = player.session.config['compq_errormsg']

        return error_messages

    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1 and active(player)


class ESITARIntro(Page):
    form_model = 'player'
    form_fields = ['compq7', 'compq8']

    @staticmethod
    def error_message(player, values):
        solutions = dict(compq7=2, compq8=3)
        error_messages = dict()

        for field_name in solutions:
            if values[field_name] != solutions[field_name]:
                error_messages[field_name] = player.session.config['compq_errormsg']

        return error_messages

    @staticmethod
    def is_displayed(player: Player):
        return (
            player.round_number == player.session.config['num_hl'] + 1
            and active(player)
        )


class GetReadyHL(Page):
    @staticmethod
    def is_displayed(player: Player):
        return player.round_number == 1 and active(player)


class GetReadyAR(Page):
    @staticmethod
    def is_displayed(player: Player):
        return (
            player.round_number == player.session.config['num_hl'] + 1
            and active(player)
        )


class ESITHL(Page):
    form_model = 'player'
    form_fields = ['chooselow']

    @staticmethod
    def vars_for_template(player):
        this_pair = player.participant.image_pairs_hl[player.round_number - 1]
        player.esitno = int(this_pair['left_file'].split('_')[0][2:])

        return {
            'left_path': f"esit-images/{this_pair['left_file']}",
            'right_path': f"esit-images/{this_pair['right_file']}",
            'left_val': this_pair['left_val'],
            'right_val': this_pair['right_val'],
            'round_label': player.round_number,
            'total_rounds': player.session.config['num_hl'],
        }

    @staticmethod
    def is_displayed(player: Player):
        return player.round_number <= player.session.config['num_hl'] and active(player)


class ESITAR(Page):
    form_model = 'player'
    form_fields = ['chooserej']

    @staticmethod
    def vars_for_template(player):
        this_pair = player.participant.image_pairs_ar[
            player.round_number - player.session.config['num_hl'] - 1
        ]
        player.esitno = int(this_pair['left_file'].split('_')[0][2:])

        return {
            'left_path': f"esit-images/{this_pair['left_file']}",
            'right_path': f"esit-images/{this_pair['right_file']}",
            'left_val': this_pair['left_val'],
            'right_val': this_pair['right_val'],
            'round_label': player.round_number - player.session.config['num_hl'],
            'total_rounds': player.session.config['num_ar'],
        }

    @staticmethod
    def is_displayed(player: Player):
        return (
            player.round_number > player.session.config['num_hl']
            and player.round_number <= (
                player.session.config['num_hl'] + player.session.config['num_ar']
            )
            and active(player)
        )


class Loading(Page):
    @staticmethod
    def get_timeout_seconds(player):
        return player.session.config['esit_loading']

    @staticmethod
    def is_displayed(player: Player):
        return active(player)


class ESITWaitPage(WaitPage):
    wait_for_all_groups = True

    @staticmethod
    def is_displayed(player):
        return player.round_number == C.NUM_ROUNDS and active(player)

    @staticmethod
    def after_all_players_arrive(subsession: Subsession):
        sc = subsession.session.config
        n_hl = sc['num_hl']
        points = round(sc['esit_fee'] / sc['real_world_currency_per_point'])  # 4 / (1/160) = 640

        for player in subsession.get_players():
            if not active(player):
                continue
            rounds = player.in_all_rounds()
            correct = sum(1 for p in rounds[:n_hl] if p.field_maybe_none('chooselow') == 1)
            correct += sum(1 for p in rounds[n_hl:] if p.field_maybe_none('chooserej') == 1)
            player.participant.vars['esit_num_correct'] = correct

            player.payoff = points
            player.participant.vars['esit_points'] = points


page_sequence = [Welcome, ESITEmoChartIntro, ESITHLIntro, ESITARIntro, GetReadyHL, GetReadyAR,
                 ESITHL, ESITAR, Loading, ESITWaitPage]