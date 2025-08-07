#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# Title: Redsea block
# Author: Joel Lehtonen
# Description: Uses redsea RDS decoder to parse MPX
# GNU Radio version: 3.10.11.0

from gnuradio import gr
import pmt
import select
import subprocess
import numpy as np


class redsea(gr.sync_block):
    """Redsea RDS decoder integration"""

    def __init__(self, command="redsea", rate=171000):
        """arguments to this function show up as parameters in GRC"""
        print("uujee")
        gr.sync_block.__init__(
            self,
            name='rdsparser',   # will show up in GRC
            in_sig=[np.int16],
            out_sig=[]
        )

        self.message_port_register_out(pmt.intern("rds"))

        # Fork process later because otherwise gnuradio does it too early
        self.redsea = None
        self.command = command
        self.rate = rate

    def work(self, input_items, output_items):
        print("workkii")
        """Throw data to Red Sea"""
        if self.redsea is None:
            self.redsea = subprocess.Popen([self.command, "-r", f"{self.rate:.0f}"], bufsize=0, stdin=subprocess.PIPE, stdout=subprocess.PIPE)

        # Receive JSON if any
        while True:
            # Selecting both reading and writing but ignoring output
            # because we already know it's ready for writing when we
            # can't read no more. In short, we prioritize reading RDS
            # data if it's available.
            reading, _, _ = select.select([self.redsea.stdout] , [self.redsea.stdin], [])
            if (reading == []):
                break

            rds = self.redsea.stdout.readline()
            self.message_port_pub(pmt.intern('rds'), pmt.intern(rds))

        # Send data to Redsea
        self.redsea.stdin.write(input_items[0].tobytes())

        # Report consumed items
        return len(input_items[0])
