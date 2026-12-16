from os import environ

NUM_PARTICIPANTS = 8
NUM_DEMO_PARTICIPANTS = 8
DURATION = 120
SUMMARY_DURATION = 30
SESSION_CONFIGS = [
    dict(
        name='low_ca',
        app_sequence=['welcome', 'introduction', 'esit', 'raven', 'crt', 'risk', 'market1', 'market2', 'goodbye'],
        num_demo_participants=NUM_DEMO_PARTICIPANTS,
        num_participants=NUM_PARTICIPANTS,
        trading_seconds=DURATION,
        trading_summary_seconds=SUMMARY_DURATION,
        dividend_high=10,
        dividend_low=0,
        interest_rate=0.02,
        assets_per_trader=5,
        ca_ratio=1,
        buyout_min=200,
        buyout_max=300,
    ),
    dict(
        name='high_ca',
        app_sequence=['welcome', 'introduction', 'esit', 'raven', 'crt', 'risk', 'market1', 'market2', 'goodbye'],
        num_demo_participants=NUM_DEMO_PARTICIPANTS,
        num_participants=NUM_PARTICIPANTS,
        trading_seconds=DURATION,
        trading_summary_seconds=SUMMARY_DURATION,
        dividend_high=10,
        dividend_low=0,
        interest_rate=0.02,
        assets_per_trader=5,
        ca_ratio=8,
        buyout_min=200,
        buyout_max=300,
    ),
    dict(
        name='test',
        app_sequence=['goodbye'],
        num_demo_participants=NUM_DEMO_PARTICIPANTS,
        num_participants=NUM_PARTICIPANTS,
        trading_seconds=DURATION,
        trading_summary_seconds=SUMMARY_DURATION,
        dividend_high=10,
        dividend_low=0,
        interest_rate=0.02,
        assets_per_trader=5,
        ca_ratio=1,
        buyout_min=200,
        buyout_max=300,
    ),
]

# if you set a property in SESSION_CONFIG_DEFAULTS, it will be inherited by all configs
# in SESSION_CONFIGS, except those that explicitly override it.
# the session config can be accessed from methods in your apps as self.session.config,
# e.g. self.session.config['participation_fee']

SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point=1 / 160,
    participation_fee=3,
    esit_fee=4,
    num_hl=18,
    num_ar=18,
    esit_loading=0.3,
    compq_errormsg='Check your answer!',
)
PARTICIPANT_FIELDS = [
    'force_end',
    'esit_points', 'image_pairs_hl', 'image_pairs_ar',
    'raven_num_correct', 'raven_points',
    'crt_num_correct', 'crt_points',
    'risk_invest', 'risk_success', 'risk_points',
]
PARTICIPANT_FIELDS_DEFAULTS = dict(
    force_end=False,
)
SESSION_FIELDS = ['repetition', 'pay_repetition']
# ROOMS = [
#     dict(
#         name='HIGH',
#         display_name='High_CA',
#         # welcome_page='_welcome_pages/RoomWelcomePage.html',
#     ),
#     dict(
#         name='LOW',
#         display_name='Low_CA',
#     ),
# ]

# ISO-639 code
# for example: de, fr, ja, ko, zh-hans
LANGUAGE_CODE = 'en'

# e.g. EUR, GBP, CNY, JPY
REAL_WORLD_CURRENCY_CODE = 'EUR'
USE_POINTS = True

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'markets'
SECRET_KEY = '7500354793501'
DEMO_PAGE_INTRO_HTML = """ """