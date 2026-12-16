from otree.api import *
from uuid import uuid4
import random
import time

doc = """
market2
"""

class C(BaseConstants):
    NAME_IN_URL = 'market2'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 10
    REPETITION = 2


class Subsession(BaseSubsession):
    num_rounds = models.IntegerField()
    repetition = models.IntegerField()
    practice = models.BooleanField()


class Group(BaseGroup):
    dividend = models.IntegerField()
    closing_price = models.IntegerField()
    average_price = models.FloatField()
    starting_timestamp = models.IntegerField()
    buyout_price = models.IntegerField()


class Player(BasePlayer):
    encouraged = models.BooleanField()
    market_emotion = models.IntegerField(choices=list(range(1, 10)))
    cash = models.IntegerField()
    assets = models.IntegerField()
    available_cash = models.IntegerField()
    available_assets = models.IntegerField()
    dividend_payment = models.IntegerField()
    next_cash = models.IntegerField()
    account = models.FloatField()
    next_account = models.FloatField()
    interest_payment = models.FloatField()
    buyout_payment = models.IntegerField()


class Order(ExtraModel):
    uuid = models.StringField()
    repetition= models.IntegerField()
    group = models.Link(Group)
    round = models.IntegerField()
    player = models.Link(Player)
    kind = models.StringField()
    side = models.StringField()
    quantity = models.IntegerField()
    price = models.IntegerField()
    filled = models.BooleanField(default=False)
    is_replacement = models.BooleanField(default=False)
    replaced_by = models.StringField()
    deleted = models.BooleanField(default=False)
    created = models.IntegerField()


class Trade(ExtraModel):
    uuid = models.StringField()
    repetition= models.IntegerField()
    group = models.Link(Group)
    round = models.IntegerField()
    ask = models.Link(Order)
    bid = models.Link(Order)
    quantity = models.IntegerField()
    price = models.IntegerField()
    created = models.IntegerField()



#FUNCTIONS
def creating_session(subsession):
    return market_create_session(subsession)


def custom_export(players):
    return market_custom_export(players)


def check_market_session_config(config):
    if config.get("trading_seconds", None) is None:
        raise Exception("trading_seconds not set in session config")
    if config.get("trading_summary_seconds", None) is None:
        raise Exception("trading_summary_seconds not set in session config")
    if config.get("dividend_high", None) is None:
        raise Exception("dividend_high not set in session config")
    if config.get("dividend_low", None) is None:
        raise Exception("dividend_low not set in session config")
    for key in ["interest_rate", "assets_per_trader", "ca_ratio", "buyout_min", "buyout_max"]:
        if config.get(key, None) is None:
            raise Exception(f"{key} not set in session config")
    expected_dividend = (config["dividend_high"] + config["dividend_low"]) / 2
    if abs((config["buyout_min"] + config["buyout_max"]) / 2 - expected_dividend / config["interest_rate"]) > 1e-9:
        raise Exception("buyout mean must equal expected dividend / interest_rate for a constant FV")


