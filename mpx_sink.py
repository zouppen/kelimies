# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# Title: MPX sink
# Author: Joel Lehtonen
# Description: Extracts MPX and signal strength of a broadcast FM channels
# GNU Radio version: 3.10.11.0

from gnuradio import gr, analog, blocks
import math

class blk(gr.hier_block2):
    def __init__(self, samp_rate, mpx_file, sig_file, skip):
        gr.hier_block2.__init__(
            self, "MPX sink",
            gr.io_signature(1, 1, gr.sizeof_gr_complex*1),
            gr.io_signature(0, 0, 0),
        )

        # Blocks
        skip_garbage = blocks.skiphead(gr.sizeof_gr_complex*1, int(skip*samp_rate))

        # Calculate magnitude only if wanted
        if sig_file is not None:
            sig_sink = blocks.wavfile_sink(
                sig_file,
                1,
                samp_rate,
                blocks.FORMAT_WAV,
                blocks.FORMAT_PCM_16,
                False
            )
            to_mag = blocks.complex_to_mag(1)
            self.connect((skip_garbage, 0), (to_mag, 0))
            self.connect((to_mag, 0), (sig_sink, 0))

        # Write MPX to file if wanted
        if mpx_file is not None:
            # FM demod desired
            fm_demod = analog.quadrature_demod_cf(1/math.pi)
            self.connect((skip_garbage, 0), (fm_demod, 0))

            # Want to store the MPX
            mpx_sink = blocks.wavfile_sink(
                mpx_file,
                1,
                samp_rate,
                blocks.FORMAT_WAV,
                blocks.FORMAT_PCM_16,
                False
            )
            self.connect((fm_demod, 0), (mpx_sink, 0))

        if sig_file is None and mpx_file is None:
            # Oh wow you are not doing anything with the data?
            raise Exception("Nothing to do with the channel data. Give at least one action!")

        # Connections

        self.connect((self, 0), (skip_garbage, 0))
