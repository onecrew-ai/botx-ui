#!/usr/bin/env python3

from ament_index_python import get_package_share_directory
import base64
from builtin_interfaces.msg import Duration
from Cryptodome.Cipher import AES
from Cryptodome.Hash import HMAC, SHA256
from flask import Flask, request, jsonify, render_template
import json
import os
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from std_msgs.msg import String
import subprocess
import threading
import time
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

app = Flask(
    __name__,
    template_folder = os.path.join(get_package_share_directory("bot_frontend"), "templates"),
    static_folder = os.path.join(get_package_share_directory("bot_frontend"), "static")
)
lock = threading.Lock()

class CommanderNode(Node):

    def __init__(self):
        super().__init__("commander_node")
        self.declare_parameter("mode", "")
        self.trajectory_publisher = self.create_publisher(
            JointTrajectory,
            "/" + self.get_parameter("joint_controller").get_parameter_value().string_value + "/joint_trajectory",
            10
        )
    
    def move_joints(self, waypoints):
        trajectory = JointTrajectory()
        trajectory.joint_names = self.joint_names
        for i, waypoint in enumerate(waypoints):
            point = JointTrajectoryPoint()
            point.positions = waypoint
            point.velocities = [0, 0, 0, 0, 0, 0]
            point.time_from_start = Duration(sec = 5 * (i + 1), nanosec = 0)
            trajectory.points.append(point)
        self.trajectory_publisher.publish(trajectory)

rclpy.init()
node = CommanderNode()

@app.route("/")
def home():
    return render_template("commander.html")

@app.route("/move")
def move_ros2():
    return render_template("move.html")

@app.route("/move/joints", methods = ["POST"])
def move_ros2_joints():
    try:
        waypoints = request.get_json()
        if waypoints:
            return jsonify({"message": "Data received successfully!"}), 200
        else:
            return jsonify({"error": "No JSON data received."}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":

    def ros_spin():
        rclpy.spin(node)

    ros_thread = threading.Thread(target = ros_spin)
    ros_thread.start()

    app.run(debug = True, use_reloader = False)

rclpy.shutdown()