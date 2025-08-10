# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# Title: ZMQ server
# Author: Joel Lehtonen
# Description: Passes messages to ZMQ

import queue
import zmq
import threading

class rds_zmq():
    """RDS over ZMQ"""

    def __init__(self, conn_str):
        # Prepare ZMQ
        ctx = zmq.Context.instance()
        self.socket = ctx.socket(zmq.PUB)
        self.socket.bind(conn_str)

        # Prepare queue
        self.queue = queue.Queue()

    def start(self):
        def loop():
            while True:
                obj = self.queue.get()
                self.socket.send_json(obj)

        self.thread = threading.Thread(target=loop, daemon=True).start()
