from contextlib import contextmanager
from time import monotonic


@contextmanager
def ros_context():
    import rclpy

    context = rclpy.Context()
    rclpy.init(context=context)
    try:
        yield context
    finally:
        rclpy.try_shutdown(context=context)


@contextmanager
def planar_cmd_vel():
    import rclpy
    from geometry_msgs.msg import Twist
    from rclpy.executors import SingleThreadedExecutor

    received = []
    with ros_context() as context:
        publisher = rclpy.create_node("planar_stimulus", context=context)
        subscriber = rclpy.create_node("planar_drive", context=context)
        executor = SingleThreadedExecutor(context=context)
        executor.add_node(subscriber)
        try:
            output = publisher.create_publisher(Twist, "/cmd_vel", 10)
            subscriber.create_subscription(
                Twist, "/cmd_vel",
                lambda msg: received.append((msg.linear.x, msg.linear.y, msg.angular.z)), 10,
            )

            def exchange(twist):
                deadline = monotonic() + 5
                while output.get_subscription_count() == 0 and monotonic() < deadline:
                    executor.spin_once(timeout_sec=.05)
                message = Twist()
                message.linear.x, message.linear.y, message.angular.z = map(float, twist)
                received.clear()
                output.publish(message)
                while not received and monotonic() < deadline:
                    executor.spin_once(timeout_sec=.05)
                if received != [twist]:
                    raise RuntimeError(f"Expected {twist} on /cmd_vel, received {received}")
                return received[0]

            yield exchange
        finally:
            executor.shutdown()
            subscriber.destroy_node()
            publisher.destroy_node()


WHEEL_NAMES = ("left_wheel", "right_wheel")
JOINT_STATES = "/joint_states"
JOINT_COMMAND = "/joint_command"


def state_message(message_type, tick, hz, position=(), velocity=(), effort=()):
    message = message_type()
    stamp = round(tick * 1_000_000_000 / hz)
    message.header.stamp.sec, message.header.stamp.nanosec = divmod(stamp, 1_000_000_000)
    message.name = list(WHEEL_NAMES)
    message.position = list(position)
    message.velocity = list(velocity)
    message.effort = list(effort)
    return message


def state_tick(message, hz):
    stamp = message.header.stamp
    return round((stamp.sec + stamp.nanosec / 1_000_000_000) * hz)


def jetbot_driver(hz, external, controller, stop, connection):
    from time import monotonic_ns

    import rclpy
    from rclpy.executors import SingleThreadedExecutor
    from sensor_msgs.msg import JointState

    arrivals = []
    last_tick = -1
    with ros_context() as context:
        node = rclpy.create_node("jetbot_dds_driver", context=context)
        executor = SingleThreadedExecutor(context=context)
        executor.add_node(node)
        try:
            commands = node.create_publisher(JointState, JOINT_COMMAND, 1) if external else None

            def receive(message):
                nonlocal last_tick
                tick = state_tick(message, hz)
                arrivals.append((tick, monotonic_ns()))
                if commands is not None and tick > last_tick:
                    effort = controller.update(tick, message.velocity)
                    commands.publish(state_message(JointState, tick, hz, effort=effort))
                    last_tick = tick

            node.create_subscription(JointState, JOINT_STATES, receive, 32)
            while not stop.is_set():
                executor.spin_once(timeout_sec=.02)
            connection.send(arrivals)
        finally:
            executor.shutdown()
            node.destroy_node()
            connection.close()


@contextmanager
def jetbot_dds(hz, external, controller, wall_hz, phase_steps=None):
    import multiprocessing
    from threading import Thread
    from time import sleep

    import rclpy
    from rclpy.clock import Clock, ClockType
    from rclpy.executors import SingleThreadedExecutor
    from sensor_msgs.msg import JointState

    process_context = multiprocessing.get_context("spawn")
    receiver, sender = process_context.Pipe(duplex=False)
    stop = process_context.Event()
    process = process_context.Process(target=jetbot_driver, args=(hz, external, controller, stop, sender))
    process.start()
    sender.close()
    arrivals = []
    try:
        with ros_context() as context:
            node = rclpy.create_node("jetbot_sim", context=context)
            executor = SingleThreadedExecutor(context=context)
            executor.add_node(node)
            states = node.create_publisher(JointState, JOINT_STATES, 32)
            snapshot = None
            command = None

            def receive(message):
                nonlocal command
                command = state_tick(message, hz), tuple(message.effort)

            def publish_snapshot():
                if snapshot is not None:
                    states.publish(snapshot)

            if external:
                node.create_subscription(JointState, JOINT_COMMAND, receive, 1)
            if wall_hz:
                timer = node.create_timer(1 / wall_hz, publish_snapshot, clock=Clock(clock_type=ClockType.STEADY_TIME))

            def update(tick, position, velocity):
                nonlocal snapshot
                snapshot = state_message(JointState, tick, hz, position, velocity)
                if wall_hz is None:
                    states.publish(snapshot)

            thread = Thread(target=executor.spin)
            thread.start()
            try:
                deadline = monotonic() + 10
                while states.get_subscription_count() != 1 or (
                        external and node.count_publishers(JOINT_COMMAND) != 1):
                    if not process.is_alive() or monotonic() >= deadline:
                        raise RuntimeError("Jetbot DDS endpoints did not discover each other")
                    sleep(.01)
                if phase_steps is not None:
                    timer.reset()
                    sleep(phase_steps / hz)
                yield update, lambda: command, arrivals
                sleep(.05)
                stop.set()
                if not receiver.poll(5):
                    raise RuntimeError("Jetbot DDS driver did not return its trace")
                arrivals.extend(receiver.recv())
            finally:
                executor.shutdown()
                thread.join()
                node.destroy_node()
    finally:
        stop.set()
        process.join(2)
        if process.is_alive():
            process.terminate()
            process.join()
        receiver.close()