def market_create_session(subsession):
    sc = subsession.session.config
    check_market_session_config(sc)

    subsession.repetition = C.REPETITION
    subsession.num_rounds = 1 if C.REPETITION == 0 else C.NUM_ROUNDS
    subsession.practice = C.REPETITION == 0

    traders_per_market = 8
    num_traders = len(subsession.get_players())
    if num_traders % traders_per_market != 0:
        raise Exception("Need a multiple of 8 traders")
    num_markets = num_traders // traders_per_market

    fv = (sc["dividend_high"] + sc["dividend_low"]) / 2 / sc["interest_rate"]
    start_cash = round(sc["ca_ratio"] * fv * sc["assets_per_trader"])

    if subsession.round_number == 1:
        group_matrix = []
        for market in range(num_markets):
            group_matrix.append([market * traders_per_market + i + 1 for i in range(traders_per_market)])
        subsession.set_group_matrix(group_matrix)
        subsession.session.vars["dividend_sequences"] = dict()
        subsession.session.vars["buyout_prices"] = dict()
    else:
        subsession.group_like_round(1)

    for group in subsession.get_groups():
        if subsession.round_number == 1:
            subsession.session.vars["dividend_sequences"][group.id_in_subsession] = [
                random.choice([sc["dividend_high"], sc["dividend_low"]])
                for _ in range(subsession.num_rounds)
            ]
            subsession.session.vars["buyout_prices"][group.id_in_subsession] = random.randint(
                sc["buyout_min"], sc["buyout_max"]
            )

        dividend_sequence = subsession.session.vars["dividend_sequences"][group.id_in_subsession]
        group.dividend = dividend_sequence[subsession.round_number - 1]
        group.buyout_price = subsession.session.vars["buyout_prices"][group.id_in_subsession]

        players = group.get_players()
        if subsession.round_number == 1:
            treated_ids = random.sample([p.id_in_group for p in players], len(players) // 2)
            for player in players:
                player.encouraged = player.id_in_group in treated_ids
        else:
            for player in players:
                player.encouraged = player.in_round(1).encouraged
        if subsession.round_number == 1:
            for player in group.get_players():
                player.cash = start_cash
                player.assets = sc["assets_per_trader"]
                player.available_cash = player.cash
                player.available_assets = player.assets
                player.account = 0

def handle_order(player, data):
    if data["kind"] == "limit":
        return handle_limit_order(player, data)

    if data["kind"] == "market":
        return handle_market_order(player, data)


def handle_limit_order(player, data):
    quantity, price = data["quantity"], data["price"]
    if quantity <= 0 or price <= 0:
        return
    if data["side"] == "ask" and quantity > player.available_assets:
        return
    if data["side"] == "bid" and quantity * price > player.available_cash:
        return
    order = Order.create(
        uuid=str(uuid4()),
        repetition=player.subsession.repetition,
        group=player.group,
        round=player.round_number,
        player=player,
        kind="limit",
        side=data["side"],
        quantity=data["quantity"],
        price=data["price"],
        created=int(time.time()) - player.group.starting_timestamp
    )

    if data["side"] == "ask":
        player.available_assets -= data["quantity"]
    else:  # bid
        player.available_cash -= data["quantity"] * data["price"]

    data.update({"uuid": order.uuid, "player_id": order.player.id_in_group})

    payload = {
        "order_data": data,
        "affected_players": {
            player.id_in_group: {
                "cash": player.cash,
                "assets": player.assets,
                "available_cash": player.available_cash,
                "available_assets": player.available_assets,
                "purchase_history_add": {},
                "sale_history_add": {}
            }
        }
    }

    return {0: {"type": 'order', "payload": payload}}


def handle_market_order(player, data):
    self_side = data["side"]
    other_side = "ask" if self_side == "bid" else "bid"

    # get open orders
    orders = Order.filter(
        group=player.group,
        round=player.round_number,
        kind="limit",
        side=other_side,
        filled=False,
        deleted=False
    )

    if not orders:
        # ToDo: Implement no orders found
        return

    # get the best one
    orders = sorted(orders, key=lambda x: x.price, reverse=(self_side == "ask"))
    best_order = orders[0]

    # limit the quantity to the best order quantity
    ordered_quantity = int(data["quantity"])
    actual_quantity = min(ordered_quantity, best_order.quantity)
    if best_order.player == player or actual_quantity <= 0:
        return
    if self_side == "bid" and actual_quantity * best_order.price > player.available_cash:
        return
    if self_side == "ask" and actual_quantity > player.available_assets:
        return

    # create the market order
    market_order = Order.create(
        uuid=str(uuid4()),
        repetition=player.subsession.repetition,
        group=player.group,
        round=player.round_number,
        player=player,
        kind="market",
        side=self_side,
        quantity=actual_quantity,
        price=best_order.price,
        filled=True,
        created=int(time.time()) - player.group.starting_timestamp
    )

    # create the trade
    trade = Trade.create(
        uuid=str(uuid4()),
        repetition=player.subsession.repetition,
        group=player.group,
        round=player.round_number,
        ask=market_order if self_side == "ask" else best_order,
        bid=market_order if self_side == "bid" else best_order,
        quantity=actual_quantity,
        price=best_order.price,
        created=int(time.time()) - player.group.starting_timestamp
    )

    # update the original limit order
    best_order.filled = True
    to_add = {}
    if ordered_quantity < best_order.quantity:
        # create a replacement order
        remaining_quantity = best_order.quantity - ordered_quantity
        replacement_order = Order.create(
            uuid=str(uuid4()),
            repetition=player.subsession.repetition,
            group=best_order.group,
            round=best_order.round,
            player=best_order.player,
            kind=best_order.kind,
            side=best_order.side,
            quantity=remaining_quantity,
            price=best_order.price,
            is_replacement=True,
            created=int(time.time()) - player.group.starting_timestamp
        )
        to_add = {'player_id': replacement_order.player.id_in_group, 'uuid': replacement_order.uuid, 'side': replacement_order.side, 'price': replacement_order.price, 'quantity': replacement_order.quantity, "kind": replacement_order.kind, "created": replacement_order.created}
        best_order.replaced_by = replacement_order.uuid

    # get player objects
    ask_player = player if self_side == "ask" else best_order.player
    bid_player = player if self_side == "bid" else best_order.player

    # work out new cash and assets
    ask_player.cash += actual_quantity * best_order.price
    ask_player.assets -= actual_quantity

    bid_player.cash -= actual_quantity * best_order.price
    bid_player.assets += actual_quantity

    if self_side == "bid":
        bid_player.available_assets += actual_quantity
        bid_player.available_cash -= actual_quantity * best_order.price
        ask_player.available_cash += actual_quantity * best_order.price

    else:  # ask
        ask_player.available_assets -= actual_quantity
        ask_player.available_cash += actual_quantity * best_order.price
        bid_player.available_assets += actual_quantity


    affected_players = {
        ask_player.id_in_group: {
            "cash": ask_player.cash,
            "assets": ask_player.assets,
            "available_cash": ask_player.available_cash,
            "available_assets": ask_player.available_assets,
            "purchase_history_add": {},
            "sale_history_add": {
                "price": best_order.price,
                "quantity": actual_quantity
            }
        },
        bid_player.id_in_group: {
            "cash": bid_player.cash,
            "assets": bid_player.assets,
            "available_cash": bid_player.available_cash,
            "available_assets": bid_player.available_assets,
            "purchase_history_add": {
                "price": best_order.price,
                "quantity": actual_quantity
            },
            "sale_history_add": {}
        }
    }

    return {0: {
        "type": "market_order_filled",
        "payload": {
            "to_remove": best_order.uuid,
            "to_add": to_add,
            "affected_players": affected_players,
            "last_price": best_order.price,
        }
    }}


def cancel_order(player, data):
    orders = Order.filter(player=player, round=player.round_number, uuid=data["uuid"], filled=False, deleted=False)
    for order in orders:
        order.deleted = True

        if order.side == "ask":
            player.available_assets += order.quantity
        else:  # bid
            player.available_cash += order.quantity * order.price

        payload = {
            "order_data": data,
            "affected_players": {
                player.id_in_group: {
                    "cash": player.cash,
                    "assets": player.assets,
                    "available_cash": player.available_cash,
                    "available_assets": player.available_assets,
                    "purchase_history_add": {},
                    "sale_history_add": {}
                }
            }
        }

        return {0: {"type": "order_cancelled", "payload": payload}}
    else:
        return {0: {"type": "order_cancel_failed", "payload": data}}


def market_custom_export(players):
    # we generate a long random string to separate the tables add to avoide collisions with data entered by participants
    random_string = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz0123456789', k=10))

    # first row contains the string at which to split tables and the names of the tables in the correct order
    yield [random_string, f"Trade_{C.REPETITION}", f"Order_{C.REPETITION}"]
    # then we yield the table rows for the first table

    yield ['uuid', 'session_code', 'repetition', 'group_id', 'round_number', 'ask_uuid', 'bid_uuid', 'quantity', 'price', 'created']
    for t in [trade for trade in Trade.filter() if trade.repetition == C.REPETITION]:
        yield t.uuid, t.group.session.code, t.repetition, t.group.id_in_subsession, t.round, t.ask.uuid, t.bid.uuid, t.quantity, t.price, t.created


    # to indicate the start of the next table, we yield the string again
    yield [random_string]
    # followed by data for the next table
    yield ['uuid', 'session_code', 'repetition', 'group_id', 'round_number', 'player_id', 'kind', 'side', 'quantity', 'price', 'filled', 'is_replacement', 'replaced_by', 'deleted', 'created']
    for o in [order for order in Order.filter() if order.repetition == C.REPETITION]:
        yield o.uuid, o.group.session.code, o.repetition, o.group.id_in_subsession, o.round, o.player.id_in_group, o.kind, o.side, o.quantity, o.price, o.filled, o.is_replacement, o.replaced_by, o.deleted, o.created


def active(player: Player):
    return not player.participant.vars.get('force_end', False)


def trading_displayed(player):
    return (
        player.round_number <= player.subsession.num_rounds
        and active(player)
    )


def emotion_displayed(player):
    return trading_displayed(player) and player.encouraged


# PAGES
class BaseTradingWaitPage(WaitPage):
    wait_for_all_groups = True

    def is_displayed(player):
        return trading_displayed(player)

    def after_all_players_arrive(subsession):
        for group in subsession.get_groups():
            group.starting_timestamp = int(time.time())
            if group.round_number == 1:
                continue

            for player in group.get_players():
                prev_player = player.in_round(group.round_number - 1)
                player.cash = prev_player.next_cash
                player.assets = prev_player.assets
                player.account = prev_player.next_account
                player.available_cash = player.cash
                player.available_assets = player.assets


class BaseTradingPage(Page):
    def get_template_name(self):
        return "trading/Trading.html"

    def get_timeout_seconds(player):
        return player.session.config["trading_seconds"]

    def is_displayed(player):
        return trading_displayed(player)

    @staticmethod
    def live_method(player, req):
        if req["type"] == "order":
            return handle_order(player, req["payload"])

        if req["type"] == "cancel_order":
            return cancel_order(player, req["payload"])

    @staticmethod
    def js_vars(player):
        orders = Order.filter(group=player.group, round=player.round_number, kind="limit", filled=False, deleted=False)
        asks = [
            {"price": order.price, "quantity": order.quantity, "uuid": order.uuid,
             "player_id": order.player.id_in_group}
            for order in orders if order.side == "ask"]

        bids = [
            {"price": order.price, "quantity": order.quantity, "uuid": order.uuid,
             "player_id": order.player.id_in_group}
            for order in orders if order.side == "bid"]

        trades = Trade.filter(group=player.group, round=player.round_number)
        purchase_history = [{"price": t.price, "quantity": t.quantity, "created": t.created} for t in trades if
                            t.bid.player == player]
        purchase_history.reverse()

        sale_history = [{"price": t.price, "quantity": t.quantity, "created": t.created} for t in trades if
                        t.ask.player == player]
        sale_history.reverse()

        chart_series = [[t.created, t.price] for t in trades]

        return {
            "player_id": player.id_in_group,
            "asks": sorted(asks, key=lambda x: x["price"]),
            "bids": sorted(bids, key=lambda x: x["price"], reverse=True),
            "purchase_history": purchase_history,
            "sale_history": sale_history,
            "cash": player.cash,
            "assets": player.assets,
            "available_cash": player.available_cash,
            "available_assets": player.available_assets,
            "last_price": trades[-1].price if trades else None,
            "chart_series": chart_series,
            "market_start": player.group.starting_timestamp,
        }

    def vars_for_template(player):
        return {
            "max_rounds": player.subsession.num_rounds,
        }


class BaseTradingResultsWaitPage(WaitPage):
    def is_displayed(player):
        return trading_displayed(player)

    def after_all_players_arrive(group: Group):
        trades = Trade.filter(group=group, round=group.round_number)
        if trades:
            group.average_price = sum([t.price for t in trades]) / len(trades)
            group.closing_price = trades[-1].price
        else:
            group.average_price = None
            group.closing_price = None

        sc = group.session.config
        for player in group.get_players():
            player.dividend_payment = player.assets * group.dividend
            player.interest_payment = round(player.cash * sc["interest_rate"], 2)
            player.next_cash = player.cash  # trading cash only changes through trades
            player.next_account = round(player.account + player.dividend_payment + player.interest_payment, 2)

            if player.round_number == player.subsession.num_rounds:
                player.buyout_payment = player.assets * group.buyout_price
                player.next_account = round(player.next_account + player.buyout_payment, 2)

                if player.session.vars.get("pay_repetition", None) == C.REPETITION:
                    player.payoff = round(player.next_cash + player.next_account)
                    player.participant.vars['market2_points'] = player.payoff


class BaseTradingSummaryPage(Page):
    def get_template_name(self):
        return "trading/TradingSummary.html"

    def is_displayed(player):
        return trading_displayed(player)

    def get_timeout_seconds(player):
        return player.session.config["trading_summary_seconds"]

    def vars_for_template(player):
        history = []
        for p in player.in_all_rounds():
            g = p.group
            if p.round_number <= player.round_number:
                history.append({
                    "round": p.round_number, 
                    "cash": p.cash,
                    "assets": p.assets,
                    "closing_price": g.field_maybe_none("closing_price"),
                    "average_price": g.field_maybe_none("average_price"),
                    "dividend": g.dividend,
                    "dividend_sum": p.dividend_payment,
                    "total": p.next_cash,
                    "account": p.account,
                    "interest": p.interest_payment,
                    "next_account": p.next_account,
                })
        is_last = player.round_number == player.subsession.num_rounds
        return {
            "history": history,
            "max_rounds": player.subsession.num_rounds,
            "is_last": is_last,
            "buyout_price": player.group.buyout_price if is_last else None,
            "buyout_payment": player.buyout_payment if is_last else None,
            "shares_left": player.assets if is_last else None,
            "next_account": p.next_account,
        }

    def js_vars(player):
        average_prices = list()
        for g in player.group.in_all_rounds():
            average_prices.append([g.round_number, g.field_maybe_none("average_price")])

        return {
            "average_prices": average_prices
        }


class Welcome(Page):
    @staticmethod
    def is_displayed(player):
        return player.round_number == 1 and active(player)


class Instructions(Page):
    @staticmethod
    def vars_for_template(player: Player):
        sc = player.session.config
        return dict(
            assets_per_trader=sc['assets_per_trader'],
            initial_cash=round(
                sc['ca_ratio']
                * ((sc['dividend_high'] + sc['dividend_low']) / 2)
                / sc['interest_rate']
                * sc['assets_per_trader']
            ),
            dividend_high=sc['dividend_high'],
            dividend_low=sc['dividend_low'],
        )

    @staticmethod
    def is_displayed(player):
        return player.round_number == 1 and active(player)


class EncouragementBefore(Page):
    @staticmethod
    def is_displayed(player):
        return player.round_number == 1 and emotion_displayed(player)


class EncouragementDuring(Page):
    form_model = 'player'
    form_fields = ['market_emotion']

    @staticmethod
    def is_displayed(player):
        return emotion_displayed(player)


    @staticmethod
    def vars_for_template(player):
        return dict(scale=list(range(1, 10)))


class TradingWaitPage(BaseTradingWaitPage):
    pass


class Trading(BaseTradingPage):
    pass


class TradingResultsWaitPage(BaseTradingResultsWaitPage):
    pass


class TradingSummary(BaseTradingSummaryPage):
    pass


class Market2WaitPage(WaitPage):
    wait_for_all_groups = True

    @staticmethod
    def is_displayed(player):
        return player.round_number == 10 and active(player)


class EndOfPart2(Page):

    @staticmethod
    def is_displayed(player):
        return player.round_number == 10 and active(player)


page_sequence = [Instructions, EncouragementBefore, TradingWaitPage, Trading,
                 TradingResultsWaitPage, TradingSummary, EncouragementDuring, Market2WaitPage, EndOfPart2]