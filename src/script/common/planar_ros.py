from contextlib import contextmanager
from time import monotonic


@contextmanager
def planar_cmd_vel():
    import rclpy
    from geometry_msgs.msg import Twist
    from rclpy.executors import SingleThreadedExecutor

    received = []
    context = rclpy.Context()
    rclpy.init(context=context)
    try:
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
    finally:
        rclpy.try_shutdown(context=context)
