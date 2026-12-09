import tinyecs as ecs
import tinyecs.compsys as cs

import tnabxpr.globals as G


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
