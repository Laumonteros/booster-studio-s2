"""Team-relative assignments for the local sparring opponent."""

from math import atan2, cos, dist, hypot, pi, sin, tau

from .framework.types import GameState, KICKING_TEAM_NONE, SetPlay

KEEPER = 3
KICK_POWER = 5.5
WALK_SPEED = 0.8
RESTART_CLEARANCE = 1.80
KICK_RANGE = 1.9


def phase(game, team_id):
    if game is None or game.stopped:
        return "stopped"
    if game.state == GameState.READY:
        return "ready"
    if game.state != GameState.PLAYING:
        return "stopped"
    if game.set_play == SetPlay.NONE and game.secondary_time <= 0:
        return "open"
    if game.kicking_team == KICKING_TEAM_NONE:
        return "stopped"
    prefix = "our" if game.kicking_team == team_id else "opponent"
    return prefix + ("_kickoff" if game.set_play == SetPlay.NONE else "_restart")


def clamp(value, bound):
    return max(-bound, min(bound, value))


def inside(point, half_length, half_width):
    return clamp(point[0], half_length - 0.25), clamp(point[1], half_width - 0.12)


def keeper_target(ball, half_length):
    depth = 2 if ball is None else 2 + clamp((ball[0] + 2) * 0.12, 0.55)
    return -half_length + depth, 0 if ball is None else clamp(ball[1] * 0.46, 1.7)


def pick_chaser(poses, ball, half_length, previous=None, release=False):
    scores = {}
    for robot, pose in poses.items():
        d = dist(pose, ball)
        if robot == KEEPER:
            if release or ball[0] >= -half_length + 3.9 or d > 2.7:
                continue
        behind_penalty = min(0.65, max(0, pose[0] - ball[0]) * 0.35)
        scores[robot] = d if release else d + behind_penalty + (0.30 if robot == 2 else 0)
    if not scores:
        return None
    return min(scores, key=lambda robot: (scores[robot] - (0.25 if robot == previous else 0), robot))


def stagger(robot, ball, half_length, half_width):
    side = 1 if robot == 2 else -1
    return inside((ball[0] - (2.25 if robot == 2 else 2.65), ball[1] * 0.58 + side * 1.2),
                  half_length, half_width)


def open_support(robot, ball, half_length, half_width):
    if robot != 2:
        return stagger(robot, ball, half_length, half_width)
    x = min(1.0, ball[0] - 3.1)
    y = 1.2 + clamp(ball[1] * 0.2, 0.55)
    target = inside((x, y), half_length, half_width)
    if dist(target, ball) < 2.6:
        y = ball[1] + 2.6
        if y > half_width - 0.12:
            y = ball[1] - 2.6
        target = inside((x, y), half_length, half_width)
    return target


def restart_slots(ball, receiver, half_length, half_width):
    bx, by = ball
    goal_angle = atan2(-by, half_length - bx)
    receiver_angle = goal_angle if receiver is None else atan2(receiver[1] - by, receiver[0] - bx)
    offsets = sorted((i * 0.0872665 for i in range(-36, 37)), key=abs)

    def slot(radius, aim, accept):
        for offset in offsets:
            x, y = bx + radius * cos(aim + offset), by + radius * sin(aim + offset)
            point = x, y
            if inside(point, half_length, half_width) == point and accept(point):
                return point
        return None

    front = slot(2.0, goal_angle, lambda point: True)
    back = slot(2.4, receiver_angle, lambda point: front is None or dist(front, point) >= 1.4)
    return front, back


def walk_velocity(pose, theta, target, face, clearance_ball=None, clearance=RESTART_CLEARANCE):
    dx, dy = target[0] - pose[0], target[1] - pose[1]
    if clearance_ball is not None:
        rx, ry = pose[0] - clearance_ball[0], pose[1] - clearance_ball[1]
        radius = hypot(rx, ry)
        if radius < clearance:
            dx, dy = (rx / radius, ry / radius) if radius else (-1, 0)
        elif hypot(dx, dy) > 1e-6:
            fraction = max(0, min(1, -(rx * dx + ry * dy) / (dx * dx + dy * dy)))
            if hypot(rx + fraction * dx, ry + fraction * dy) < clearance:
                side = 1 if rx * dy - ry * dx >= 0 else -1
                dx, dy = (0.22 * rx - side * ry) / radius, (0.22 * ry + side * rx) / radius

    delta = (atan2(face[1] - pose[1], face[0] - pose[0]) - theta + pi) % tau - pi
    magnitude = hypot(dx, dy)
    speed = min(WALK_SPEED, 1.5 * magnitude) / magnitude if magnitude > 0.12 else 0
    return (speed * (cos(theta) * dx + sin(theta) * dy),
            speed * (-sin(theta) * dx + cos(theta) * dy), clamp(delta * 1.7, 1.2))


def restart_direction(ball, half_length, half_width, kickoff=False):
    x, y = ball
    if kickoff:
        target = half_length * 0.7, -half_width * 0.65
    elif x > half_length - 1.3:
        target = half_length, 0
    else:
        target = min(x + 5.0, half_length), y * 0.42
    return atan2(target[1] - y, target[0] - x)
