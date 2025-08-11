# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# Title: ZMQ server
# Author: Joel Lehtonen
# Description: Passes messages to ZMQ

import sys
import queue
import zmq
import json
import threading

class rds_zmq():
    """RDS over ZMQ and/or files. NB! Writing to file may slow down
    network operations since they run on same thread.

    """

    def __init__(self, conn_str=None, outfile=None):
        self.socket = None
        self.file_obj = None

        if conn_str is not None:
            # Prepare ZMQ
            ctx = zmq.Context.instance()
            self.socket = ctx.socket(zmq.PUB)
            self.socket.bind(conn_str)

        if outfile is not None:
            if outfile == '-':
                self.file_obj = sys.stdout
            else:
                self.file_obj = open(outfile, "w")

        # Prepare queue
        self.queue = queue.Queue()

    def start(self):
        def loop():
            while True:
                obj = self.queue.get()
                if self.socket is not None:
                    self.socket.send_json(obj)
                if self.file_obj is not None:
                    json.dump(obj, self.file_obj)
                    self.file_obj.write("\n")

        self.thread = threading.Thread(target=loop, daemon=True).start()
