"""Prospective research ticket planning and fill accounting for Roadmap V4."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable, Mapping

from tools.job_authority import prospective_research_policy


def _integer(value, minimum):
    return type(value) is int and value >= minimum


def _money(value, minimum=Decimal(0)):
    if not isinstance(value, Decimal) or not value.is_finite() or value < minimum:
        raise ValueError('invalid research money value')
    return value


@dataclass(frozen=True)
class ExecutionPolicy:
    friction_bps_per_side: int
    daily_ticket_target: int
    settlement_sessions: int

    def __post_init__(self):
        if (not _integer(self.friction_bps_per_side, 0) or self.friction_bps_per_side >= 10000
                or not _integer(self.daily_ticket_target, 1)
                or not _integer(self.settlement_sessions, 1)):
            raise ValueError('invalid prospective SPEC execution policy')

    @classmethod
    def from_spec(cls, spec, job):
        policy = prospective_research_policy(spec, job)
        if policy is None:
            raise ValueError('prospective execution is not authorized for this Job')
        return cls(policy['friction_bps_per_side'], policy['daily_ticket_target'], policy['settlement_sessions'])

    def fee(self, executed_notional):
        return _money(executed_notional) * self.friction_bps_per_side / 10000


@dataclass(frozen=True)
class Order:
    symbol: str
    side: str
    shares: int
    limit: Decimal | None
    lot_size: int
    forced: bool = False
    preopen_block_reason: str | None = None

    def __post_init__(self):
        if (not isinstance(self.symbol, str) or not self.symbol.strip()
                or self.side not in {'BUY', 'SELL'} or not _integer(self.shares, 1)
                or not _integer(self.lot_size, 1) or type(self.forced) is not bool
                or self.preopen_block_reason is not None and (
                    not isinstance(self.preopen_block_reason, str) or not self.preopen_block_reason.strip())
                or self.forced and self.side != 'SELL'):
            raise ValueError('invalid pre-session research order')
        if self.limit is None and self.preopen_block_reason is not None:
            return
        if _money(self.limit) == 0:
            raise ValueError('submitted research order requires a positive limit')


@dataclass(frozen=True)
class Ticket:
    symbol: str
    side: str
    lot: str
    shares: int
    limit: Decimal | None
    lot_size: int
    forced: bool


@dataclass(frozen=True)
class TicketPlan:
    tickets: tuple[Ticket, ...]
    deferred: tuple[tuple[Ticket, str], ...]
    reference_limit: int
    required_g_tickets: int
    reserved_buying_power: Decimal
    target_baseline: bool


def _split(order: Order):
    full_lots, odd = divmod(order.shares, order.lot_size)
    for lot, shares in (('ROUND', full_lots * order.lot_size), ('ODD', odd)):
        if shares:
            yield Ticket(order.symbol, order.side, lot, shares, order.limit, order.lot_size, order.forced)


def plan_tickets(policy: ExecutionPolicy, orders: Iterable[Order], confirmed_buying_power: Decimal,
                 *, ticket_limit: int | None = None, unlimited_diagnostic: bool = False,
                 study_observations=()) -> TicketPlan:
    """Reserve buys from confirmed funds and always put required G sells first.

    Orders are pre-session decisions. Fills and same-session sale proceeds do
    not enter the submission rule. Input order supplies discretionary priority.
    """
    budget = _money(confirmed_buying_power)
    if type(unlimited_diagnostic) is not bool or (ticket_limit is not None and (
            unlimited_diagnostic or not _integer(ticket_limit, 1))):
        raise ValueError('invalid ticket study limit')
    limit = policy.daily_ticket_target if ticket_limit is None else ticket_limit
    target_baseline = limit == policy.daily_ticket_target and not unlimited_diagnostic
    if not target_baseline:
        supported = ticket_study_limits(policy, study_observations)
        if len(supported) == 1 or not unlimited_diagnostic and limit not in supported:
            raise ValueError('alternative ticket limit lacks observed fillable G overflow support')
    orders = tuple(orders)
    if len({o.symbol for o in orders}) != len(orders):
        raise ValueError('one pre-session net order is required per instrument')
    required = [(ticket, order.preopen_block_reason) for order in orders if order.forced for ticket in _split(order)]
    admitted = [ticket for ticket, reason in required if reason is None]
    deferred = []
    deferred.extend((ticket, reason) for ticket, reason in required if reason is not None)
    reserved = Decimal(0)
    for order in orders:
        if order.forced:
            continue
        for ticket in _split(order):
            if order.preopen_block_reason is not None:
                deferred.append((ticket, order.preopen_block_reason))
                continue
            cost = Decimal(0)
            if ticket.side == 'BUY':
                notional = ticket.shares * ticket.limit
                cost = notional + policy.fee(notional)
            if required and ticket.side == 'BUY':
                deferred.append((ticket, 'G_EXIT_PRIORITY'))
            elif not unlimited_diagnostic and len(admitted) >= limit:
                deferred.append((ticket, 'TICKET_TARGET'))
            elif reserved + cost > budget:
                deferred.append((ticket, 'CONFIRMED_BUYING_POWER'))
            else:
                admitted.append(ticket)
                reserved += cost
    return TicketPlan(tuple(admitted), tuple(deferred), limit, len(required), reserved, target_baseline)


def observe_tickets(plan: TicketPlan, fills: Mapping[int, int]):
    """Account for submitted tickets independently of fills.

    Fills are indexed by submission position. The caller supplies actual
    research fills for the stated market path and capacity. The cap evidence
    counts fillable required exits beyond the limit, never unfilled exits alone.
    """
    if (any(not _integer(index, 0) for index in fills)
            or set(fills) != set(range(len(plan.tickets)))):
        raise ValueError('every submitted ticket requires an explicit fill observation')
    unfilled = partial = full = market_unfilled_g = partial_g = full_g = submitted_g = 0
    beyond_limit = []
    for index, ticket in enumerate(plan.tickets):
        filled = fills[index]
        if (not _integer(filled, 0) or filled > ticket.shares
                or ticket.lot == 'ROUND' and filled % ticket.lot_size):
            raise ValueError('invalid filled quantity for submitted ticket')
        unfilled += filled == 0
        partial += 0 < filled < ticket.shares
        full += filled == ticket.shares
        if ticket.forced:
            submitted_g += 1
            market_unfilled_g += filled == 0
            partial_g += 0 < filled < ticket.shares
            full_g += filled == ticket.shares
            if filled and index >= plan.reference_limit:
                beyond_limit.append(index)
    return {
        'required_g_tickets': plan.required_g_tickets,
        'submitted_g_tickets': submitted_g,
        'unsubmitted_g_tickets': plan.required_g_tickets - submitted_g,
        'partially_filled_g_tickets': partial_g,
        'fully_filled_g_tickets': full_g,
        'reference_ticket_limit': plan.reference_limit,
        'submitted_tickets': len(plan.tickets),
        'unfilled_tickets': unfilled,
        'partial_tickets': partial,
        'fully_filled_tickets': full,
        'market_unfilled_g_tickets': market_unfilled_g,
        'fillable_g_tickets_beyond_target': beyond_limit,
        'cap_research_required': bool(beyond_limit),
    }


def ticket_study_limits(policy: ExecutionPolicy, observations):
    """Return the original target and a bounded set supported by actual G fill demand."""
    target = policy.daily_ticket_target
    supported = set()
    for observation in observations:
        if (not isinstance(observation, tuple) or len(observation) != 2
                or not isinstance(observation[0], TicketPlan) or not isinstance(observation[1], Mapping)):
            raise ValueError('ticket study requires baseline plan and fill observations')
        plan, fills = observation
        if not plan.target_baseline or plan.reference_limit != target:
            raise ValueError('ticket study must be based on observations at the SPEC target')
        observed = observe_tickets(plan, fills)
        overflow = observed['fillable_g_tickets_beyond_target']
        if overflow:
            supported.add(max(overflow) + 1)
    if not supported:
        return (target,)
    # The maximum covers all observed fillable mandatory tickets. One nearby
    # lower value from the measured population provides a bounded contrast.
    return (target, *sorted(supported)[-2:])
