# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# Title: Redsea block
# Author: Joel Lehtonen
# Description: Uses redsea RDS decoder to parse MPX
# GNU Radio version: 3.10.11.0

import pmt
import select
import subprocess
import numpy as np
import json
from sync_exception_block import sync_exception_block

class blk(sync_exception_block):
    """Redsea RDS decoder integration"""
    DEFAULT_RATE = 171000

    def __init__(self, fixed_payload={}, command="redsea", rate=DEFAULT_RATE):
        """arguments to this function show up as parameters in GRC"""
        super().__init__(
            name='Redsea',
            in_sig=[np.int16],
            out_sig=[]
        )

        self.message_port_register_out(pmt.intern("rds"))

        # Fork process later because otherwise gnuradio does it too early
        self.redsea = None
        self.command = command
        self.rate = rate
        self.fixed_payload = fixed_payload

    def exceptional_work(self, input_items, output_items):
        """Copy data to decoder"""
        if self.redsea is None:
            self.redsea = subprocess.Popen([self.command, "-r", f"{self.rate:.0f}"], bufsize=0, stdin=subprocess.PIPE, stdout=subprocess.PIPE)

        # Receive messages
        while True:
            # Selecting both reading and writing but ignoring output
            # because we already know it's ready for writing when we
            # can't read no more. In short, we prioritize reading RDS
            # data if it's available.
            reading, _, _ = select.select([self.redsea.stdout] , [self.redsea.stdin], [])
            if (reading == []):
                break

            # Decode JSON and add predefined members to the object
            rds = json.loads(self.redsea.stdout.readline())
            rds.update(self.fixed_payload)
            json_out = json.dumps(rds).encode("utf-8")

            meta = pmt.make_dict()
            vec = pmt.init_u8vector(len(json_out), list(json_out))
            pdu = pmt.cons(meta, vec)
            self.message_port_pub(pmt.intern('rds'), pdu)

        # Send data to Redsea
        self.redsea.stdin.write(input_items[0].tobytes())

        # Report consumed items
        return len(input_items[0])
