# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# Title: Redsea block
# Author: Joel Lehtonen
# Description: Uses redsea RDS decoder to parse MPX
# GNU Radio version: 3.10.11.0

import select
import subprocess
import numpy as np
import json
import math
from sync_exception_block import sync_exception_block
from user_error import UserError

class blk(sync_exception_block):
    """Redsea RDS decoder integration"""
    DEFAULT_RATE = 171000
    RSSI_INTERVAL = 0.5 # Power reading max interval (s)

    def __init__(self, msg_queue, fixed_payload={}, time_offset=0, rate=DEFAULT_RATE, command="redsea"):
        """arguments to this function show up as parameters in GRC"""
        super().__init__(
            name='Redsea',
            in_sig=[np.int16, np.float32],
            out_sig=[]
        )

        # Fork process later because otherwise gnuradio does it too early
        self.redsea = None
        self.msg_queue = msg_queue
        self.fixed_payload = fixed_payload
        self.time_offset = time_offset
        self.rate = rate
        self.command = command
        self.rssi_interval_samp = int(rate * self.RSSI_INTERVAL)
        self.next_rssi_samp = self.rssi_interval_samp
        self.sample_i = 0

    def exceptional_work(self, input_items, output_items):
        """Copy data to decoder"""
        def send_report(o):
            self.msg_queue.put_nowait(o)
            self.next_rssi_samp = self.sample_i + self.rssi_interval_samp

        def populate_extras(o):
            o.update(self.fixed_payload)
            o['ts'] = self.sample_i / self.rate + self.time_offset
            o['rssi'] = int(2000*math.log10(input_items[1][0]))/100

        if self.redsea is None:
            try:
                self.redsea = subprocess.Popen([self.command, "-r", f"{self.rate:.0f}"], bufsize=0, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            except FileNotFoundError as e:
                raise UserError() from e

        # Receive messages
        while True:
            # Selecting both reading and writing but ignoring output
            # because we already know it's ready for writing when we
            # can't read no more. In short, we prioritize reading RDS
            # data if it's available.
            reading, _, _ = select.select([self.redsea.stdout] , [self.redsea.stdin], [])
            if (reading == []):
                break

            # Decode RDS JSON and add extra members to the object
            rds = json.loads(self.redsea.stdout.readline())
            populate_extras(rds)
            send_report(rds)

        # Check if we need to output RSSI alone
        if self.next_rssi_samp <= self.sample_i:
            report = {}
            populate_extras(report)
            send_report(report)

        # Send data to Redsea
        self.redsea.stdin.write(input_items[0].tobytes())

        # Sample index is used to calculate the original time
        self.sample_i += len(input_items[0])

        # Report consumed items
        return len(input_items[0])
