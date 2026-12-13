import nova
import tinyecs as ecs
import tinyecs.compsys as cs

import tnabxpr.globals as G


def nova_update_collision_filter(body, enabled=None, group=None, category=None, mask=None):
    cf = body.collision_filter
    if enabled  is not None: cf.enabled  = enabled
    if group    is not None: cf.group    = group
    if category is not None: cf.category = category
    if mask     is not None: cf.mask     = mask
    body.collision_filter = cf


def remove_entity_from_nova(eid):
    """Make sure, no staticbody is left in nova when the entity is removed.

    :param eid: The entity ID

    Use this as cs.Comp.FOLLOWUP component.
    """

    try:
        body = ecs.comp_of_eid(eid, cs.Comp.NOVA_BODY)
    except ecs.UnknownComponentError:
        return

    ecs.remove_component(eid, cs.Comp.NOVA_BODY)
    G.space.remove_rigidbody(body)


def nv_move_towards(v1, v2, distance):
    v = v2 - v1
    total_length = v.len()
    direction = v.normalize()

    step = min(distance, total_length) if distance >= 0 else -min(abs(distance), total_length)
    return v1 + direction * step


def nv_round(v):
    return nova.Vector2(round(v.x), round(v.y))
