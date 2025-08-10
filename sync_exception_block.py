# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# Title: Exception helper
# Author: Joel Lehtonen
# Description: Simple wrapping class which deals better with exceptions,
#              setting a global flag

from gnuradio import gr
import queue

class sync_exception_block(gr.sync_block):
    """A wrapper to the regular sync block, collecting exceptions"""

    exception_queue = queue.Queue()

    def work(self, input_items, output_items):
        try:
            return self.exceptional_work(input_items, output_items)
        except Exception as e:
            self.exception_queue.put(e)
            return -1

    @classmethod
    def deferred_raise(cls):
        try:
            e = cls.exception_queue.get(block=False)
            raise e
        except queue.Empty:
            pass
