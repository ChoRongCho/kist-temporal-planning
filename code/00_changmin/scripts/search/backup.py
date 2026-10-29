"""Original scalar and root-interval updates, separated from tree traversal."""


def update_node(node, reward, lower=None, upper=None):
    # Keep the original count/normalization order for a behaviour-preserving move.
    node._count += 1
    if lower is None:
        node._value = (node._value * node._count + reward) / (node._count + 1)
    else:
        node._linkList.update(lower, upper, reward)


def backup_average(snode, anode, reward):
    snode.update(reward)
    anode.update(reward)
    return reward


def backup_max(snode, anode, reward):
    anode.update(reward)
    return snode.max_update()


def backup_interval(snode, anode, reward, lower, upper):
    anode.update(reward, lower, upper)
    snode.update(reward, lower, upper)
    return reward, lower, upper
